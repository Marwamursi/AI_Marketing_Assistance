
from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st


# =========================================================
# 1. CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"

CAMPAIGN_DIR = OUTPUT_DIR / "target_audiences"
CAMPAIGN_PLAN_FILE = OUTPUT_DIR / "campaign_plan.json"
MEDIA_DIR = OUTPUT_DIR / "campaign_media"

MEDIA_RESULTS_FILE = OUTPUT_DIR / "campaign_media_results.csv"
PRODUCT_RECOMMENDATIONS_FILE = OUTPUT_DIR / "segment_product_recommendations.csv"
SIMULATION_RESULTS_FILE = OUTPUT_DIR / "campaign_simulation_results.csv"

st.set_page_config(
    page_title="MarketMind AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. GLOBAL DARK THEME
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --background: #0C1217;
    --surface: #121A22;
    --surface-light: #18232D;
    --border: #243240;
    --primary: #14B8A6;
    --primary-soft: #5EEAD4;
    --secondary: #38BDF8;
    --accent: #F59E0B;
    --text: #F1F5F9;
    --muted: #8FA3B5;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, h4,
div[data-testid="stMetricValue"],
section[data-testid="stSidebar"] h1 {
    font-family: 'Space Grotesk', sans-serif !important;
}

.stApp {
    background:
        radial-gradient(1100px 500px at 100% -10%, rgba(20,184,166,0.10), transparent 60%),
        radial-gradient(900px 420px at -10% 0%, rgba(245,158,11,0.06), transparent 55%),
        var(--background);
    color: var(--text);
}

/* Top header bar */

header[data-testid="stHeader"],
div[data-testid="stToolbar"],
div[data-testid="stDecoration"] {
    background: transparent !important;
}

header[data-testid="stHeader"] * {
    color: var(--muted) !important;
}

/* Main layout */


.main .block-container {
    max-width: 1500px;
    padding: 2.2rem 2.5rem 3rem 2.5rem;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #0A1016;
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] > div {
    padding: 1.5rem 1rem;
}

section[data-testid="stSidebar"] h1 {
    color: var(--primary-soft);
    font-size: 1.7rem;
    font-weight: 800;
}

section[data-testid="stSidebar"] p {
    color: var(--muted);
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 6px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    padding: 11px 14px;
    border-radius: 999px;
    border: 1px solid transparent;
    transition: 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: var(--surface-light);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(20,184,166,0.14);
    border-color: rgba(20,184,166,0.55);
}

/* Headings */

h1 {
    color: #F8FAFC !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #E2E8F0 !important;
    font-weight: 700 !important;
}

p, label, li {
    color: #CBD5E1;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--primary);
    padding: 20px;
    border-radius: 14px;
    min-height: 115px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.25);
}

div[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

div[data-testid="stMetricValue"] {
    color: var(--primary-soft) !important;
    font-size: 1.8rem;
    font-weight: 800;
}

/* Buttons */

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(100deg, #14B8A6, #0EA5A4);
    color: #04201E;
    border: none;
    border-radius: 999px;
    padding: 0.65rem 1.4rem;
    font-weight: 700;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(100deg, #2DD4BF, #14B8A6);
    color: #04201E;
    transform: translateY(-1px);
    border: none;
}

/* Inputs */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] > div,
.stNumberInput input {
    background: #101921 !important;
    color: #F1F5F9 !important;
    border: 1px solid #2B3B4A !important;
    border-radius: 10px !important;
}

/* Tables */

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

/* Charts */

div[data-testid="stPlotlyChart"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 10px;
}

/* Dividers */

hr {
    border-color: var(--border) !important;
}

/* Alerts */

div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Captions */

.stCaption {
    color: var(--muted) !important;
}

/* Containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--border);
    border-radius: 16px;
}

/* Scrollbar */

::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: #0C1217;
}

::-webkit-scrollbar-thumb {
    background: #2F4152;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

px.defaults.template = "plotly_dark"
pio.templates["plotly_dark"].layout.update(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=["#14B8A6", "#38BDF8", "#F59E0B", "#A3E635", "#F472B6", "#8FA3B5"],
)


# =========================================================
# 3. DATA LOADING
# =========================================================

@st.cache_data
def load_data():

    rfm = pd.read_csv(OUTPUT_DIR / "customer_rfm.csv")
    segments = pd.read_csv(OUTPUT_DIR / "customer_segments.csv")
    summary = pd.read_csv(OUTPUT_DIR / "segment_summary.csv")
    products = pd.read_csv(OUTPUT_DIR / "product_performance.csv")

    return rfm, segments, summary, products


@st.cache_data
def load_campaign_data():

    if not CAMPAIGN_DIR.exists():
        return {}

    files = sorted(CAMPAIGN_DIR.glob("*.csv"))

    return {
        file.stem: pd.read_csv(file)
        for file in files
    }


@st.cache_data
def load_campaign_plans():

    if not CAMPAIGN_PLAN_FILE.exists():
        return []

    with open(CAMPAIGN_PLAN_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


@st.cache_data
def load_optional_csv(file_path):

    if file_path.exists():
        return pd.read_csv(file_path)

    return pd.DataFrame()


rfm, segments, summary, products = load_data()

campaign_data = load_campaign_data()
campaign_plans = load_campaign_plans()

media_results = load_optional_csv(MEDIA_RESULTS_FILE)
product_recommendations = load_optional_csv(PRODUCT_RECOMMENDATIONS_FILE)
simulation_results = load_optional_csv(SIMULATION_RESULTS_FILE)


# =========================================================
# 4. SEGMENT AND CAMPAIGN INFORMATION
# =========================================================

segment_names = {
    0: "High Value Customers",
    1: "At-Risk Customers",
    2: "Recent Customers",
    3: "Regular Customers",
}

segments["Segment"] = segments["Cluster"].map(segment_names)
summary["Segment"] = summary["Cluster"].map(segment_names)

campaign_names = {
    "C01_VIP_Early_Access": "C01 - VIP Early Access",
    "C02_Loyalty_Tier_Program": "C02 - Loyalty Tier Program",
    "C03_Refer_a_Friend": "C03 - Refer a Friend",
    "C04_We_Miss_You": "C04 - We Miss You",
    "C05_Feedback_Survey": "C05 - Feedback Survey",
    "C06_Reminder_Ads": "C06 - Reminder Ads",
    "C07_Second_Purchase": "C07 - Second Purchase",
    "C08_Product_Discovery": "C08 - Product Discovery",
    "C09_Smart_Bundles": "C09 - Smart Bundles",
    "C10_Seasonal_Stock_Up": "C10 - Seasonal Stock Up",
}


def get_campaign(campaign_id):

    return next(
        (
            item for item in campaign_plans
            if item.get("campaign_id") == campaign_id
        ),
        {},
    )


def get_campaign_audience(campaign_id):

    matching = [
        key for key in campaign_data
        if key.startswith(campaign_id)
    ]

    if not matching:
        return pd.DataFrame()

    return campaign_data[matching[0]].copy()


def section_header(title, description=None):

    st.markdown(f"# {title}")

    if description:
        st.caption(description)


def metric_row(items):

    columns = st.columns(len(items))

    for column, (label, value) in zip(columns, items):

        column.metric(label, value)


# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("# MarketMind AI")

    st.caption("INTELLIGENT MARKETING PLATFORM")

    st.divider()

    pages = [
        "Overview",
        "Customer Analytics",
        "Lead Targeting",
        "Campaign Studio",
        "Media Studio",
        "Communication Center",
        "Campaign Simulation",
        "Performance Analytics",
    ]

    selected_page = st.radio(
        "WORKSPACE",
        pages,
        label_visibility="visible",
    )

    st.divider()

    st.markdown("**Platform Status**")

    st.markdown(
        """
        <div style="
            background:#15212B;
            border:1px solid #243240;
            border-radius:10px;
            padding:12px;
        ">
            <span style="color:#34D399;">●</span>
            <span style="color:#CBD5E1;"> Local platform active</span>
            <br>
            <small style="color:#8FA3B5;">
                AI Marketing Workspace
            </small>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    st.caption("MarketMind AI | 2026")


# =========================================================
# 6. OVERVIEW
# =========================================================

if selected_page == "Overview":

    st.markdown(
        """
        <div style="
            background:linear-gradient(110deg,#0F2A2E,#10263A,#121A22);
            border:1px solid #134E4A;
            border-radius:18px;
            padding:32px;
            margin-bottom:25px;
        ">
            <div style="
                color:#5EEAD4;
                font-size:13px;
                font-weight:700;
                letter-spacing:2px;
            ">
                AI-POWERED MARKETING INTELLIGENCE
            </div>
            <h1 style="
                color:white;
                font-size:34px;
                margin:12px 0;
            ">
                Welcome to MarketMind AI
            </h1>
            <p style="
                color:#CCFBF1;
                font-size:15px;
                max-width:750px;
                line-height:1.8;
            ">
                Transform customer data into intelligent marketing decisions.
                Discover valuable audiences, create AI-powered campaigns,
                generate advertising media and evaluate campaign performance.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    media_count = (
        len(list(MEDIA_DIR.glob("*.webp")))
        if MEDIA_DIR.exists()
        else 0
    )

    total_revenue = rfm["Monetary"].sum()

    metric_row([
        ("Total Customers", f"{len(rfm):,}"),
        ("Customer Segments", f"{segments['Cluster'].nunique()}"),
        ("Marketing Campaigns", f"{len(campaign_plans)}"),
        ("Generated Media", f"{media_count}"),
    ])

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.subheader("Customer Distribution")

        fig = px.pie(
            summary,
            names="Segment",
            values="Customer_Count",
            hole=0.65,
            color_discrete_sequence=[
                "#14B8A6",
                "#38BDF8",
                "#F59E0B",
                "#5EEAD4",
            ],
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend_title_text="Segments",
            margin=dict(t=20, b=20, l=10, r=10),
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.subheader("Business Overview")

        st.metric(
            "Historical Customer Revenue",
            f"${total_revenue:,.2f}"
        )

        st.metric(
            "Average Customer Value",
            f"${rfm['Monetary'].mean():,.2f}"
        )

        st.metric(
            "Average Purchase Frequency",
            f"{rfm['Frequency'].mean():.2f}"
        )

        st.metric(
            "Total Products Analyzed",
            f"{len(products):,}"
        )

    st.divider()

    st.subheader("Platform Modules")

    module_data = [
        ("Customer Intelligence", "Understand customer behavior using RFM analysis and segmentation."),
        ("Lead Targeting", "Identify customer groups for focused marketing campaigns."),
        ("Campaign Studio", "Generate and customize marketing strategies and content."),
        ("Media Studio", "Create AI-generated advertising visuals."),
        ("Communication Center", "Prepare personalized email and SMS drafts."),
        ("Campaign Simulation", "Estimate campaign reach, engagement and conversions."),
        ("Performance Analytics", "Compare campaign results and identify top performers."),
    ]

    module_columns = st.columns(2)

    for index, (name, description) in enumerate(module_data):

        with module_columns[index % 2]:

            with st.container(border=True):

                st.markdown(f"**{name}**")
                st.caption(description)

    st.divider()

    st.caption(
        "Historical figures are based on the Online Retail dataset. "
        "Campaign performance figures are simulated estimates."
    )


# =========================================================
# 7. CUSTOMER ANALYTICS
# =========================================================

elif selected_page == "Customer Analytics":

    section_header(
        "Customer Analytics",
        "Understand customer behavior, value and purchasing patterns.",
    )

    metric_row([
        ("Total Customers", f"{len(rfm):,}"),
        ("Historical Revenue", f"${rfm['Monetary'].sum():,.2f}"),
        ("Average Customer Value", f"${rfm['Monetary'].mean():,.2f}"),
        ("Average Frequency", f"{rfm['Frequency'].mean():.2f}"),
    ])

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Customer Distribution")

        fig = px.pie(
            summary,
            names="Segment",
            values="Customer_Count",
            hole=0.5,
            color_discrete_sequence=[
                "#14B8A6", "#38BDF8", "#F59E0B", "#5EEAD4"
            ],
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.subheader("Revenue by Segment")

        segment_revenue = (
            segments.groupby("Segment", as_index=False)["Monetary"]
            .sum()
            .rename(columns={"Monetary": "Total Revenue"})
        )

        fig = px.bar(
            segment_revenue,
            x="Segment",
            y="Total Revenue",
            color="Segment",
            text_auto=".2s",
            color_discrete_sequence=[
                "#14B8A6", "#38BDF8", "#F59E0B", "#5EEAD4"
            ],
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Segment Performance")

    display_summary = summary[
        ["Segment", "Customer_Count", "Recency", "Frequency", "Monetary"]
    ].rename(
        columns={
            "Customer_Count": "Customers",
            "Recency": "Average Recency",
            "Frequency": "Average Frequency",
            "Monetary": "Average Customer Value",
        }
    )

    st.dataframe(
        display_summary.round(2),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("Customer Explorer")

    selected_segment = st.selectbox(
        "Select Customer Segment",
        ["All Segments"] + list(segment_names.values()),
    )

    filtered = segments.copy()

    if selected_segment != "All Segments":

        filtered = filtered[
            filtered["Segment"] == selected_segment
        ]

    st.metric("Customers in Selection", f"{len(filtered):,}")

    st.dataframe(
        filtered[
            ["CustomerID", "Segment", "Recency", "Frequency", "Monetary"]
        ].sort_values("Monetary", ascending=False),
        use_container_width=True,
        hide_index=True,
    )


# =========================================================
# 8. LEAD TARGETING
# =========================================================

elif selected_page == "Lead Targeting":

    section_header(
        "Lead Targeting",
        "Explore customer audiences selected for each marketing campaign.",
    )

    if not campaign_data:

        st.warning("No campaign audience files were found.")

    else:

        selected_campaign = st.selectbox(
            "Select Marketing Campaign",
            list(campaign_data.keys()),
            format_func=lambda x: campaign_names.get(x, x),
        )

        audience = campaign_data[selected_campaign].copy()

        st.divider()

        st.subheader(
            campaign_names.get(selected_campaign, selected_campaign)
        )

        metric_items = [
            ("Targeted Customers", f"{len(audience):,}")
        ]

        if "Monetary" in audience.columns:
            metric_items.append(
                ("Average Customer Value", f"${audience['Monetary'].mean():,.2f}")
            )

        if "Frequency" in audience.columns:
            metric_items.append(
                ("Average Frequency", f"{audience['Frequency'].mean():.2f}")
            )

        if "Recency" in audience.columns:
            metric_items.append(
                ("Average Recency", f"{audience['Recency'].mean():.1f} days")
            )

        metric_row(metric_items)

        st.divider()

        st.subheader("Audience Filters")

        if "Monetary" in audience.columns:

            min_value = float(audience["Monetary"].min())
            max_value = float(audience["Monetary"].max())

            if min_value < max_value:

                selected_range = st.slider(
                    "Customer Monetary Value",
                    min_value=min_value,
                    max_value=max_value,
                    value=(min_value, max_value),
                    format="$%.2f",
                )

                audience = audience[
                    audience["Monetary"].between(*selected_range)
                ]

        st.metric(
            "Filtered Audience",
            f"{len(audience):,}"
        )

        st.dataframe(
            audience.sort_values(
                "Monetary",
                ascending=False
            ) if "Monetary" in audience.columns else audience,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download Target Audience",
            data=audience.to_csv(index=False).encode("utf-8"),
            file_name=f"{selected_campaign}_audience.csv",
            mime="text/csv",
        )

        st.caption(
            "The dataset does not contain actual email addresses or phone numbers."
        )


# =========================================================
# 9. CAMPAIGN STUDIO
# =========================================================

elif selected_page == "Campaign Studio":

    section_header(
        "Campaign Studio",
        "Create, customize and export AI-generated marketing campaigns.",
    )

    if not campaign_plans:

        st.warning("No campaign plans were found.")

    else:

        campaign_ids = [
            item.get("campaign_id")
            for item in campaign_plans
            if item.get("campaign_id")
        ]

        selected_id = st.selectbox(
            "Select Campaign",
            campaign_ids,
        )

        campaign = get_campaign(selected_id)

        st.divider()

        st.subheader(campaign.get("title", "Untitled Campaign"))

        metric_row([
            ("Campaign ID", selected_id),
            ("Target Segment", campaign.get("segment", "N/A")),
            ("Channel", campaign.get("channel", "N/A")),
        ])

        st.divider()

        st.subheader("Campaign Strategy")

        with st.container(border=True):

            st.markdown("**Objective**")
            st.write(campaign.get("objective", "Not specified"))

            st.markdown("**Concept**")
            st.write(campaign.get("concept", "Not specified"))

            st.markdown("**Campaign Mechanic**")
            st.write(campaign.get("mechanic", "Not specified"))

            st.markdown("**Success Metric**")
            st.write(campaign.get("success_metric_to_measure", "Not specified"))

        st.divider()

        st.subheader("Content Editor")

        edited = campaign.copy()

        edited["subject_line"] = st.text_input(
            "Subject Line",
            value=campaign.get("subject_line", ""),
            key=f"{selected_id}_subject",
        )

        edited["headline"] = st.text_input(
            "Headline",
            value=campaign.get("headline", ""),
            key=f"{selected_id}_headline",
        )

        edited["body"] = st.text_area(
            "Campaign Body",
            value=campaign.get("body", ""),
            height=180,
            key=f"{selected_id}_body",
        )

        edited["call_to_action"] = st.text_input(
            "Call to Action",
            value=campaign.get("call_to_action", ""),
            key=f"{selected_id}_cta",
        )

        st.divider()

        st.subheader("Live Campaign Preview")

        with st.container(border=True):

            st.markdown(f"### {edited['headline']}")

            st.caption(f"Subject: {edited['subject_line']}")

            st.write(edited["body"])

            st.markdown(
                f"**{edited['call_to_action']}**"
            )

        st.download_button(
            "Download Campaign JSON",
            data=json.dumps(
                edited,
                indent=4,
                ensure_ascii=False,
            ).encode("utf-8"),
            file_name=f"{selected_id}_campaign.json",
            mime="application/json",
        )


# =========================================================
# 10. MEDIA STUDIO
# =========================================================

elif selected_page == "Media Studio":

    section_header(
        "Media Studio",
        "Explore and download AI-generated advertising visuals.",
    )

    if not MEDIA_DIR.exists():

        st.warning("The campaign media folder was not found.")

    else:

        media_files = sorted(MEDIA_DIR.glob("*.webp"))

        if not media_files:

            st.warning("No advertising images were found.")

        else:

            campaign_ids = [
                item.get("campaign_id")
                for item in campaign_plans
                if item.get("campaign_id")
            ]

            selected_id = st.selectbox(
                "Select Campaign",
                campaign_ids,
            )

            campaign = get_campaign(selected_id)

            matching_images = [
                file for file in media_files
                if file.name.lower().startswith(selected_id.lower() + "_")
            ]

            st.divider()

            st.subheader(campaign.get("title", selected_id))

            left, right = st.columns([1.5, 1])

            with left:

                if matching_images:

                    image_path = matching_images[0]

                    st.image(
                        str(image_path),
                        use_container_width=True,
                    )

                    with open(image_path, "rb") as file:
                        image_bytes = file.read()

                    st.download_button(
                        "Download Advertising Image",
                        data=image_bytes,
                        file_name=image_path.name,
                        mime="image/webp",
                    )

                else:

                    st.warning(
                        "No generated image was found for this campaign."
                    )

            with right:

                with st.container(border=True):

                    st.markdown("**Campaign Information**")

                    st.write(
                        f"Campaign ID: {selected_id}"
                    )

                    st.write(
                        f"Segment: {campaign.get('segment', 'N/A')}"
                    )

                    st.write(
                        f"Channel: {campaign.get('channel', 'N/A')}"
                    )

                    st.write(
                        f"Objective: {campaign.get('objective', 'N/A')}"
                    )

                    if not product_recommendations.empty:

                        segment = campaign.get("segment")

                        cluster_id = next(
                            (
                                key for key, value in segment_names.items()
                                if value == segment
                            ),
                            None,
                        )

                        if (
                            cluster_id is not None
                            and "Cluster" in product_recommendations.columns
                        ):

                            recommended = product_recommendations[
                                product_recommendations["Cluster"] == cluster_id
                            ]

                            if not recommended.empty:

                                product_row = recommended.iloc[0]

                                product_name = product_row.get(
                                    "Description",
                                    product_row.get("Product", "Not specified"),
                                )

                                st.markdown("**Recommended Product**")
                                st.write(product_name)

            st.divider()

            st.subheader("Media Generation Information")

            if (
                not media_results.empty
                and "campaign_id" in media_results.columns
            ):

                result = media_results[
                    media_results["campaign_id"].astype(str) == selected_id
                ]

                if not result.empty:

                    record = result.iloc[0]

                    for column in [
                        "generation_status",
                        "prompt",
                        "model",
                        "generated_at",
                    ]:

                        if column in record.index:

                            st.markdown(
                                f"**{column.replace('_', ' ').title()}**"
                            )

                            st.write(str(record[column]))

            st.info(
                "Images are AI-generated advertising concepts, "
                "not verified photographs of the original products."
            )


# =========================================================
# 11. COMMUNICATION CENTER
# =========================================================

elif selected_page == "Communication Center":

    section_header(
        "Communication Center",
        "Prepare personalized email and SMS campaign drafts.",
    )

    st.info(
        "This module uses synthetic contact information. "
        "No real messages are sent."
    )

    if not campaign_plans or not campaign_data:

        st.warning("Campaign plans or audience files are missing.")

    else:

        campaign_ids = [
            item.get("campaign_id")
            for item in campaign_plans
            if item.get("campaign_id")
        ]

        selected_id = st.selectbox(
            "Select Campaign",
            campaign_ids,
            key="communication_campaign_selector",
        )

        campaign = get_campaign(selected_id)
        audience = get_campaign_audience(selected_id)

        if audience.empty:

            st.warning("No audience data was found.")

        else:

            st.divider()

            st.subheader(campaign.get("title", selected_id))

            channel = st.selectbox(
                "Communication Channel",
                ["Email", "SMS"],
                key="communication_channel_selector",
            )

            st.metric(
                "Target Audience",
                f"{len(audience):,}"
            )

            st.divider()

            st.subheader("Message Editor")

            if channel == "Email":

                subject = st.text_input(
                    "Email Subject",
                    value=campaign.get("subject_line", ""),
                    key="communication_email_subject",
                )

                message_body = st.text_area(
                    "Email Message",
                    value=(
                        "Hello {customer_name},\n\n"
                        f"{campaign.get('body', '')}\n\n"
                        f"{campaign.get('call_to_action', '')}\n\n"
                        "Best regards,\nMarketing Team"
                    ),
                    height=220,
                    key="communication_email_body",
                )

            else:

                subject = ""

                default_sms = (
                    "Hello {customer_name}! "
                    "You're invited to enjoy exclusive early access "
                    "to our new arrivals. Discover your favorites "
                    "before everyone else. Shop Now!"
                )

                message_body = st.text_area(
                    "SMS Message",
                    value=default_sms,
                    height=140,
                    key="communication_sms_body",
                )

                st.caption(
                    f"Message length: {len(message_body)} characters."
                )

            st.divider()

            st.subheader("Message Preview")

            sample_customer = (
                audience.iloc[0]["CustomerID"]
                if "CustomerID" in audience.columns
                else "DEMO-001"
            )

            preview_body = (
                message_body
                .replace("{customer_name}", "Alex Morgan")
                .replace("{customer_id}", str(sample_customer))
            )

            with st.container(border=True):

                if channel == "Email":
                    st.markdown(f"**Subject:** {subject}")

                st.write(preview_body)

                st.caption("Example customer name is synthetic.")

            st.divider()

            if st.button(
                "Generate Personalized Messages",
                key="generate_communication_messages",
            ):

                messages = audience.copy()

                messages["Customer_Name"] = [
                    f"Customer {i + 1}"
                    for i in range(len(messages))
                ]

                messages["Synthetic_Email"] = [
                    f"customer{i + 1}@example.test"
                    for i in range(len(messages))
                ]

                messages["Synthetic_Phone"] = [
                    f"SIMULATED-PHONE-{i + 1:05d}"
                    for i in range(len(messages))
                ]

                messages["Campaign_ID"] = selected_id
                messages["Channel"] = channel
                messages["Subject"] = subject

                messages["Message"] = [
                    message_body
                    .replace("{customer_name}", str(name))
                    .replace("{customer_id}", str(customer_id))
                    for name, customer_id in zip(
                        messages["Customer_Name"],
                        messages["CustomerID"],
                    )
                ]

                messages["Contact"] = (
                    messages["Synthetic_Email"]
                    if channel == "Email"
                    else messages["Synthetic_Phone"]
                )

                messages["Status"] = "Draft - Not Sent"

                st.session_state["communication_output"] = messages
                st.session_state["communication_output_campaign"] = selected_id
                st.session_state["communication_output_channel"] = channel

            if "communication_output" in st.session_state:

                messages = st.session_state["communication_output"]

                same_campaign = (
                    st.session_state.get("communication_output_campaign")
                    == selected_id
                )

                same_channel = (
                    st.session_state.get("communication_output_channel")
                    == channel
                )

                if same_campaign and same_channel:

                    st.success(
                        f"{len(messages):,} personalized messages generated."
                    )

                    st.dataframe(
                        messages.head(20),
                        use_container_width=True,
                        hide_index=True,
                    )

                    st.download_button(
                        "Download Communication CSV",
                        data=messages.to_csv(index=False).encode("utf-8"),
                        file_name=f"{selected_id}_{channel.lower()}_messages.csv",
                        mime="text/csv",
                        key="download_communication_csv",
                    )

            st.caption(
                "All contact details are synthetic placeholders. "
                "This module prepares drafts only."
            )


# =========================================================
# 12. CAMPAIGN SIMULATION
# =========================================================

elif selected_page == "Campaign Simulation":

    section_header(
        "Campaign Simulation",
        "Estimate campaign reach, engagement, conversions and revenue.",
    )

    if simulation_results.empty:

        st.warning(
            "No simulation results found. Run campaign_simulation.py first."
        )

    else:

        results = simulation_results.copy()

        st.info(
            "All figures are simulated estimates, not actual campaign outcomes."
        )

        total_campaigns = len(results)
        total_targeted = results["Targeted_Customers"].sum()
        total_reached = results["Reached_Customers"].sum()
        total_conversions = results["Conversions"].sum()
        total_revenue = results["Estimated_Revenue"].sum()

        metric_row([
            ("Campaigns", f"{total_campaigns:,}"),
            ("Targeted Audience", f"{total_targeted:,}"),
            ("Reached Customers", f"{total_reached:,}"),
            ("Conversions", f"{total_conversions:,}"),
        ])

        st.write("")

        st.metric(
            "Total Estimated Revenue",
            f"${total_revenue:,.2f}"
        )

        st.divider()

        st.subheader("Campaign Reach")

        fig = px.bar(
            results,
            x="Campaign_ID",
            y="Reached_Customers",
            color="Campaign_ID",
            text_auto=True,
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Engagement Overview")

        engagement = results.melt(
            id_vars=["Campaign_ID"],
            value_vars=[
                "Open_Rate",
                "Click_Through_Rate",
                "Conversion_Rate",
            ],
            var_name="Metric",
            value_name="Rate",
        )

        fig = px.bar(
            engagement,
            x="Campaign_ID",
            y="Rate",
            color="Metric",
            barmode="group",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Estimated Revenue by Campaign")

        revenue_chart = results.sort_values(
            "Estimated_Revenue",
            ascending=False,
        )

        fig = px.bar(
            revenue_chart,
            x="Campaign_ID",
            y="Estimated_Revenue",
            color="Campaign_ID",
            text_auto=".2f",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Simulation Results")

        display_columns = [
            "Campaign_ID",
            "Campaign_Name",
            "Channel",
            "Targeted_Customers",
            "Reached_Customers",
            "Clicks",
            "Conversions",
            "Click_Through_Rate",
            "Conversion_Rate",
            "Estimated_Revenue",
        ]

        st.dataframe(
            results[display_columns],
            use_container_width=True,
            hide_index=True,
        )

        best_campaign = results.loc[
            results["Estimated_Revenue"].idxmax()
        ]

        st.divider()

        st.subheader("Top Performing Campaign")

        st.metric(
            "Highest Estimated Revenue",
            best_campaign["Campaign_Name"],
            f"${best_campaign['Estimated_Revenue']:,.2f}",
        )

        st.download_button(
            "Download Simulation Results",
            data=results.to_csv(index=False).encode("utf-8"),
            file_name="campaign_simulation_results.csv",
            mime="text/csv",
        )


# =========================================================
# 13. PERFORMANCE ANALYTICS
# =========================================================

elif selected_page == "Performance Analytics":

    section_header(
        "Performance Analytics",
        "Compare campaign performance and identify key opportunities.",
    )

    if simulation_results.empty:

        st.warning(
            "No simulation results available. Run the simulation first."
        )

    else:

        results = simulation_results.copy()

        st.info(
            "This dashboard analyzes simulated campaign data."
        )

        st.divider()

        st.subheader("Campaign Performance Ranking")

        ranking = results.sort_values(
            "Estimated_Revenue",
            ascending=False,
        ).reset_index(drop=True)

        ranking.insert(0, "Rank", ranking.index + 1)

        st.dataframe(
            ranking[
                [
                    "Rank",
                    "Campaign_Name",
                    "Targeted_Customers",
                    "Clicks",
                    "Conversions",
                    "Estimated_Revenue",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.divider()

        st.subheader("Conversion Analysis")

        fig = px.scatter(
            results,
            x="Click_Through_Rate",
            y="Conversion_Rate",
            size="Targeted_Customers",
            color="Campaign_Name",
            hover_name="Campaign_Name",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Revenue vs Conversions")

        fig = px.scatter(
            results,
            x="Conversions",
            y="Estimated_Revenue",
            size="Targeted_Customers",
            color="Campaign_Name",
            hover_name="Campaign_Name",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        best_conversion = results.loc[
            results["Conversions"].idxmax()
        ]

        best_ctr = results.loc[
            results["Click_Through_Rate"].idxmax()
        ]

        best_revenue = results.loc[
            results["Estimated_Revenue"].idxmax()
        ]

        st.subheader("Key Performance Insights")

        left, right = st.columns(2)

        with left:

            st.metric(
                "Highest Estimated Revenue",
                best_revenue["Campaign_Name"],
                f"${best_revenue['Estimated_Revenue']:,.2f}",
            )

            st.metric(
                "Most Simulated Conversions",
                best_conversion["Campaign_Name"],
                f"{int(best_conversion['Conversions'])} conversions",
            )

        with right:

            st.metric(
                "Highest Simulated CTR",
                best_ctr["Campaign_Name"],
                f"{best_ctr['Click_Through_Rate']:.2f}%",
            )

            st.metric(
                "Total Campaign Revenue Estimate",
                f"${results['Estimated_Revenue'].sum():,.2f}",
            )

        st.download_button(
            "Download Performance Ranking",
            data=ranking.to_csv(index=False).encode("utf-8"),
            file_name="campaign_performance_ranking.csv",
            mime="text/csv",
        )


# =========================================================
# 14. FOOTER
# =========================================================

st.markdown(
    """
    <div style="
        border-top:1px solid #243240;
        margin-top:45px;
        padding-top:18px;
        text-align:center;
        color:#64748B;
        font-size:12px;
    ">
        MarketMind AI | Intelligent Marketing Assistant
        <br>
        AI-powered customer intelligence and marketing analytics
    </div>
    """,
    unsafe_allow_html=True,
)
