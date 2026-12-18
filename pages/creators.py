
import streamlit as st
import pandas as pd
from utils.database import fetch_data, execute_query

st.set_page_config(
    page_title="Creator Management | CreatorPulse AI",
    page_icon="👥",
    layout="wide"
)

st.title("👥 Creator Management")
st.caption("Discover, manage and monitor influencer profiles.")

# LOAD CREATORS FROM MYSQL
def load_creators():
    rows = fetch_data("""
        SELECT
            creator_id,
            creator_name AS Name,
            platform AS Platform,
            niche AS Niche,
            followers AS Followers,
            engagement_rate AS Engagement,
            location AS Location,
            status AS Status
        FROM creators
        ORDER BY creator_id
    """)

    if rows is None:
        return []

    for row in rows:
        row["Followers"] = int(row["Followers"] or 0)
        row["Engagement"] = float(row["Engagement"] or 0)

    return rows

# LOAD DATABASE RECORDS
creators = load_creators()

# LOAD CREATORS FROM MYSQL
def load_creators():
    rows = fetch_data("""
        SELECT
            creator_id,
            creator_name AS Name,
            platform AS Platform,
            niche AS Niche,
            followers AS Followers,
            engagement_rate AS Engagement,
            location AS Location,
            status AS Status
        FROM creators
        ORDER BY creator_id
    """)

    if rows is None:
        return []

    for row in rows:
        row["Followers"] = int(row["Followers"] or 0)
        row["Engagement"] = float(row["Engagement"] or 0)

    return rows

# CREATOR KPI METRICS
total_creators = len(creators)

active_creators = sum(
    x["Status"] == "Active" for x in creators
)

total_followers = sum(
    x["Followers"] for x in creators
)

avg_engagement = (
    sum(x["Engagement"] for x in creators) / total_creators
    if total_creators else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Creators", total_creators)
c2.metric("Active Creators", active_creators)
c3.metric("Total Followers", f"{total_followers:,}")
c4.metric("Avg. Engagement", f"{avg_engagement:.2f}%")

st.divider()


# ADD NEW CREATOR
st.subheader("➕ Add New Creator")

with st.form("add_creator", clear_on_submit=True):
    name = st.text_input("Creator Name")

    col1, col2 = st.columns(2)

    with col1:
        platform = st.selectbox(
            "Platform", ["Instagram", "YouTube", "Both"]
        )

        niche = st.selectbox(
            "Content Niche",
            [
                "Lifestyle", "Fashion", "Technology",
                "Gaming", "Beauty", "Fitness",
                "Travel", "Education", "Finance", "Other"
            ]
        )

        location = st.text_input("Location")

    with col2:
        followers = st.number_input(
            "Followers", min_value=0, value=10000, step=1000
        )

        engagement = st.number_input(
            "Engagement Rate (%)",
            min_value=0.0,
            max_value=100.0,
            value=4.0,
            step=0.1
        )

        status = st.selectbox(
            "Creator Status", ["Active", "Inactive"]
        )

    submit = st.form_submit_button(
        "Add Creator", use_container_width=True
    )

    if submit:
        if not name.strip():
            st.error("Please enter creator name.")

        elif any(
            x["Name"].lower() == name.strip().lower()
            for x in creators
        ):
            st.error("Creator already exists.")

        else:
            success = execute_query("""
                INSERT INTO creators
                (creator_name, platform, niche, followers,
                 engagement_rate, location, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                name.strip(), platform, niche, followers,
                engagement, location.strip(), status
            ))

            if success:
                st.success("Creator added successfully!")
                st.rerun()

st.divider()


# CREATOR DIRECTORY
st.subheader("📋 Creator Directory")

col1, col2, col3 = st.columns(3)

with col1:
    search = st.text_input("Search Creator")

with col2:
    selected_platform = st.selectbox(
        "Filter Platform",
        ["All", "Instagram", "YouTube", "Both"]
    )

with col3:
    selected_status = st.selectbox(
        "Filter Status",
        ["All", "Active", "Inactive"]
    )

visible = creators.copy()

if search:
    visible = [
        x for x in visible
        if search.lower() in x["Name"].lower()
        or search.lower() in x["Niche"].lower()
    ]

if selected_platform != "All":
    visible = [
        x for x in visible
        if x["Platform"] == selected_platform
    ]

if selected_status != "All":
    visible = [
        x for x in visible
        if x["Status"] == selected_status
    ]

if visible:
    display_data = [
        {key: value for key, value in row.items()
         if key != "creator_id"}
        for row in visible
    ]

    st.dataframe(
        pd.DataFrame(display_data),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No matching creators found.")

st.divider()


# MANAGE CREATOR
st.subheader("⚙️ Manage Creator")

if creators:
    creator_options = {
        f'{x["Name"]} (ID: {x["creator_id"]})': x
        for x in creators
    }

    selected = st.selectbox(
        "Choose Creator",
        list(creator_options.keys())
    )

    record = creator_options[selected]
    creator_id = record["creator_id"]

    col1, col2 = st.columns(2)

    with col1:
        new_followers = st.number_input(
            "Update Followers",
            min_value=0,
            value=int(record["Followers"]),
            step=1000,
            key=f"followers_{creator_id}"
        )

    with col2:
        new_status = st.selectbox(
            "Update Status",
            ["Active", "Inactive"],
            index=["Active", "Inactive"].index(record["Status"]),
            key=f"status_{creator_id}"
        )

    if st.button("Save Creator Changes"):
        success = execute_query("""
            UPDATE creators
            SET followers = %s, status = %s
            WHERE creator_id = %s
        """, (new_followers, new_status, creator_id))

        if success:
            st.success("Creator profile updated!")
            st.rerun()

    if st.button("Delete Creator"):
        success = execute_query("""
            DELETE FROM creators
            WHERE creator_id = %s
        """, (creator_id,))

        if success:
            st.success("Creator deleted!")
            st.rerun()

else:
    st.info("No creators available. Add your first creator above.")
