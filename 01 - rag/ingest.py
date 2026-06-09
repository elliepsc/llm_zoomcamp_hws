"""
ingest.py — chargement des données et construction de l'index de recherche.
Supporte minsearch (en mémoire) et sqlitesearch (persistant).
"""

import requests
from minsearch import Index


# ── FAQ Zoomcamp ──────────────────────────────────────────────────────────────

def load_faq_data():
    """Charge les documents FAQ de tous les cours DataTalks.Club."""
    docs_url = "https://datatalks.club/faq/json/courses.json"
    response = requests.get(docs_url)
    courses_raw = response.json()

    documents = []
    url_prefix = "https://datatalks.club/faq"

    for course in courses_raw:
        course_url = f"{url_prefix}{course['path']}"
        course_response = requests.get(course_url)
        course_response.raise_for_status()
        course_data = course_response.json()
        documents.extend(course_data)

    return documents


def build_index(documents):
    """Construit un index minsearch sur les champs FAQ (question, section, answer)."""
    index = Index(
        text_fields=["question", "section", "answer"],
        keyword_fields=["course"]
    )
    index.fit(documents)
    return index


# ── Leçons du cours (homework) ────────────────────────────────────────────────

def build_lesson_index(documents):
    """
    Construit un index minsearch sur les leçons du cours.
    Chaque document a 'filename' (keyword) et 'content' (text).
    """
    index = Index(
        text_fields=["content"],
        keyword_fields=["filename"]
    )
    index.fit(documents)
    return index
