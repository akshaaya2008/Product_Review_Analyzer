
import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(df, comparison):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    content = []

    # Title
    content.append(
        Paragraph(
            "Smart Product Review Analyzer",
            styles["Title"]
        )
    )

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(
            "Customer Insights and Analysis Report",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(
            "Report Date: "
            + datetime.now().strftime("%d-%m-%Y %H:%M"),
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    # Review summary
    total = len(df)

    positive = (df["sentiment"] == "Positive").sum()
    negative = (df["sentiment"] == "Negative").sum()
    neutral = (df["sentiment"] == "Neutral").sum()

    average_rating = df["rating"].mean() if total else 0

    satisfaction = positive / total * 100 if total else 0

    content.append(
        Paragraph("1. Review Summary", styles["Heading2"])
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Reviews", str(total)],
        ["Positive Reviews", str(positive)],
        ["Negative Reviews", str(negative)],
        ["Neutral Reviews", str(neutral)],
        ["Average Rating", f"{average_rating:.2f}/5"],
        ["Positive Review Share", f"{satisfaction:.1f}%"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[3 * inch, 2 * inch]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    content.append(summary_table)
    content.append(Spacer(1, 20))

    # Product comparison
    content.append(
        Paragraph("2. Product Comparison", styles["Heading2"])
    )

    comparison_data = [
        ["Product", "Reviews", "Avg Rating", "Positive %", "Rank"]
    ]

    for _, row in comparison.iterrows():

        comparison_data.append([
            str(row["product"]),
            str(row["Total_Reviews"]),
            str(row["Average_Rating"]),
            f'{row["Customer_Satisfaction_%"]}%',
            str(row["Rank"])
        ])

    comparison_table = Table(
        comparison_data,
        colWidths=[
            1.5 * inch,
            0.8 * inch,
            0.9 * inch,
            1.0 * inch,
            0.6 * inch
        ],
        repeatRows=1
    )

    comparison_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("FONTSIZE", (0, 0), (-1, -1), 8)
        ])
    )

    content.append(comparison_table)
    content.append(Spacer(1, 20))

    # Complaints
    content.append(
        Paragraph("3. Customer Complaints", styles["Heading2"])
    )

    complaint_data = df[
        df["complaints"] != "No Complaint"
    ]

    if complaint_data.empty:

        content.append(
            Paragraph(
                "No complaints were detected.",
                styles["Normal"]
            )
        )

    else:

        for _, row in complaint_data.iterrows():

            content.append(
                Paragraph(
                    f'<b>{row["product"]}:</b> '
                    f'{row["complaints"]}',
                    styles["Normal"]
                )
            )

            content.append(Spacer(1, 5))

    content.append(Spacer(1, 15))

    # Business insights
    content.append(
        Paragraph("4. Business Insights", styles["Heading2"])
    )

    content.append(
        Paragraph(
            f"Positive review share: {satisfaction:.1f}%",
            styles["Normal"]
        )
    )

    if positive > negative:
        insight = "Positive reviews are higher than negative reviews."

    elif negative > positive:
        insight = (
            "Negative reviews are higher than positive reviews. "
            "Product improvements may be needed."
        )

    else:
        insight = "Positive and negative review counts are equal."

    content.append(
        Paragraph(insight, styles["Normal"])
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph("End of Report", styles["Italic"])
    )

    document.build(content)

    buffer.seek(0)

    return buffer.getvalue()
