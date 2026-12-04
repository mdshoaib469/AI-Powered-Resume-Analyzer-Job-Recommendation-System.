
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()


class Analysis(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(db.String(255), nullable=False)

    resume_score = db.Column(db.Integer, nullable=False)

    skills = db.Column(db.Text, nullable=False)

    recommendations = db.Column(db.Text, nullable=False)

    suggestions = db.Column(db.Text, nullable=False)

    word_count = db.Column(db.Integer, default=0)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
