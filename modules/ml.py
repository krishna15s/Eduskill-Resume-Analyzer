"""Scikit-learn: job role prediction and job description similarity.

The classifier is trained on SYNTHETIC text generated from data/roles.json,
because no labelled resume dataset is included. Treat it as a demonstration.
To use real data, replace make_training_data() with your own labelled CSV.
"""
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

from .data import load_roles


def make_training_data(samples_per_role=80, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for role, skills in load_roles().items():
        for _ in range(samples_per_role):
            count = rng.integers(3, len(skills) + 1)
            chosen = rng.choice(skills, size=count, replace=False)
            rows.append({"text": " ".join(chosen), "role": role})
    return pd.DataFrame(rows)


@lru_cache
def _model():
    frame = make_training_data()
    model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000))
    return model.fit(frame["text"], frame["role"])


def predict_roles(found_skills):
    """Return a table of roles and probabilities, best first."""
    if not found_skills:
        return pd.DataFrame(columns=["Role", "Match %"])
    model = _model()
    probabilities = model.predict_proba([" ".join(found_skills)])[0]
    frame = pd.DataFrame({"Role": model.classes_, "Match %": np.round(probabilities * 100, 1)})
    return frame.sort_values("Match %", ascending=False, ignore_index=True)


def similarity(resume_text, job_description):
    """TF-IDF cosine similarity between 0 and 100."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([resume_text, job_description])
    except ValueError:
        return 0
    return round(float(cosine_similarity(matrix[0], matrix[1])[0, 0]) * 100)
