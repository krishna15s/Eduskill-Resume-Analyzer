# EduSkill Resume Analyzer

## Run in VS Code (Windows)
Open this folder in VS Code, open a terminal and run:

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Use Python 3.11 or 3.12 if a package fails to install.
On Linux/macOS activate with `source venv/bin/activate`.
Register, then upload `sample_resume.txt` to try it. Run tests with `python -m pytest`.

## Technology used
| Technology | Where |
|---|---|
| Streamlit, HTML, CSS | app.py, assets/style.css |
| spaCy (PhraseMatcher) | modules/nlp.py, skill extraction |
| NLTK (tokenizer, stemmer) | modules/nlp.py, keyword matching |
| Scikit-learn | modules/ml.py, TF-IDF, Logistic Regression, cosine similarity |
| Pandas, NumPy | modules/ml.py, app.py |
| pdfplumber, PyPDF2, python-docx | modules/parser.py |
| Plotly | app.py charts |
| Matplotlib, ReportLab | modules/report.py |
| SQLite | modules/database.py |

## Folder structure
    app.py            Streamlit interface
    modules/          parser, nlp, ml, analyzer, report, database, data
    data/             roles.json, courses.json
    assets/           style.css
    database/         SQLite file, created on first run
    tests/            test_app.py
    .vscode/          launch.json (F5 to run)
    .streamlit/       config.toml

## Scoring
Skills 40, sections 25, contacts 15, action verbs 10, length and impact 10.

## Limitations
- The role classifier is trained on synthetic data generated from roles.json,
  so it demonstrates the method and its accuracy on real resumes is unknown.
- The score is rule-based and is not a company ATS.
- Scanned image resumes are not supported.
- Login lasts only for the browser session.
