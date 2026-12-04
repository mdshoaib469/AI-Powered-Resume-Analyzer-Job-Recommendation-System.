
import re
from collections import Counter


# Technical skills database
SKILLS = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js"],
    "C++": ["c++"],
    "C": [" c ", "c language"],
    "HTML": ["html"],
    "CSS": ["css"],
    "React": ["react", "react.js"],
    "Node.js": ["node.js", "nodejs"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": ["artificial intelligence", " ai "],
    "Data Science": ["data science"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb"],
    "PostgreSQL": ["postgresql"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "ms excel"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Docker": ["docker"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Linux": ["linux"],
    "Cybersecurity": ["cybersecurity"],
    "Data Structures": ["data structures", "dsa"],
    "Computer Networks": ["computer networks"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "NLP": ["natural language processing", "nlp"],
    "Communication": ["communication skills"],
    "Leadership": ["leadership"],
    "Problem Solving": ["problem solving"]
}


# Job roles and their required skills
JOB_ROLES = {
    "Python Developer": [
        "Python", "Flask", "Django", "SQL", "Git", "REST API"
    ],
    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI", "Tableau", "Pandas"
    ],
    "Machine Learning Engineer": [
        "Python", "Machine Learning", "Scikit-learn",
        "Pandas", "NumPy", "TensorFlow"
    ],
    "Web Developer": [
        "HTML", "CSS", "JavaScript", "React", "Node.js", "SQL"
    ],
    "Java Developer": [
        "Java", "SQL", "Data Structures", "Git", "Spring Boot"
    ],
    "Cloud Engineer": [
        "AWS", "Azure", "Linux", "Docker", "Git"
    ],
    "Cybersecurity Analyst": [
        "Cybersecurity", "Linux", "Python", "Computer Networks"
    ]
}


def find_skills(text):
    text_lower = " " + text.lower() + " "
    found = []

    for skill, keywords in SKILLS.items():
        for keyword in keywords:
            if keyword in text_lower:
                found.append(skill)
                break

    return sorted(set(found))


def get_recommendations(found_skills):
    recommendations = []

    for role, required_skills in JOB_ROLES.items():

        matched = [
            skill for skill in required_skills
            if skill in found_skills
        ]

        missing = [
            skill for skill in required_skills
            if skill not in found_skills
        ]

        match_score = round(
            (len(matched) / len(required_skills)) * 100
        )

        recommendations.append({
            "role": role,
            "match_score": match_score,
            "matched_skills": matched,
            "missing_skills": missing
        })

    return sorted(
        recommendations,
        key=lambda item: item["match_score"],
        reverse=True
    )


def calculate_resume_score(text, skills):
    score = 0
    lower_text = text.lower()

    # Basic resume section checks
    sections = {
        "Contact information": ["email", "phone", "contact"],
        "Education": ["education", "degree", "university", "college"],
        "Experience": ["experience", "internship", "employment"],
        "Projects": ["projects", "project"],
        "Skills": ["skills", "technical skills"]
    }

    for keywords in sections.values():
        if any(word in lower_text for word in keywords):
            score += 10

    # Skills contribution
    score += min(len(skills) * 3, 25)

    # Length contribution
    word_count = len(text.split())

    if word_count >= 150:
        score += 15
    elif word_count >= 75:
        score += 10
    elif word_count >= 30:
        score += 5

    return min(score, 100)


def analyze_resume(text):
    if not text or len(text.strip()) < 30:
        raise ValueError("Not enough readable text in the resume.")

    skills = find_skills(text)
    recommendations = get_recommendations(skills)
    resume_score = calculate_resume_score(text, skills)

    word_count = len(text.split())
    lower_text = text.lower()

    suggestions = []

    if "education" not in lower_text:
        suggestions.append("Add a clearly labelled Education section.")

    if "projects" not in lower_text:
        suggestions.append("Include relevant academic or personal projects.")

    if "experience" not in lower_text:
        suggestions.append("Add internships, training or practical experience.")

    if len(skills) < 5:
        suggestions.append("Include more relevant technical skills.")

    if word_count < 150:
        suggestions.append("Consider adding more relevant resume details.")

    if not suggestions:
        suggestions.append("Keep your resume updated with relevant achievements.")

    return {
        "resume_score": resume_score,
        "skills": skills,
        "recommendations": recommendations[:5],
        "suggestions": suggestions,
        "word_count": word_count
    }
