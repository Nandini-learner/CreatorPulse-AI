
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="CreatorPulse AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# DESIGN

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #0B1020;
    color: #F8FAFC;
}

/* Remove white header */
[data-testid="stHeader"] {
    background: #0B1020;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #293653;
}

/* All text */
.stApp p,
.stApp label,
.stApp span,
.stApp h1,
.stApp h2,
.stApp h3 {
    color: #F8FAFC;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #CBD5E1;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: linear-gradient(
        135deg, #171F35, #202B45
    );
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #34415F;
}

/* KPI values */
[data-testid="stMetricValue"] {
    color: #FFFFFF;
    font-size: 28px;
    font-weight: 700;
}

/* Dropdown */
[data-baseweb="select"] > div {
    background: #171F35;
    border-color: #475569;
}

/* Buttons */
.stButton > button {
    background: #8B5CF6;
    color: white;
    border-radius: 10px;
    border: none;
}

/* Divider */
hr {
    border-color: #293653;
}

</style>
""", unsafe_allow_html=True)


# SAMPLE DATA

# SAMPLE CAMPAIGN DATA

data = pd.DataFrame({
    "Creator": [
        "Aarav", "Riya", "Neha", "Kabir", "Ananya",
        "Aarav", "Riya", "Neha", "Kabir", "Ananya"
    ],
    "Campaign": [
        "Fintech Launch", "Fintech Launch",
        "Summer Sale", "Summer Sale",
        "Brand Awareness", "Brand Awareness",
        "Fintech Launch", "Summer Sale",
        "Brand Awareness", "Fintech Launch"
    ],
    "Platform": [
        "Instagram", "YouTube", "Instagram", "YouTube",
        "Instagram", "YouTube", "YouTube", "Instagram",
        "Instagram", "YouTube"
    ],
    "Date": pd.to_datetime([
        "2026-12-01", "2026-12-03", "2026-12-05",
        "2026-12-07", "2026-12-09", "2026-12-10",
        "2026-12-12", "2026-12-13", "2026-12-14",
        "2026-12-15"
    ]),
    "Reach": [
        150000, 200000, 120000, 180000, 100000,
        170000, 190000, 140000, 110000, 160000
    ],
    "Clicks": [
        12000, 15000, 9000, 11000, 8000,
        13000, 14000, 10000, 7500, 12500
    ],
    "Conversions": [
        450, 600, 300, 400, 250,
        500, 550, 350, 280, 480
    ],
    "Spend": [
        50000, 70000, 35000, 45000, 30000,
        60000, 65000, 40000, 32000, 55000
    ],
    "Revenue": [
        320000, 450000, 210000, 290000, 180000,
        370000, 420000, 240000, 195000, 350000
    ]
})


# SIDEBAR

# SIDEBAR FILTERS

st.sidebar.title("🚀 CreatorPulse AI")
st.sidebar.caption("Creator Intelligence Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Campaigns", "Creators", "Analytics", "AI Insights"]
)

st.sidebar.divider()

st.sidebar.subheader("Campaign Filters")

platform = st.sidebar.selectbox(
    "Platform",
    ["All", "Instagram", "YouTube"]
)

campaign = st.sidebar.selectbox(
    "Campaign",
    ["All"] + sorted(data["Campaign"].unique().tolist())
)

date_range = st.sidebar.date_input(
    "Date Range",
    value=(data["Date"].min().date(),
           data["Date"].max().date())
)

# APPLY FILTERS

filtered = data.copy()

if platform != "All":
    filtered = filtered[filtered["Platform"] == platform]

if campaign != "All":
    filtered = filtered[filtered["Campaign"] == campaign]

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered = filtered[
        (filtered["Date"].dt.date >= start_date) &
        (filtered["Date"].dt.date <= end_date)
    ]


# HEADER
st.title("Creator Performance Overview")
st.caption("Understand your campaign performance at a glance.")


# BUSINESS KPI CALCULATIONS

total_reach = filtered["Reach"].sum()
total_clicks = filtered["Clicks"].sum()
total_conversions = filtered["Conversions"].sum()
total_revenue = filtered["Revenue"].sum()
total_spend = filtered["Spend"].sum()

conversion_rate = (
    total_conversions / total_clicks * 100
    if total_clicks > 0 else 0
)

roas = (
    total_revenue / total_spend
    if total_spend > 0 else 0
)

cpa = (
    total_spend / total_conversions
    if total_conversions > 0 else 0
)

# KPI CARDS

st.subheader("Campaign Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Reach", f"{total_reach:,}")
c2.metric("Total Clicks", f"{total_clicks:,}")
c3.metric("Conversions", f"{total_conversions:,}")
c4.metric("Revenue", f"₹{total_revenue:,.0f}")

c5, c6, c7 = st.columns(3)

c5.metric("Campaign Spend", f"₹{total_spend:,.0f}")
c6.metric("ROAS", f"{roas:.2f}x")
c7.metric("Cost Per Acquisition", f"₹{cpa:,.2f}")

st.caption(
    f"Conversion rate: {conversion_rate:.2f}%"
)


# CHARTS

# ==========================================
# CREATOR PERFORMANCE INTELLIGENCE
# ==========================================

st.divider()
st.header("📊 Performance Intelligence")

if filtered.empty:
    st.warning(
        "No campaign data found for these filters. "
        "Please select another date range or campaign."
    )

else:

    # AGGREGATE CREATOR DATA
    creator_summary = (
        filtered.groupby("Creator", as_index=False)
        .agg(
            Reach=("Reach", "sum"),
            Clicks=("Clicks", "sum"),
            Conversions=("Conversions", "sum"),
            Spend=("Spend", "sum"),
            Revenue=("Revenue", "sum")
        )
    )

    creator_summary["ROAS"] = (
        creator_summary["Revenue"] /
        creator_summary["Spend"].replace(0, float("nan"))
    )

    creator_summary["Conversion Rate"] = (
        creator_summary["Conversions"] /
        creator_summary["Clicks"].replace(0, float("nan")) * 100
    )

    # CHART 1: CREATOR REVENUE
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💰 Revenue by Creator")

        creator_chart = creator_summary.sort_values(
            "Revenue", ascending=False
        )

        fig = px.bar(
            creator_chart,
            x="Creator",
            y="Revenue",
            color="Creator",
            text_auto=",.0f",
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#0B1020",
            plot_bgcolor="#171F35",
            font_color="#F8FAFC",
            showlegend=False,
            margin=dict(t=30, b=20)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # CHART 2: CONVERSION DISTRIBUTION
    with col2:
        st.subheader("🎯 Creator Conversion Share")

        fig2 = px.pie(
            creator_summary,
            names="Creator",
            values="Conversions",
            hole=0.60,
            template="plotly_dark"
        )

        fig2.update_traces(
            textinfo="percent+label",
            hovertemplate=(
                "%{label}<br>"
                "Conversions: %{value:,}<br>"
                "Share: %{percent}<extra></extra>"
            )
        )

        fig2.update_layout(
            paper_bgcolor="#0B1020",
            font_color="#F8FAFC"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    st.divider()

    # CHART 3: CAMPAIGN PERFORMANCE
    st.subheader("📢 Campaign Revenue Comparison")

    campaign_summary = (
        filtered.groupby("Campaign", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Spend=("Spend", "sum"),
            Conversions=("Conversions", "sum")
        )
    )

    fig3 = px.bar(
        campaign_summary,
        x="Campaign",
        y=["Revenue", "Spend"],
        barmode="group",
        template="plotly_dark",
        title="Revenue vs Campaign Spend"
    )

    fig3.update_layout(
        paper_bgcolor="#0B1020",
        plot_bgcolor="#171F35",
        font_color="#F8FAFC"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    st.divider()

    # CHART 4: REVENUE TREND
    st.subheader("📈 Revenue Trend")

    daily_revenue = (
        filtered.groupby("Date", as_index=False)
        ["Revenue"].sum()
        .sort_values("Date")
    )

    fig4 = px.line(
        daily_revenue,
        x="Date",
        y="Revenue",
        markers=True,
        template="plotly_dark",
        title="Daily Campaign Revenue"
    )

    fig4.update_traces(
        line=dict(width=3),
        hovertemplate=(
            "Date: %{x|%d %b %Y}<br>"
            "Revenue: ₹%{y:,.0f}<extra></extra>"
        )
    )

    fig4.update_layout(
        paper_bgcolor="#0B1020",
        plot_bgcolor="#171F35",
        font_color="#F8FAFC"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    st.divider()

    # CREATOR LEADERBOARD
    st.subheader("🏆 Creator Leaderboard")

    creator_summary = creator_summary.sort_values(
        "Revenue", ascending=False
    ).reset_index(drop=True)

    creator_summary.index = creator_summary.index + 1

    st.dataframe(
        creator_summary,
        use_container_width=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(
                "Revenue", format="₹%d"
            ),
            "Spend": st.column_config.NumberColumn(
                "Spend", format="₹%d"
            ),
            "ROAS": st.column_config.NumberColumn(
                "ROAS", format="%.2fx"
            ),
            "Conversion Rate": st.column_config.NumberColumn(
                "Conversion Rate", format="%.2f%%"
            )
        }
    )

    # BUSINESS INSIGHTS
    st.subheader("✨ Business Insights")

    best_creator = creator_summary.iloc[0]

    best_campaign = campaign_summary.sort_values(
        "Revenue", ascending=False
    ).iloc[0]

    insight1, insight2 = st.columns(2)

    with insight1:
        st.info(
            f"🏆 {best_creator['Creator']} generated the "
            f"highest total revenue: "
            f"₹{best_creator['Revenue']:,.0f}."
        )

    with insight2:
        st.success(
            f"📢 {best_campaign['Campaign']} generated the "
            f"highest campaign revenue: "
            f"₹{best_campaign['Revenue']:,.0f}."
        )


