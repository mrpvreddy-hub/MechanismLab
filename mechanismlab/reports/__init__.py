"""PDF export of a saved observation, with the objective and the governing equations."""

from __future__ import annotations

import html
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer

from mechanismlab.core.constants import (
    AUTHOR,
    COLLEGE,
    COURSE_CODE,
    COURSE_TITLE,
    DEPARTMENT,
    PROGRAMME,
    REGULATION,
    SEMESTER,
)


def write_observation_pdf(path: Path, record: dict[str, str]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    title = ParagraphStyle("LabTitle", parent=styles["Title"], fontName="Times-Bold", fontSize=16, leading=20)
    heading = ParagraphStyle("LabHead", parent=styles["Heading2"], fontName="Times-Bold", fontSize=12, spaceBefore=10)
    body = ParagraphStyle("LabBody", parent=styles["BodyText"], fontName="Times-Roman", fontSize=11, leading=15)
    story = [
        Paragraph(COLLEGE, title),
        Paragraph(f"Developed by {AUTHOR}", body),
        Paragraph(f"{DEPARTMENT}<br/>{PROGRAMME}", body),
        Paragraph(f"{COURSE_CODE} {COURSE_TITLE} · {REGULATION} · {SEMESTER}", body),
        Spacer(1, 6 * mm),
        Paragraph("Experiment report", heading),
        Paragraph(
            "This report contains the mechanism drawing, the displacement graph, the governing equations "
            "and the observation saved in MechanismLab.",
            body,
        ),
    ]
    for key, caption in (("diagram", "Mechanism drawing"), ("graph", "Displacement graph")):
        image_path = record.get(key, "")
        if image_path and Path(image_path).is_file():
            reader = ImageReader(image_path)
            width, height = reader.getSize()
            display_width = 165 * mm
            display_height = display_width * height / width
            story.append(Paragraph(caption, heading))
            story.append(Image(image_path, width=display_width, height=display_height))
            story.append(Spacer(1, 3 * mm))
    labels = [
        ("Student", "student"),
        ("Experiment", "title"),
        ("Recorded at", "observed_at"),
        ("Objective", "objective"),
        ("Procedure", "procedure"),
        ("Governing equations", "equations"),
        ("Parameters", "parameters"),
        ("Observation", "readings"),
        ("Conclusion", "conclusion"),
    ]
    for label, key in labels:
        story.append(Paragraph(label, heading))
        text = record.get(key, "").strip() or "—"
        story.append(Paragraph(html.escape(text).replace("\n", "<br/>"), body))
    document = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"{COURSE_CODE} observation",
        author=f"{AUTHOR}, {COLLEGE}",
    )
    document.build(story)
