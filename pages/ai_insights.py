
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.database import fetch_data

st.set_page_config(
    page_title="AI Insights | CreatorPulse AI",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 AI-Powered Business Insights")
st.caption(
    "Turn creator and campaign performance data into actionable decisions."
)

# DEMO DATA

# LOAD PERFORMANCE DATA FROM MYSQL

rows = fetch_data("""
    SELECT
        cr.creator_name AS Creator,
        c.campaign_name AS Campaign,
        c.platform AS Platform,
        p.performance_date AS Date,
        p.reach AS Reach,
        p.clicks AS Clicks,
        p.conversions AS Conversions,
        p.spend AS Spend,
        p.revenue AS Revenue
    FROM performance p
    JOIN creators cr
        ON p.creator_id = cr.creator_id
    JOIN campaigns c
        ON p.campaign_id = c.campaign_id
    ORDER BY p.performance_date
""")

if rows is None:
    st.error("Unable to load performance data from MySQL.")
    st.stop()

data = pd.DataFrame(rows)

if data.empty:
    st.warning("No performance records available.")
    st.stop()

# CONVERT DATABASE VALUES
numeric_columns = [
    "Reach", "Clicks", "Conversions", "Spend", "Revenue"
]

for column in numeric_columns:
    data[column] = pd.to_numeric(data[column], errors="coerce").fillna(0)

# FILTERS
st.subheader("🔎 Analyse Performance")

f1, f2 = st.columns(2)

with f1:
    selected_campaign = st.selectbox(
        "Select Campaign",
        ["All"] + sorted(data["Campaign"].unique().tolist())
    )

with f2:
    selected_platform = st.selectbox(
        "Select Platform",
        ["All"] + sorted(data["Platform"].dropna().unique().tolist())
    )

filtered = data.copy()

if selected_campaign != "All":
    filtered = filtered[
        filtered["Campaign"] == selected_campaign
    ]

if selected_platform != "All":
    filtered = filtered[
        filtered["Platform"] == selected_platform
    ]

st.divider()

if filtered.empty:
    st.warning("No data found for the selected filters.")

else:
    # PERFORMANCE CALCULATIONS
    total_revenue = filtered["Revenue"].sum()
    total_spend = filtered["Spend"].sum()
    total_conversions = filtered["Conversions"].sum()

    roas = (
        total_revenue / total_spend
        if total_spend > 0 else 0
    )

    conversion_rate = (
        total_conversions / filtered["Clicks"].sum() * 100
        if filtered["Clicks"].sum() > 0 else 0
    )

    # KPI CARDS
    st.subheader("📌 Performance Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Revenue", f"₹{total_revenue:,.0f}")
    c2.metric("Spend", f"₹{total_spend:,.0f}")
    c3.metric("ROAS", f"{roas:.2f}x")
    c4.metric("Conversions", f"{total_conversions:,}")

    st.divider()

    # CREATOR ANALYSIS
    creator_summary = (
        filtered.groupby("Creator", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Spend=("Spend", "sum"),
            Conversions=("Conversions", "sum")
        )
    )

    creator_summary["ROAS"] = (
        creator_summary["Revenue"] /
        creator_summary["Spend"].replace(0, float("nan"))
    )

    best_creator = creator_summary.sort_values(
        "Revenue", ascending=False
    ).iloc[0]

    best_roas_creator = creator_summary.sort_values(
        "ROAS", ascending=False
    ).iloc[0]

    # CAMPAIGN ANALYSIS
    campaign_summary = (
        filtered.groupby("Campaign", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Spend=("Spend", "sum"),
            Conversions=("Conversions", "sum")
        )
    )

    campaign_summary["ROAS"] = (
        campaign_summary["Revenue"] /
        campaign_summary["Spend"].replace(0, float("nan"))
    )

    best_campaign = campaign_summary.sort_values(
        "Revenue", ascending=False
    ).iloc[0]

    # AI INSIGHT CARDS
    st.header("✨ AI-Generated Insights")

    st.info(
        f"🏆 **Top Revenue Creator:** {best_creator['Creator']} "
        f"generated ₹{best_creator['Revenue']:,.0f} in revenue."
    )

    st.success(
        f"📈 **Best ROAS Creator:** {best_roas_creator['Creator']} "
        f"achieved {best_roas_creator['ROAS']:.2f}x ROAS."
    )

    st.info(
        f"📢 **Top Campaign:** {best_campaign['Campaign']} "
        f"generated ₹{best_campaign['Revenue']:,.0f} in revenue."
    )

    st.divider()

    # BUSINESS RECOMMENDATIONS
    st.header("💡 Smart Business Recommendations")

    recommendations = []

    if best_creator["Revenue"] > 0:
        recommendations.append(
            f"Consider testing a larger campaign allocation "
            f"for {best_creator['Creator']}, who generated the "
            f"highest revenue in this filtered dataset."
        )

    if best_roas_creator["ROAS"] > roas:
        recommendations.append(
            f"Review {best_roas_creator['Creator']}'s campaign "
            f"approach as a possible efficiency benchmark."
        )

    if conversion_rate < 3:
        recommendations.append(
            "Conversion rate is below 3%. Review landing pages, "
            "audience targeting and calls to action."
        )
    else:
        recommendations.append(
            "Conversion rate is at least 3%. Continue monitoring "
            "conversion quality and campaign costs."
        )

    if roas < 2:
        recommendations.append(
            "ROAS is below 2x. Review campaign spending and "
            "conversion performance before increasing budgets."
        )
    else:
        recommendations.append(
            "ROAS is above 2x. Compare campaign-level efficiency "
            "before reallocating budget."
        )

    for i, recommendation in enumerate(recommendations, 1):
        st.markdown(f"**{i}.** {recommendation}")

    st.caption(
    "Insights are generated using predefined business rules "
    "and live database records. This is not yet a live AI model."
)

    st.divider()

    # CREATOR COMPARISON
    st.header("📊 Creator Performance Comparison")

    fig = px.bar(
        creator_summary.sort_values(
            "Revenue", ascending=False
        ),
        x="Creator",
        y="Revenue",
        color="Creator",
        text_auto=",.0f",
        template="plotly_dark",
        title="Revenue by Creator"
    )

    fig.update_layout(
        paper_bgcolor="#0B1020",
        plot_bgcolor="#171F35",
        font_color="#F8FAFC",
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # CAMPAIGN COMPARISON
    st.header("📢 Campaign Efficiency")

    st.dataframe(
        campaign_summary,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(
                "Revenue", format="₹%d"
            ),
            "Spend": st.column_config.NumberColumn(
                "Spend", format="₹%d"
            ),
            "ROAS": st.column_config.NumberColumn(
                "ROAS", format="%.2fx"
            )
        }
    )

    # DOWNLOAD INSIGHTS
    report = pd.DataFrame({
        "Recommendation": recommendations
    })

    st.download_button(
        "📥 Download AI Insights Report",
        data=report.to_csv(index=False).encode("utf-8"),
        file_name="CreatorPulse_AI_Insights.csv",
        mime="text/csv",
        use_container_width=True
    )
