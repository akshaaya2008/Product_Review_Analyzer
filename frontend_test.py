
import streamlit as st

# =========================================================
# SMART PRODUCT REVIEW ANALYZER
# A clean and user-friendly application frontend
# =========================================================

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Product Review Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM DESIGN AND COLOURS
# =========================================================

st.markdown("""
<style>

/* MAIN APPLICATION BACKGROUND */

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #F4F7FB !important;
}

/* MAIN CONTENT TEXT */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: #172033 !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] li {
    color: #334155 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #172033 !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

/* TEXT INPUT */

[data-testid="stMain"] input,
[data-testid="stMain"] textarea {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 9px !important;
}

/* INPUT PLACEHOLDERS */

[data-testid="stMain"] input::placeholder,
[data-testid="stMain"] textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}

/* INPUT LABELS */

[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
    color: #263449 !important;
    font-weight: 600 !important;
}

/* NUMBER INPUT BUTTONS */

[data-testid="stNumberInput"] button {
    background-color: #FFFFFF !important;
    color: #172033 !important;
}

/* SELECT BOX */

[data-testid="stMain"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    border-color: #CBD5E1 !important;
}

/* BUTTONS */

[data-testid="stMain"] .stButton button,
[data-testid="stMain"] .stFormSubmitButton button {
    background-color: #0F766E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 9px !important;
    padding: 10px 20px !important;
    font-weight: 600 !important;
}

[data-testid="stMain"] .stButton button *,
[data-testid="stMain"] .stFormSubmitButton button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stMain"] .stButton button:hover,
[data-testid="stMain"] .stFormSubmitButton button:hover {
    background-color: #115E59 !important;
}

/* METRIC CARDS */

.metric-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
}

.metric-label {
    color: #64748B !important;
    font-size: 14px;
    margin-bottom: 10px;
}

.metric-value {
    color: #142238 !important;
    font-size: 28px;
    font-weight: 700;
}

.metric-description {
    color: #475569 !important;
    font-size: 12px;
    margin-top: 8px;
}

/* LIGHT INFORMATION PANEL */

.notice-card {
    background-color: #E6F4F1 !important;
    border: 1px solid #B7DED5;
    border-left: 5px solid #0F766E;
    border-radius: 12px;
    padding: 20px;
    margin: 10px 0 20px 0;
}

.notice-title {
    color: #134E4A !important;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 7px;
}

.notice-message {
    color: #234B47 !important;
    font-size: 14px;
    line-height: 1.6;
}

/* FEATURE CARDS */

.feature-card {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0;
    border-radius: 13px;
    padding: 22px;
    min-height: 145px;
}

.feature-title {
    color: #172033 !important;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 10px;
}

.feature-description {
    color: #475569 !important;
    font-size: 14px;
    line-height: 1.6;
}

/* PAGE SUBTITLE */

.page-subtitle {
    color: #64748B !important;
    font-size: 15px;
    line-height: 1.6;
}

/* DIVIDERS */

hr {
    border-color: #E2E8F0 !important;
}

/* FOOTER */

.footer-text {
    color: #64748B !important;
    font-size: 12px;
}

/* PAGE SPACING */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def show_notice(title, message):

    """Display a readable information panel."""

    st.markdown(
        f"""
        <div class="notice-card">
            <div class="notice-title">{title}</div>
            <div class="notice-message">{message}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_feature(title, description):

    """Display a feature card."""

    st.markdown(
        f"""
        <div class="feature-card">
            <div class="feature-title">{title}</div>
            <div class="feature-description">
                {description}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.title("📊 Review Analyzer")

    st.caption("Customer Intelligence Platform")

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Choose a page",
        [
            "Dashboard",
            "Add Review",
            "Product Analysis",
            "AI Insights",
            "Review Management",
            "Settings"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("**Our purpose**")

    st.caption(
        "Helping businesses understand their customers "
        "and make better product decisions."
    )

    st.write("")

    st.caption("Smart Product Review Analyzer")


# =========================================================
# DASHBOARD PAGE
# =========================================================

if page == "Dashboard":

    st.title("Welcome to your dashboard 👋")

    st.markdown(
        '<div class="page-subtitle">'
        'Your customer feedback overview, all in one place.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.write("")

    # DASHBOARD METRICS

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "Total Reviews", "0", "Customer feedback received"),
        (col2, "Average Rating", "0.00 / 5", "Overall product rating"),
        (col3, "Positive Reviews", "0", "Happy customer feedback"),
        (col4, "Negative Reviews", "0", "Feedback needing attention")
    ]

    for column, label, value, description in metrics:

        with column:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-description">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")
    st.write("")

    # CUSTOMER INSIGHTS

    st.subheader("Let's understand your customers")

    show_notice(
        "Your dashboard is ready!",
        "Once you add customer reviews, their ratings, opinions "
        "and product trends will appear here. You can use these "
        "insights to understand what customers appreciate and "
        "where your products could improve."
    )

    # FEATURE CARDS

    col1, col2 = st.columns(2)

    with col1:

        show_feature(
            "📈 Customer sentiment",
            "Understand whether customers feel positive, "
            "negative or neutral about your products."
        )

    with col2:

        show_feature(
            "🎯 Product improvement",
            "Find common customer complaints and identify "
            "areas where your products can improve."
        )

    st.write("")
    st.write("")

    # GETTING STARTED

    st.subheader("Getting started")

    st.write(
        "Start by adding a product review. Your feedback "
        "will become part of the product analysis."
    )

    if st.button("Add your first review"):

        st.session_state["navigation_page"] = "Add Review"
        st.rerun()


# =========================================================
# ADD REVIEW PAGE
# =========================================================

elif page == "Add Review":

    st.title("Share your product experience")

    st.markdown(
        '<div class="page-subtitle">'
        'Every opinion matters. Tell us about your experience '
        'so businesses can understand what customers really think.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    with st.form("customer_review_form"):

        st.subheader("Product details")

        product = st.text_input(
            "Product name",
            placeholder="Example: Samsung Galaxy S24"
        )

        rating = st.number_input(
            "Your rating",
            min_value=0.0,
            max_value=5.0,
            value=5.0,
            step=0.1,
            format="%.2f",
            help="Enter any decimal rating from 0.00 to 5.00."
        )

        review = st.text_area(
            "Your experience",
            placeholder=(
                "What did you like about the product? "
                "Was there anything that could be better?"
            ),
            height=160
        )

        submitted = st.form_submit_button(
            "Submit Review",
            use_container_width=True
        )

        if submitted:

            if not product.strip():

                st.warning(
                    "Please enter the product name before submitting."
                )

            elif not review.strip():

                st.warning(
                    "Please share a few words about your experience."
                )

            elif not 0 <= rating <= 5:

                st.warning(
                    "Your rating must be between 0.00 and 5.00."
                )

            else:

                show_notice(
                    "Thank you for your feedback!",
                    "Your review has passed the form checks. "
                    "Here is a quick look at the information you entered."
                )

                st.write("**Your review details**")

                st.write(f"Product: {product.strip()}")
                st.write(f"Rating: {rating:.2f} / 5")
                st.write(f"Review: {review.strip()}")

                st.caption(
                    "This frontend demonstration does not yet save "
                    "the review to the project database."
                )


# =========================================================
# PRODUCT ANALYSIS PAGE
# =========================================================

elif page == "Product Analysis":

    st.title("Product Analysis")

    st.markdown(
        '<div class="page-subtitle">'
        'Take a closer look at how customers feel about each product.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Product performance")

    show_notice(
        "Product analysis is ready for your data.",
        "Once reviews are connected, you will be able to explore "
        "individual product ratings, sentiment charts and "
        "common customer complaints."
    )

    st.subheader("What you can explore")

    st.markdown("""
    - Average customer rating
    - Positive, negative and neutral review distribution
    - Product rating distribution
    - Common customer complaints
    - Customer feedback trends
    """)


# =========================================================
# AI INSIGHTS PAGE
# =========================================================

elif page == "AI Insights":

    st.title("AI-Powered Customer Insights")

    st.markdown(
        '<div class="page-subtitle">'
        'Understand the bigger picture behind customer feedback.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    show_notice(
        "Your AI insights workspace",
        "After connecting your review data and AI service, "
        "this page will summarize customer opinions and highlight "
        "recurring concerns."
    )

    st.subheader("What the AI analysis will cover")

    st.markdown("""
    - What customers appreciate
    - What customers are unhappy about
    - Frequently reported problems
    - Suggestions for product improvement
    - Overall customer opinion
    """)


# =========================================================
# REVIEW MANAGEMENT PAGE
# =========================================================

elif page == "Review Management":

    st.title("Review Management")

    st.markdown(
        '<div class="page-subtitle">'
        'Keep customer feedback organized and easy to review.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    show_notice(
        "Your review workspace is ready.",
        "Once the database is connected, submitted reviews "
        "will be displayed here. You will be able to view "
        "and manage customer feedback."
    )


# =========================================================
# SETTINGS PAGE
# =========================================================

elif page == "Settings":

    st.title("Application Settings")

    st.markdown(
        '<div class="page-subtitle">'
        'Manage the settings used by your review analysis application.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("AI Settings")

    st.write(
        "Your Google AI API key is used to generate customer "
        "feedback summaries. Keep your key private."
    )

    api_key = st.text_input(
        "Google AI API key",
        type="password",
        placeholder="Enter your API key",
        help="Your API key should not be shared with anyone."
    )

    if st.button("Save API Key"):

        if api_key.strip():

            st.session_state["api_key"] = api_key.strip()

            st.success(
                "Your API key has been saved for this session."
            )

        else:

            st.warning("Please enter your API key first.")

    st.divider()

    st.subheader("About this application")

    st.write(
        "Smart Product Review Analyzer helps businesses "
        "understand customer feedback using Natural Language "
        "Processing, data visualization and AI."
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    '<div class="footer-text">'
    'Smart Product Review Analyzer | '
    'Making customer feedback easier to understand.'
    '</div>',
    unsafe_allow_html=True
)
