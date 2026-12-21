"""PDF report with ReportLab, including a Matplotlib chart."""
from io import BytesIO
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
from matplotlib.figure import Figure
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer


def _chart(breakdown):
    figure = Figure(figsize=(6, 3), layout="tight")
    axis = figure.subplots()
    names = list(breakdown)
    axis.barh(names, [100 * p / m for p, m in breakdown.values()], color="#1f2a5c")
    axis.set_xlim(0, 100)
    axis.set_xlabel("Percent of maximum")
    axis.invert_yaxis()
    image = BytesIO()
    figure.savefig(image, format="png", dpi=150)
    image.seek(0)
    return image


def build_report(filename, role, result):
    styles = getSampleStyleSheet()
    story = []

    def add(text, style="BodyText"):
        story.append(Paragraph(escape(text), styles[style]))

    def heading(text):
        story.append(Spacer(1, 8))
        add(text, "Heading2")

    add("EduSkill Resume Analysis Report", "Title")
    add(f"File: {filename}")
    add(f"Target role: {role}")
    heading(f"Overall score: {result['score']}/100")
    story.append(Image(_chart(result["breakdown"]), width=420, height=210))
    for name, (points, maximum) in result["breakdown"].items():
        add(f"{name}: {points}/{maximum}")
    heading("Skills found")
    add(", ".join(result["found"]) or "None")
    heading("Skills to learn")
    add(", ".join(result["missing"]) or "None")
    if result["match"]:
        heading("Job description match")
        add(f"Keyword coverage: {result['match']['coverage']}%")
        add(f"Text similarity: {result['match']['similarity']}%")
        add("Missing keywords: " + (", ".join(result["match"]["missing"]) or "None"))
    heading("Suggestions")
    for tip in result["tips"] or ["No major issues found."]:
        add("- " + tip)

    buffer = BytesIO()
    SimpleDocTemplate(buffer, title="EduSkill Report").build(story)
    return buffer.getvalue()
