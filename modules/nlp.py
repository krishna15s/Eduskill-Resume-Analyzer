"""NLP tasks with spaCy and NLTK. No model or corpus downloads are needed."""
from functools import lru_cache

import spacy
from nltk.stem import PorterStemmer
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from spacy.matcher import PhraseMatcher

tokenizer = RegexpTokenizer(r"[A-Za-z][A-Za-z+#]*")
stemmer = PorterStemmer()


@lru_cache
def _spacy():
    return spacy.blank("en")


def find_skills(text, skills):
    """spaCy PhraseMatcher: whole-token, case-insensitive skill matching."""
    nlp = _spacy()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for skill in skills:
        matcher.add(skill, [nlp.make_doc(skill)])
    found = {nlp.vocab.strings[match_id] for match_id, _, _ in matcher(nlp.make_doc(text))}
    return [s for s in skills if s in found]


def keywords(text):
    """NLTK tokenizing, with stop words removed. Keeps first-seen order."""
    words = (w.lower() for w in tokenizer.tokenize(text))
    return list(dict.fromkeys(w for w in words if len(w) > 1 and w not in ENGLISH_STOP_WORDS))


def stems(text):
    """NLTK stemming, so 'developing' and 'developed' count as the same word."""
    return {stemmer.stem(w) for w in keywords(text)}
