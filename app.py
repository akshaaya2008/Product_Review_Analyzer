
import os
import re
import sqlite3
from datetime import datetime
from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# Optional integrations are imported only when needed.
try:
    from google import genai
except ImportError:
    genai = None

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    )
except ImportError:
    colors = None


# ============================================================
# 1. APP CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart Product Review Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_TITLE = "Smart Product Review Analyzer"
DB_CANDIDATES = ["product_reviews.db", "reviews.db"]
GEMINI_MODEL = "gemini-3.5-flash-lite"

POSITIVE_COLOR = "#16A34A"
NEUTRAL_COLOR = "#EAB308"
NEGATIVE_COLOR = "#DC2626"
TEXT_COLOR = "#172033"
MUTED_COLOR = "#475569"
GRID_COLOR = "#E2E8F0"


# ============================================================
# 2. LIGHT THEME
# ============================================================

st.markdown(
    """
    <style>
    :root { color-scheme: light; }
    html, body, [data-testid="stAppViewContainer"],
    [data-testid="stHeader"], [data-testid="stToolbar"],
    [data-testid="stMain"], .stApp {
        background: #FFFFFF !important;
        color: #172033 !important;
    }
    [data-testid="stSidebar"] {
        background: #F1F5F9 !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] * {
        color: #172033 !important;
    }
    h1, h2, h3, h4, h5, h6, p, label, span, div,
    li, small, strong, b, [data-testid="stMarkdownContainer"] {
        color: #172033;
    }
    .stMarkdown, .stMarkdown p, .stMarkdown li {
        color: #172033 !important;
    }
    [data-testid="stMetric"] {
        background: #F8FAFC !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        padding: 14px !important;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        color: #172033 !important;
    }
    input, textarea, [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background: #FFFFFF !important;
        color: #172033 !important;
        border-color: #CBD5E1 !important;
    }
    input::placeholder, textarea::placeholder {
        color: #64748B !important;
    }
    [data-baseweb="popover"], [data-baseweb="menu"],
    [role="listbox"], [role="option"] {
        background: #FFFFFF !important;
        color: #172033 !important;
    }
    [role="option"]:hover {
        background: #E2E8F0 !important;
    }
    button, [data-testid="baseButton-secondary"],
    [data-testid="baseButton-primary"] {
        color: #172033 !important;
    }
    .stButton > button, .stDownloadButton > button {
        background: #DBEAFE !important;
        color: #172033 !important;
        border: 1px solid #93C5FD !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #BFDBFE !important;
        border-color: #60A5FA !important;
        color: #172033 !important;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: #FFFFFF !important;
        color: #172033 !important;
    }
    [data-testid="stExpander"] {
        background: #F8FAFC !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] {
        background: #F8FAFC !important;
        color: #172033 !important;
    }
    [data-testid="stTabs"] button {
        color: #172033 !important;
    }
    hr { border-color: #E2E8F0 !important; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. DATABASE: SAFE CREATION AND OLD-DATABASE MIGRATION
# ============================================================

def sentiment_from_rating(rating):
    """Sentiment is always calculated from the user's rating."""
    rating = float(rating)
    if rating >= 4.0:
        return "Positive"
    if rating >= 3.0:
        return "Neutral"
    return "Negative"


def count_reviews_in_database(path):
    if not os.path.exists(path):
        return -1
    try:
        with sqlite3.connect(path) as conn:
            cur = conn.cursor()
            table = cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='reviews'"
            ).fetchone()
            if table is None:
                return 0
            return int(cur.execute("SELECT COUNT(*) FROM reviews").fetchone()[0])
    except Exception:
        return -1


def choose_database():
    existing = [(count_reviews_in_database(p), p) for p in DB_CANDIDATES]
    existing = [item for item in existing if item[0] >= 0]
    if not existing:
        return "product_reviews.db"
    # Prefer the database containing the most saved reviews.
    existing.sort(key=lambda item: (item[0], item[1] == "product_reviews.db"), reverse=True)
    return existing[0][1]


@st.cache_resource
def get_selected_database():
    """Choose the database once per Streamlit server session."""
    return choose_database()


DB_PATH = get_selected_database()

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    product_name TEXT NOT NULL,
    rating REAL NOT NULL CHECK(rating >= 1 AND rating <= 5),
    review TEXT NOT NULL,
    sentiment TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


def first_existing_value(row, names, default=""):
    for name in names:
        value = row.get(name)
        if value is not None and str(value).strip() != "":
            return value
    return default


def create_database():
    """Create the current schema and migrate common older schemas safely."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        table_exists = cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='reviews'"
        ).fetchone()

        if not table_exists:
            cur.execute(CREATE_TABLE_SQL)
            conn.commit()
            return

        columns = {
            row["name"] for row in cur.execute("PRAGMA table_info(reviews)").fetchall()
        }
        required = {
            "review_id", "customer_id", "customer_name", "product_name",
            "rating", "review", "sentiment", "created_at"
        }

        if required.issubset(columns):
            conn.commit()
            return

        # Keep the old table as a backup before creating the new structure.
        backup_name = "reviews_backup"
        suffix = 1
        while cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (backup_name,),
        ).fetchone():
            suffix += 1
            backup_name = f"reviews_backup_{suffix}"

        old_rows = [dict(row) for row in cur.execute("SELECT * FROM reviews").fetchall()]
        cur.execute(f'ALTER TABLE reviews RENAME TO "{backup_name}"')
        cur.execute(CREATE_TABLE_SQL)

        for index, old in enumerate(old_rows, start=1):
            product = str(first_existing_value(
                old, ["product_name", "product", "product_title"], "Unknown Product"
            )).strip()
            review_text = str(first_existing_value(
                old, ["review", "review_text", "comment", "feedback"], ""
            )).strip()
            if not review_text:
                review_text = "Legacy review (no review text was stored)."

            raw_rating = first_existing_value(old, ["rating", "stars", "score"], 3.0)
            try:
                rating = max(1.0, min(5.0, float(raw_rating)))
            except (TypeError, ValueError):
                rating = 3.0

            customer_id = str(first_existing_value(
                old, ["customer_id", "customerid", "user_id"], f"LEGACY-{index:04d}"
            )).strip()
            customer_name = str(first_existing_value(
                old, ["customer_name", "name", "customer"], "Existing Customer"
            )).strip()
            created_at = str(first_existing_value(
                old, ["created_at", "date", "timestamp"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            old_id = first_existing_value(old, ["review_id", "id"], None)

            values = (
                customer_id or f"LEGACY-{index:04d}",
                customer_name or "Existing Customer",
                product or "Unknown Product",
                rating,
                review_text,
                sentiment_from_rating(rating),
                created_at,
            )
            if old_id is not None:
                try:
                    cur.execute(
                        """INSERT INTO reviews
                        (review_id, customer_id, customer_name, product_name,
                         rating, review, sentiment, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (int(old_id),) + values,
                    )
                    continue
                except (ValueError, TypeError, sqlite3.IntegrityError):
                    pass

            cur.execute(
                """INSERT INTO reviews
                (customer_id, customer_name, product_name, rating, review,
                 sentiment, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                values,
            )

        conn.commit()


def get_connection():
    return sqlite3.connect(DB_PATH, timeout=30)


@st.cache_data(ttl=10, show_spinner=False)
def load_reviews():
    """Load reviews once and reuse the result between Streamlit reruns."""
    with get_connection() as conn:
        df = pd.read_sql_query(
            """SELECT review_id, customer_id, customer_name, product_name,
                      rating, review, sentiment, created_at
               FROM reviews ORDER BY review_id DESC""",
            conn,
        )
    if not df.empty:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(3.0)
        # Recalculate labels so old or manually edited labels cannot contradict ratings.
        df["sentiment"] = df["rating"].apply(sentiment_from_rating)
    return df


def save_review(customer_id, customer_name, product_name, rating, review_text):
    rating = float(rating)
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1.0 and 5.0.")
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO reviews
            (customer_id, customer_name, product_name, rating, review, sentiment, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                customer_id.strip(),
                customer_name.strip(),
                product_name.strip(),
                rating,
                review_text.strip(),
                sentiment_from_rating(rating),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
    load_reviews.clear()


def delete_review(review_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM reviews WHERE review_id = ?", (int(review_id),))
        conn.commit()
    load_reviews.clear()


# ============================================================
# 4. DATA HELPERS AND CHARTS
# ============================================================

@st.cache_data(show_spinner=False)
def product_summary(df):
    if df.empty:
        return pd.DataFrame(columns=[
            "Product", "Positive", "Neutral", "Negative", "Total Reviews",
            "Average Rating"
        ])
    pivot = pd.pivot_table(
        df, index="product_name", columns="sentiment",
        values="review_id", aggfunc="count", fill_value=0
    )
    for sentiment in ["Positive", "Neutral", "Negative"]:
        if sentiment not in pivot.columns:
            pivot[sentiment] = 0
    summary = pivot[["Positive", "Neutral", "Negative"]].copy()
    summary["Total Reviews"] = summary.sum(axis=1)
    average = df.groupby("product_name")["rating"].mean()
    summary["Average Rating"] = average
    summary = summary.reset_index().rename(columns={"product_name": "Product"})
    summary["Average Rating"] = summary["Average Rating"].round(2)
    return summary.sort_values("Product")


def style_chart(fig, ax, title):
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_title(title, color=TEXT_COLOR, fontsize=13, fontweight="bold", pad=14)
    ax.tick_params(colors=TEXT_COLOR, labelcolor=TEXT_COLOR)
    ax.xaxis.label.set_color(TEXT_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    for spine in ax.spines.values():
        spine.set_color("#CBD5E1")
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)


def show_product_charts(product_df, product_name):
    counts = product_df["sentiment"].value_counts().reindex(
        ["Positive", "Neutral", "Negative"], fill_value=0
    )
    colors_list = [POSITIVE_COLOR, NEUTRAL_COLOR, NEGATIVE_COLOR]

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(6, 3.6))
        bars = ax.bar(counts.index, counts.values, color=colors_list, width=0.58)
        style_chart(fig, ax, "Sentiment Bar Chart")
        ax.set_ylabel("Number of reviews")
        ax.set_ylim(0, max(1, int(counts.max()) + 2))
        ax.bar_label(bars, padding=3, color=TEXT_COLOR, fontweight="bold")
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(6, 3.6))
        nonzero = counts[counts > 0]
        if nonzero.empty:
            ax.text(0.5, 0.5, "No sentiment data", ha="center", va="center", color=TEXT_COLOR)
        else:
            color_map = {
                "Positive": POSITIVE_COLOR,
                "Neutral": NEUTRAL_COLOR,
                "Negative": NEGATIVE_COLOR,
            }
            ax.pie(
                nonzero.values,
                labels=nonzero.index,
                colors=[color_map[x] for x in nonzero.index],
                autopct="%1.1f%%",
                startangle=90,
                textprops={"color": TEXT_COLOR, "fontsize": 10},
                wedgeprops={"edgecolor": "#FFFFFF", "linewidth": 2},
            )
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_title("Sentiment Pie Chart", color=TEXT_COLOR, fontsize=13, fontweight="bold")
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


# ============================================================
# 5. GEMINI AI INSIGHTS
# ============================================================

def generate_ai_summary(product_name, product_df, api_key):
    """Generate a concise AI summary only when the user requests it."""
    if not api_key:
        st.warning("Enter your Gemini API key in the sidebar to generate AI insights.")
        return
    if genai is None:
        st.error("Google GenAI package is missing. Install it with: python -m pip install --upgrade google-genai")
        return
    if product_df.empty:
        st.info("There are no reviews for this product yet.")
        return

    # Use a limited, recent sample to reduce request size and response time.
    review_lines = []
    for row in product_df.head(40).itertuples(index=False):
        review_text = re.sub(r"\s+", " ", str(row.review))[:500]
        review_lines.append(
            f"Rating: {float(row.rating):.1f}/5 | "
            f"Sentiment: {row.sentiment} | Review: {review_text}"
        )

    prompt = f"""
You are a careful customer-feedback analyst.
Analyze customer reviews for this product: {product_name}

Rules:
- Sentiment labels are calculated from numeric ratings. Do not change them.
- Do not invent customer statements, product features, or statistics.
- Base conclusions only on the supplied reviews.
- If evidence is limited, clearly say so.
- Keep the response concise and practical.

Use these headings:
1. What customers like
2. What customers dislike
3. Common complaints
4. Suggested product improvements
5. Overall customer satisfaction

Analyze the following recent sample of up to 40 reviews:
{chr(10).join(review_lines)}
"""

    try:
        with st.spinner("Analyzing customer feedback with Gemini..."):
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )

        answer = getattr(response, "text", None)
        if answer and answer.strip():
            st.markdown(answer)
        else:
            st.warning("Gemini returned an empty response. Try again or check model access.")

    except Exception as exc:
        # Never display the API key, even if an SDK exception includes it.
        error_text = str(exc).replace(api_key, "[API KEY HIDDEN]")
        lower_error = error_text.lower()

        if "404" in lower_error or "not found" in lower_error or ("model" in lower_error and "not" in lower_error):
            st.error(
                f"The Gemini model '{GEMINI_MODEL}' is unavailable for this API key or endpoint. "
                "Check model access in Google AI Studio."
            )
        elif "401" in lower_error or "403" in lower_error or "api key" in lower_error or "permission" in lower_error:
            st.error(
                "Gemini authentication failed. Check that the API key is correct, active, "
                "and permitted to use the Gemini API."
            )
        elif "429" in lower_error or "quota" in lower_error or "resource_exhausted" in lower_error:
            st.error(
                "Gemini request quota or rate limit reached. Wait and try again, "
                "or review the quota for your API key."
            )
        elif "ssl" in lower_error or "certificate" in lower_error or "connect" in lower_error or "timeout" in lower_error:
            st.error(
                "Gemini could not connect. Check your internet connection, proxy, "
                "firewall and system certificate configuration."
            )
        else:
            st.error("Gemini could not complete the request.")
        st.caption(f"Technical details: {error_text[:700]}")


# ============================================================
# 6. PDF REPORT
# ============================================================

def create_pdf_report(df):
    if colors is None:
        raise RuntimeError("ReportLab is missing. Install it using: python -m pip install reportlab")

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        rightMargin=12 * mm, leftMargin=12 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SmallCell", parent=styles["BodyText"], fontSize=7,
        leading=9, textColor=colors.HexColor("#172033")
    ))
    story = [
        Paragraph("Smart Product Review Analyzer", styles["Title"]),
        Paragraph(
            f"Generated on {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
            styles["Normal"],
        ),
        Spacer(1, 8),
    ]

    if df.empty:
        story.append(Paragraph("No customer reviews have been recorded.", styles["Normal"]))
    else:
        story.append(Paragraph("Product Summary", styles["Heading2"]))
        summary = product_summary(df)
        table_data = [list(summary.columns)] + summary.astype(str).values.tolist()
        summary_table = Table(table_data, repeatRows=1)
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#172033")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white, colors.HexColor("#F8FAFC")
            ]),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.extend([summary_table, Spacer(1, 12), Paragraph("All Customer Reviews", styles["Heading2"])])

        review_data = [[
            "ID", "Customer ID", "Customer", "Product", "Rating",
            "Sentiment", "Review", "Date"
        ]]
        for row in df.itertuples(index=False):
            safe_review = re.sub(r"\s+", " ", str(row.review))
            review_data.append([
                str(row.review_id), str(row.customer_id),
                Paragraph(str(row.customer_name)[:70], styles["SmallCell"]),
                Paragraph(str(row.product_name)[:70], styles["SmallCell"]),
                f"{float(row.rating):.1f}",
                str(row.sentiment),
                Paragraph(safe_review[:500], styles["SmallCell"]),
                str(row.created_at)[:16],
            ])

        review_table = Table(
            review_data,
            repeatRows=1,
            colWidths=[12*mm, 22*mm, 25*mm, 30*mm, 13*mm, 18*mm, 95*mm, 27*mm],
        )
        review_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#172033")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white, colors.HexColor("#F8FAFC")
            ]),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(review_table)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


# ============================================================
# 7. STARTUP AND GLOBAL DATA
# ============================================================

@st.cache_resource
def initialize_database_once():
    """Create or migrate the database once per Streamlit server session."""
    create_database()
    return True


try:
    initialize_database_once()
    df = load_reviews()
except Exception as exc:
    st.error(f"Database startup error: {exc}")
    st.info(
        "Close the app, make a copy of your .db file, then restart. "
        "Do not delete your existing database."
    )
    st.stop()

st.title("📊 Smart Product Review Analyzer")
st.markdown(
    "Understand customer opinions, compare products and discover opportunities for improvement."
)
st.divider()


# ============================================================
# 8. SIDEBAR NAVIGATION AND OPTIONAL AI KEY
# ============================================================

with st.sidebar:
    st.markdown("## 📌 Navigation")
    page = st.radio(
        "Choose a section",
        [
            "Dashboard",
            "Add Customer Review",
            "Customer Management",
            "Download Reports",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("## 🤖 AI Settings")
    try:
        saved_api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        saved_api_key = ""

    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="Enter your API key",
        value=saved_api_key,
        help="The key is used only when you request an AI summary. It is not displayed in plain text.",
    )
    st.caption("AI summaries are optional. Other application features work without an API key.")


# ============================================================
# 9. DASHBOARD
# ============================================================

if page == "Dashboard":
    st.header("📈 Dashboard Overview")

    if df.empty:
        st.info("No customer reviews yet. Open **Add Customer Review** to enter the first review.")
    else:
        total_reviews = len(df)
        total_products = df["product_name"].nunique()
        total_customers = df["customer_id"].nunique()
        average_rating = df["rating"].mean()
        positive_count = int((df["sentiment"] == "Positive").sum())

        st.subheader("Overall Performance")
        metric_cols = st.columns(5)
        metrics = [
            ("Total Reviews", f"{total_reviews}"),
            ("Products", f"{total_products}"),
            ("Customers", f"{total_customers}"),
            ("Average Rating", f"{average_rating:.2f}/5"),
            ("Positive Reviews", f"{positive_count}"),
        ]
        for col, (label, value) in zip(metric_cols, metrics):
            col.metric(label, value)

        st.divider()
        st.subheader("📋 Product Comparison")
        summary = product_summary(df)
        st.dataframe(summary, use_container_width=True, hide_index=True)

        csv_summary = summary.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download Product Comparison CSV",
            data=csv_summary,
            file_name="product_comparison.csv",
            mime="text/csv",
        )

        st.divider()
        st.subheader("📊 Individual Product Analysis")
        st.caption("Select one product at a time. This avoids rendering charts for every product on each dashboard refresh.")
        product_names = sorted(df["product_name"].dropna().unique())
        selected_product = st.selectbox(
            "Choose a product to view detailed analytics",
            product_names,
            key="detail_product_select",
        )
        product_df = df[df["product_name"] == selected_product].copy()

        positive = int((product_df["sentiment"] == "Positive").sum())
        neutral = int((product_df["sentiment"] == "Neutral").sum())
        negative = int((product_df["sentiment"] == "Negative").sum())

        with st.container(border=True):
            st.markdown(f"### 📦 {selected_product}")
            st.markdown("**Product Review Overview**")
            cols = st.columns(5)
            cols[0].metric("Total Reviews", len(product_df))
            cols[1].metric("Unique Customers", product_df["customer_id"].nunique())
            cols[2].metric("Positive", positive)
            cols[3].metric("Neutral", neutral)
            cols[4].metric("Negative", negative)

            st.markdown("**Customer Review Contributions**")
            contributions = (
                product_df.groupby(["customer_id", "customer_name"])
                .size().reset_index(name="Review Count")
                .sort_values("Review Count", ascending=False)
            )
            st.dataframe(contributions, use_container_width=True, hide_index=True)

            show_product_charts(product_df, selected_product)

            with st.expander(f"View all reviews for {selected_product}"):
                display_df = product_df[[
                    "review_id", "customer_id", "customer_name", "rating",
                    "sentiment", "review", "created_at"
                ]].rename(columns={
                    "review_id": "Review ID",
                    "customer_id": "Customer ID",
                    "customer_name": "Customer Name",
                    "rating": "Rating",
                    "sentiment": "Sentiment",
                    "review": "Review",
                    "created_at": "Date",
                })
                st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("🤖 AI-Powered Product Insights")
        ai_products = sorted(df["product_name"].dropna().unique())
        selected_ai_product = st.selectbox(
            "Choose a product for AI analysis",
            ai_products,
            key="ai_product_select",
        )
        st.caption(
            "Generate a summary of customer likes, dislikes, common complaints and improvement suggestions."
        )
        if st.button("Generate AI Summary", type="primary"):
            selected_df = df[df["product_name"] == selected_ai_product]
            generate_ai_summary(selected_ai_product, selected_df, api_key)

    st.divider()
    st.markdown(
        "<div style='text-align:center;color:#334155;font-weight:600;'>"
        "Smart Product Review Analyzer</div>"
        "<div style='text-align:center;color:#475569;'>"
        "Making customer feedback easier to understand.<br>"
        "Customer Feedback Analytics | AI-Powered Insights</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 10. ADD CUSTOMER REVIEW
# ============================================================

elif page == "Add Customer Review":
    st.header("➕ Add Customer Review")
    st.write("Enter the customer's details and feedback below.")

    with st.form("add_review_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            customer_id = st.text_input("Customer ID", placeholder="Example: CUST001")
            customer_name = st.text_input("Customer Name", placeholder="Enter customer name")
        with col2:
            product_name = st.text_input("Product Name", placeholder="Example: HP Laptop")
            rating = st.number_input(
                "Rating (1.0 to 5.0)",
                min_value=1.0,
                max_value=5.0,
                value=4.0,
                step=0.1,
                format="%.1f",
            )

        review_text = st.text_area(
            "Customer Review",
            placeholder="Write the customer's feedback here...",
            height=140,
        )
        submitted = st.form_submit_button("Save Customer Review", type="primary")

    if submitted:
        if not all([
            customer_id.strip(), customer_name.strip(),
            product_name.strip(), review_text.strip()
        ]):
            st.error("Please complete all fields before saving the review.")
        else:
            try:
                save_review(customer_id, customer_name, product_name, rating, review_text)
                st.success(
                    f"Review saved. Rating-based sentiment: **{sentiment_from_rating(rating)}**."
                )
                st.rerun()
            except Exception as exc:
                st.error(f"Could not save the review: {exc}")


# ============================================================
# 11. CUSTOMER MANAGEMENT
# ============================================================

elif page == "Customer Management":
    st.header("👥 Customer Management")

    if df.empty:
        st.info("There are no customer records yet.")
    else:
        search_term = st.text_input(
            "Search by Customer ID or Customer Name",
            placeholder="Enter customer ID or name",
        )
        customer_df = df.copy()
        if search_term.strip():
            term = search_term.strip().lower()
            mask = (
                customer_df["customer_id"].astype(str).str.lower().str.contains(term, na=False)
                | customer_df["customer_name"].astype(str).str.lower().str.contains(term, na=False)
            )
            customer_df = customer_df[mask]

        if customer_df.empty:
            st.warning("No matching customer was found.")
        else:
            stats = (
                customer_df.groupby(["customer_id", "customer_name"])
                .agg(
                    Total_Reviews=("review_id", "count"),
                    Positive=("sentiment", lambda x: int((x == "Positive").sum())),
                    Neutral=("sentiment", lambda x: int((x == "Neutral").sum())),
                    Negative=("sentiment", lambda x: int((x == "Negative").sum())),
                    Products=("product_name", "nunique"),
                )
                .reset_index()
                .rename(columns={
                    "customer_id": "Customer ID",
                    "customer_name": "Customer Name",
                })
            )
            st.subheader("Customer Review Statistics")
            st.dataframe(stats, use_container_width=True, hide_index=True)

            st.subheader("Customer Reviews")
            st.dataframe(
                customer_df[[
                    "review_id", "customer_id", "customer_name", "product_name",
                    "rating", "sentiment", "review", "created_at"
                ]].rename(columns={
                    "review_id": "Review ID",
                    "customer_id": "Customer ID",
                    "customer_name": "Customer Name",
                    "product_name": "Product",
                    "rating": "Rating",
                    "sentiment": "Sentiment",
                    "review": "Review",
                    "created_at": "Date",
                }),
                use_container_width=True,
                hide_index=True,
            )

            st.divider()
            st.subheader("Delete One Individual Review")
            st.warning("Only the selected review will be deleted. Other reviews will remain unchanged.")
            delete_options = {
                f"Review #{int(row.review_id)} | {row.customer_name} ({row.customer_id}) | "
                f"{row.product_name} | {row.rating:.1f}/5 | {str(row.review)[:55]}":
                int(row.review_id)
                for row in customer_df.itertuples(index=False)
            }
            selected_label = st.selectbox(
                "Choose the review to delete",
                list(delete_options.keys()),
                key="delete_review_choice",
            )
            confirm_delete = st.checkbox("I confirm that I want to delete this review.")
            if st.button("Delete Selected Review", disabled=not confirm_delete):
                try:
                    delete_review(delete_options[selected_label])
                    st.success("The selected review was deleted.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not delete the review: {exc}")


# ============================================================
# 12. DOWNLOAD REPORTS
# ============================================================

elif page == "Download Reports":
    st.header("📥 Download Reports")

    if df.empty:
        st.info("Add customer reviews before downloading reports.")
    else:
        st.subheader("Download All Customer Reviews")
        export_df = df[[
            "review_id", "customer_id", "customer_name", "product_name",
            "rating", "sentiment", "review", "created_at"
        ]].rename(columns={
            "review_id": "Review ID",
            "customer_id": "Customer ID",
            "customer_name": "Customer Name",
            "product_name": "Product",
            "rating": "Rating",
            "sentiment": "Sentiment",
            "review": "Review",
            "created_at": "Created At",
        })
        st.download_button(
            "Download All Reviews CSV",
            data=export_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="all_customer_reviews.csv",
            mime="text/csv",
        )

        st.subheader("Download Product Comparison")
        summary = product_summary(df)
        st.download_button(
            "Download Product Summary CSV",
            data=summary.to_csv(index=False).encode("utf-8-sig"),
            file_name="product_summary.csv",
            mime="text/csv",
        )

        st.subheader("Download PDF Report")
        try:
            pdf_data = create_pdf_report(df)
            st.download_button(
                "Download Complete PDF Report",
                data=pdf_data,
                file_name="smart_product_review_report.pdf",
                mime="application/pdf",
            )
        except Exception as exc:
            st.error(f"PDF report could not be created: {exc}")
            st.caption("Install the PDF dependency with: python -m pip install reportlab")


# ============================================================
# 13. FOOTER
# ============================================================

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#475569;font-size:13px;'>"
    "Smart Product Review Analyzer · Customer Feedback Analytics"
    "</div>",
    unsafe_allow_html=True,
)
