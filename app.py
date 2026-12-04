import json
from collections import Counter
from sqlalchemy import func
import os
import json
import fitz

from io import BytesIO
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
from werkzeug.utils import secure_filename

from analyzer import analyze_resume
from database import db, Analysis


BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-only-change-this-before-deployment"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(BASE_DIR, "instance", "resume_analyzer.db")
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

db.init_app(app)


def extract_pdf_text(file_bytes):
    """Extract readable text from a PDF in memory."""

    document = fitz.open(
        stream=BytesIO(file_bytes),
        filetype="pdf"
    )

    try:
        if document.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        pages = []

        for page in document:
            pages.append(page.get_text())

        return "\n".join(pages)

    finally:
        document.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    uploaded_file = request.files.get("resume")

    if not uploaded_file or not uploaded_file.filename:
        flash("Please select a PDF resume.")
        return redirect(url_for("index"))

    filename = secure_filename(uploaded_file.filename)

    if not filename.lower().endswith(".pdf"):
        flash("Only PDF files are allowed.")
        return redirect(url_for("index"))

    file_bytes = uploaded_file.read()

    if not file_bytes:
        flash("The uploaded file is empty.")
        return redirect(url_for("index"))

    if not file_bytes.startswith(b"%PDF-"):
        flash("The uploaded file is not a valid PDF.")
        return redirect(url_for("index"))

    try:
        resume_text = extract_pdf_text(file_bytes)

        result = analyze_resume(resume_text)

        analysis = Analysis(
            filename=filename,
            resume_score=result["resume_score"],
            skills=json.dumps(result["skills"]),
            recommendations=json.dumps(result["recommendations"]),
            suggestions=json.dumps(result["suggestions"]),
            word_count=result["word_count"]
        )

        db.session.add(analysis)
        db.session.commit()

        return render_template(
            "result.html",
            result=result,
            filename=filename,
            analysis_id=analysis.id
        )

    except (ValueError, RuntimeError, fitz.FileDataError) as error:
        flash(str(error))
        return redirect(url_for("index"))

    except Exception:
        db.session.rollback()
        app.logger.exception("Resume analysis failed.")
        flash("Something went wrong while analyzing the resume.")
        return redirect(url_for("index"))



@app.route("/history")
def history():
    analyses = Analysis.query.order_by(
        Analysis.created_at.desc()
    ).limit(100).all()

    return render_template(
        "history.html",
        analyses=analyses
    )



@app.route("/health")
def health():
    return {"status": "ok", "application": "Resume Analyzer"}


@app.errorhandler(413)
def file_too_large(error):
    flash("File is too large. Maximum upload size is 5 MB.")
    return redirect(url_for("index"))


with app.app_context():
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)
    db.create_all()


@app.route("/dashboard")
def dashboard():
    # Total number of resumes analyzed
    total_analyses = Analysis.query.count()

    # Average resume score
    average_score = db.session.query(
        func.avg(Analysis.resume_score)
    ).scalar() or 0

    # Latest five analyses
    recent_analyses = Analysis.query.order_by(
        Analysis.created_at.desc()
    ).limit(20).all()

    # Count how often each skill appears
    skill_counter = Counter()

    all_analyses = Analysis.query.all()

    for record in all_analyses:
        try:
            record_skills = json.loads(record.skills)

            if isinstance(record_skills, list):
                skill_counter.update(record_skills)

        except (TypeError, json.JSONDecodeError):
            continue

    top_skills = skill_counter.most_common(6)

    skill_labels = [item[0] for item in top_skills]
    skill_values = [item[1] for item in top_skills]

    # Resume score distribution
    score_ranges = {
        "0–39": 0,
        "40–59": 0,
        "60–79": 0,
        "80–100": 0
    }

    for record in all_analyses:
        score = record.resume_score

        if score < 40:
            score_ranges["0–39"] += 1
        elif score < 60:
            score_ranges["40–59"] += 1
        elif score < 80:
            score_ranges["60–79"] += 1
        else:
            score_ranges["80–100"] += 1

    return render_template(
        "dashboard.html",
        total_analyses=total_analyses,
        average_score=round(average_score, 1),
        recent_analyses=recent_analyses,
        skill_labels=skill_labels,
        skill_values=skill_values,
        score_labels=list(score_ranges.keys()),
        score_values=list(score_ranges.values())
    )

if __name__ == "__main__":
    app.run(debug=True)
