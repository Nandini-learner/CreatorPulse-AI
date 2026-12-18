
import streamlit as st
import pandas as pd
from utils.database import get_connection, fetch_data, execute_query

st.set_page_config(
    page_title="Campaign Management | CreatorPulse AI",
    page_icon="📢",
    layout="wide"
)

st.title("📢 Campaign Management")
st.caption("Create, monitor and manage influencer campaigns.")


# LOAD CAMPAIGNS FROM MYSQL
def load_campaigns():
    rows = fetch_data("""
        SELECT
            c.campaign_id,
            c.campaign_name AS Campaign,
            c.platform AS Platform,
            c.budget AS Budget,
            c.status AS Status,
            GROUP_CONCAT(cr.creator_name SEPARATOR ', ') AS Creators
        FROM campaigns c
        LEFT JOIN campaign_creators cc
            ON c.campaign_id = cc.campaign_id
        LEFT JOIN creators cr
            ON cc.creator_id = cr.creator_id
        GROUP BY
            c.campaign_id, c.campaign_name,
            c.platform, c.budget, c.status
        ORDER BY c.campaign_id
    """)

    return rows if rows is not None else []


campaigns = load_campaigns()

# AVAILABLE CREATORS
creator_rows = fetch_data("""
    SELECT creator_id, creator_name
    FROM creators
    WHERE status = 'Active'
    ORDER BY creator_name
""")

creator_rows = creator_rows or []

creator_options = {
    row["creator_name"]: row["creator_id"]
    for row in creator_rows
}


# METRICS
total_campaigns = len(campaigns)

active_campaigns = sum(
    x["Status"] == "Active" for x in campaigns
)

total_budget = sum(
    float(x["Budget"] or 0) for x in campaigns
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Campaigns", total_campaigns)
c2.metric("Active Campaigns", active_campaigns)
c3.metric("Total Budget", f"₹{total_budget:,.0f}")

st.divider()


# CREATE CAMPAIGN
st.subheader("➕ Create New Campaign")

with st.form("create_campaign", clear_on_submit=True):

    name = st.text_input("Campaign Name")

    platform = st.selectbox(
        "Platform",
        ["Instagram", "YouTube", "Both"]
    )

    selected_creators = st.multiselect(
        "Select Creators",
        list(creator_options.keys())
    )

    budget = st.number_input(
        "Campaign Budget (₹)",
        min_value=1000,
        value=50000,
        step=5000
    )

    status = st.selectbox(
        "Campaign Status",
        ["Planned", "Active", "Completed", "Paused"]
    )

    submit = st.form_submit_button(
        "Create Campaign",
        use_container_width=True
    )

    if submit:

        if not name.strip():
            st.error("Enter a campaign name.")

        elif any(
            x["Campaign"].lower() == name.strip().lower()
            for x in campaigns
        ):
            st.error("Campaign already exists.")

        elif not selected_creators:
            st.error("Select at least one creator.")

        else:
            connection = get_connection()

            if connection:
                try:
                    cursor = connection.cursor()

                    cursor.execute("""
                        INSERT INTO campaigns
                        (campaign_name, platform, budget, status)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        name.strip(),
                        platform,
                        budget,
                        status
                    ))

                    campaign_id = cursor.lastrowid

                    for creator_name in selected_creators:
                        creator_id = creator_options[creator_name]

                        cursor.execute("""
                            INSERT INTO campaign_creators
                            (campaign_id, creator_id)
                            VALUES (%s, %s)
                        """, (campaign_id, creator_id))

                    connection.commit()
                    st.success("Campaign created successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Could not create campaign: {error}")

                finally:
                    cursor.close()
                    connection.close()


st.divider()


# SEARCH AND FILTER
st.subheader("📋 All Campaigns")

col1, col2 = st.columns(2)

with col1:
    search = st.text_input("Search Campaign")

with col2:
    selected_status = st.selectbox(
        "Filter Status",
        ["All", "Planned", "Active", "Completed", "Paused"]
    )

visible = campaigns.copy()

if search:
    visible = [
        x for x in visible
        if search.lower() in x["Campaign"].lower()
    ]

if selected_status != "All":
    visible = [
        x for x in visible
        if x["Status"] == selected_status
    ]

if visible:
    display_data = [
        {key: value for key, value in row.items()
         if key != "campaign_id"}
        for row in visible
    ]

    st.dataframe(
        pd.DataFrame(display_data),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Budget": st.column_config.NumberColumn(
                "Budget", format="₹%d"
            )
        }
    )
else:
    st.info("No matching campaigns found.")

st.divider()


# MANAGE CAMPAIGN
st.subheader("⚙️ Manage Campaign")

if campaigns:

    campaign_options = {
        f'{x["Campaign"]} (ID: {x["campaign_id"]})': x
        for x in campaigns
    }

    selected = st.selectbox(
        "Choose Campaign",
        list(campaign_options.keys())
    )

    record = campaign_options[selected]
    campaign_id = record["campaign_id"]

    new_budget = st.number_input(
        "Update Budget",
        min_value=1000,
        value=int(record["Budget"]),
        step=5000,
        key=f"budget_{campaign_id}"
    )

    statuses = ["Planned", "Active", "Completed", "Paused"]

    new_status = st.selectbox(
        "Update Status",
        statuses,
        index=statuses.index(record["Status"]),
        key=f"campaign_status_{campaign_id}"
    )

    if st.button("Save Changes"):
        success = execute_query("""
            UPDATE campaigns
            SET budget = %s, status = %s
            WHERE campaign_id = %s
        """, (new_budget, new_status, campaign_id))

        if success:
            st.success("Campaign updated successfully!")
            st.rerun()

    if st.button("Delete Campaign"):
        success = execute_query("""
            DELETE FROM campaigns
            WHERE campaign_id = %s
        """, (campaign_id,))

        if success:
            st.success("Campaign deleted successfully!")
            st.rerun()

else:
    st.info("No campaigns available. Create your first campaign above.")
