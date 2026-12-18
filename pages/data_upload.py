
import streamlit as st
import pandas as pd
from datetime import date
from utils.database import fetch_data, get_connection

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Data Upload | CreatorPulse AI",
    page_icon="📤",
    layout="wide"
)

# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #0B1020;
    color: #F8FAFC;
}

[data-testid="stHeader"] {
    background: #0B1020;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #293653;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #171F35, #202B45);
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #34415F;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

.stButton > button {
    background: #8B5CF6;
    color: white;
    border-radius: 10px;
    border: none;
}

[data-testid="stFileUploader"] {
    background: #171F35;
    border: 1px dashed #8B5CF6;
    border-radius: 14px;
    padding: 15px;
}

hr {
    border-color: #293653;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📤 Performance Data Upload")

st.caption(
    "Import creator and campaign performance data "
    "directly into your CreatorPulse AI database."
)

st.divider()


# --------------------------------------------------
# DOWNLOAD CSV TEMPLATE
# --------------------------------------------------

st.subheader("📄 Download Upload Template")

template = pd.DataFrame({
    "Creator": ["Riya", "Neha"],
    "Campaign": ["Fintech Launch", "Fintech Launch"],
    "Date": ["2026-12-18", "2026-12-18"],
    "Reach": [50000, 65000],
    "Clicks": [12000, 15000],
    "Conversions": [450, 600],
    "Spend": [25000, 35000],
    "Revenue": [160000, 225000]
})

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        "⬇️ Download CSV Template",
        data=template.to_csv(index=False).encode("utf-8"),
        file_name="CreatorPulse_Performance_Template.csv",
        mime="text/csv",
        use_container_width=True
    )

with col2:
    import io

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:
        template.to_excel(
            writer,
            index=False,
            sheet_name="Performance"
        )

    st.download_button(
        "⬇️ Download Excel Template",
        data=excel_buffer.getvalue(),
        file_name="CreatorPulse_Performance_Template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

st.caption(
    "Use this template to prepare your performance records. "
    "Creator and Campaign names must match existing database records."
)

st.divider()


# --------------------------------------------------
# DATABASE REFERENCE DATA
# --------------------------------------------------

creator_rows = fetch_data("""
    SELECT creator_id, creator_name
    FROM creators
""")

campaign_rows = fetch_data("""
    SELECT campaign_id, campaign_name
    FROM campaigns
""")

existing_rows = fetch_data("""
    SELECT creator_id, campaign_id, performance_date
    FROM performance
""")

if (
    creator_rows is None
    or campaign_rows is None
    or existing_rows is None
):
    st.error("Could not retrieve reference data from MySQL.")
    st.stop()

creator_lookup = {
    row["creator_name"].strip().casefold(): row["creator_id"]
    for row in creator_rows
}

campaign_lookup = {
    row["campaign_name"].strip().casefold(): row["campaign_id"]
    for row in campaign_rows
}

existing_keys = set()

for row in existing_rows:
    existing_date = pd.to_datetime(
        row["performance_date"]
    ).date()

    existing_keys.add((
        int(row["creator_id"]),
        int(row["campaign_id"]),
        existing_date
    ))


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

st.subheader("📁 Upload Performance File")

uploaded_file = st.file_uploader(
    "Choose your CSV or Excel file",
    type=["csv", "xlsx"],
    help="Upload a CSV or Excel file using the CreatorPulse template."
)

if uploaded_file is not None:

    try:
        if uploaded_file.name.lower().endswith(".csv"):
            uploaded_data = pd.read_csv(uploaded_file)
        else:
            uploaded_data = pd.read_excel(
                uploaded_file,
                engine="openpyxl"
            )

        st.success(
            f"File uploaded successfully: {uploaded_file.name}"
        )

    except Exception as error:
        st.error(f"Unable to read the uploaded file: {error}")
        st.stop()

    # --------------------------------------------------
    # NORMALIZE COLUMN NAMES
    # --------------------------------------------------

    uploaded_data.columns = [
        str(column).strip().casefold()
        for column in uploaded_data.columns
    ]

    required_columns = [
        "creator",
        "campaign",
        "date",
        "reach",
        "clicks",
        "conversions",
        "spend",
        "revenue"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in uploaded_data.columns
    ]

    if missing_columns:
        st.error(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )
        st.stop()

    uploaded_data = uploaded_data[required_columns].copy()

    uploaded_data.rename(
        columns={
            "creator": "Creator",
            "campaign": "Campaign",
            "date": "Date",
            "reach": "Reach",
            "clicks": "Clicks",
            "conversions": "Conversions",
            "spend": "Spend",
            "revenue": "Revenue"
        },
        inplace=True
    )

    # --------------------------------------------------
    # PREVIEW
    # --------------------------------------------------

    st.divider()
    st.subheader("👀 Uploaded Data Preview")

    st.dataframe(
        uploaded_data.head(100),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total rows in uploaded file: {len(uploaded_data)}"
    )

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    st.subheader("🔍 Data Validation")

    valid_records = []
    errors = []
    skipped_duplicates = 0
    file_keys = set()

    numeric_columns = [
        "Reach",
        "Clicks",
        "Conversions",
        "Spend",
        "Revenue"
    ]

    for index, row in uploaded_data.iterrows():

        excel_row = index + 2
        row_errors = []

        creator_name = (
            str(row["Creator"]).strip()
            if pd.notna(row["Creator"]) else ""
        )

        campaign_name = (
            str(row["Campaign"]).strip()
            if pd.notna(row["Campaign"]) else ""
        )

        creator_id = creator_lookup.get(
            creator_name.casefold()
        )

        campaign_id = campaign_lookup.get(
            campaign_name.casefold()
        )

        if not creator_name or creator_id is None:
            row_errors.append(
                f"Creator '{creator_name}' not found"
            )

        if not campaign_name or campaign_id is None:
            row_errors.append(
                f"Campaign '{campaign_name}' not found"
            )

        try:
            performance_date = pd.to_datetime(
                row["Date"],
                errors="raise"
            ).date()

        except Exception:
            performance_date = None
            row_errors.append("Invalid date")

        numeric_values = {}

        for column in numeric_columns:

            try:
                value = float(row[column])

                if pd.isna(value) or value < 0:
                    raise ValueError()

                if column in [
                    "Reach",
                    "Clicks",
                    "Conversions"
                ]:
                    if not value.is_integer():
                        raise ValueError()

                numeric_values[column] = value

            except Exception:
                row_errors.append(
                    f"Invalid {column} value"
                )

        if row_errors:
            errors.append({
                "Row": excel_row,
                "Errors": "; ".join(row_errors)
            })
            continue

        key = (
            int(creator_id),
            int(campaign_id),
            performance_date
        )

        if key in existing_keys or key in file_keys:
            skipped_duplicates += 1
            continue

        file_keys.add(key)

        valid_records.append((
            int(creator_id),
            int(campaign_id),
            performance_date,
            int(numeric_values["Reach"]),
            int(numeric_values["Clicks"]),
            int(numeric_values["Conversions"]),
            numeric_values["Spend"],
            numeric_values["Revenue"]
        ))

    # --------------------------------------------------
    # VALIDATION SUMMARY
    # --------------------------------------------------

    st.divider()

    valid_count = len(valid_records)
    error_count = len(errors)

    m1, m2, m3 = st.columns(3)

    m1.metric("Valid Records", valid_count)
    m2.metric("Invalid Records", error_count)
    m3.metric("Duplicates Skipped", skipped_duplicates)

    if errors:
        st.warning(
            "Some rows need correction before they can be imported."
        )

        st.dataframe(
            pd.DataFrame(errors),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("All uploaded records passed validation.")

    # --------------------------------------------------
    # IMPORT TO MYSQL
    # --------------------------------------------------

    st.divider()
    st.subheader("💾 Import Data into MySQL")

    st.caption(
        "Only valid, non-duplicate records will be imported. "
        "Invalid rows and duplicate records will be skipped."
    )

    if valid_records:

        if st.button(
            "🚀 Import Valid Records",
            use_container_width=True
        ):

            connection = get_connection()

            if connection is None:
                st.error("Unable to connect to MySQL.")

            else:
                cursor = None

                try:
                    cursor = connection.cursor()

                    cursor.executemany("""
                        INSERT INTO performance
                        (
                            creator_id,
                            campaign_id,
                            performance_date,
                            reach,
                            clicks,
                            conversions,
                            spend,
                            revenue
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, valid_records)

                    connection.commit()

                    st.success(
                        f"Successfully imported {len(valid_records)} records!"
                    )

                    st.balloons()

                    st.rerun()

                except Exception as error:
                    connection.rollback()

                    st.error(
                        f"Import failed. No records were saved: {error}"
                    )

                finally:
                    if cursor is not None:
                        cursor.close()

                    connection.close()

    else:
        st.info(
            "There are no new valid records available to import."
        )

else:
    st.info(
        "Upload a CSV or Excel file to begin importing performance data."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CreatorPulse AI | Performance Data Management"
)
