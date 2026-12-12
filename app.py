
import io
from pathlib import Path

import pandas as pd
import streamlit as st

from mr_charting import generate_question_chart


from mr_engine import (
    identify_tabulations,
    identify_crosstabs,
    identify_respondent_data
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="MR Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("MR Intelligence")
st.subheader("Phase 3 — Intelligent MR Data Identification")

st.write(
    "Upload a processed market research Excel or CSV file. "
    "The application will inspect the data, identify its structure "
    "and perform relevant validation checks."
)


# --------------------------------------------------
# FILE LOADING FUNCTIONS
# --------------------------------------------------

def load_csv(file_bytes):
    try:
        return pd.read_csv(
            io.BytesIO(file_bytes),
            encoding="utf-8-sig"
        )
    except UnicodeDecodeError:
        return pd.read_csv(
            io.BytesIO(file_bytes),
            encoding="latin1"
        )


def get_excel_sheet_names(file_bytes):
    excel_file = pd.ExcelFile(io.BytesIO(file_bytes))
    return excel_file.sheet_names


def load_excel_sheet(file_bytes, sheet_name):
    return pd.read_excel(
        io.BytesIO(file_bytes),
        sheet_name=sheet_name
    )


def load_optional_sheet(file_bytes, sheet_names, target):
    if target in sheet_names:
        return load_excel_sheet(file_bytes, target)
    return None


# --------------------------------------------------
# BASIC DATA QUALITY
# --------------------------------------------------

def basic_data_quality_checks(df):

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_cells": int(df.isna().sum().sum()),
        "blank_rows": int(df.isna().all(axis=1).sum()),
        "blank_columns": int(df.isna().all(axis=0).sum()),
        "duplicate_rows": int(df.duplicated().sum())
    }


def create_column_profile(df):

    return pd.DataFrame({
        "Column": df.columns,
        "Data Type": [str(dtype) for dtype in df.dtypes],
        "Non-empty Values": [
            int(df[col].notna().sum()) for col in df.columns
        ],
        "Missing Values": [
            int(df[col].isna().sum()) for col in df.columns
        ],
        "Unique Values": [
            int(df[col].nunique(dropna=True)) for col in df.columns
        ]
    })


# --------------------------------------------------
# MR DATASET TYPE DETECTION
# --------------------------------------------------

def detect_mr_dataset(df):

    columns = set(df.columns)

    tabulation_columns = {
        "Question_No",
        "Response",
        "Count",
        "Base_N",
        "Percentage"
    }

    crosstab_columns = {
        "Question_No",
        "Segment_Variable",
        "Segment",
        "Response",
        "Count",
        "Segment_Base_N",
        "Row_Percentage"
    }

    if crosstab_columns.issubset(columns):
        return "Cross-tabulation"

    if tabulation_columns.issubset(columns):
        return "Tabulations"

    if (
        "Respondent_ID" in columns
        and "Age_Group" in columns
        and any(col.startswith("Feature_") for col in columns)
    ):
        return "Respondent-level data"

    if {"Question_No", "Question_Text", "Question_Type"}.issubset(columns):
        return "Questionnaire"

    if {"Variable", "Label", "Data_Type"}.issubset(columns):
        return "Codebook"

    return "Unclassified dataset"


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload a processed MR Excel or CSV file",
    type=["xlsx", "xls", "csv"]
)

if uploaded_file is None:

    st.info("Upload a file to begin.")

    st.markdown(
        """
        **Suggested first test:** Upload
        `MR_Smartphone_Research_Demo.xlsx`.

        Try these worksheets:
        - Tabulations
        - Cross_Tabs
        - Respondent_Data
        - Questionnaire
        - Codebook
        """
    )

    st.stop()


file_bytes = uploaded_file.getvalue()
file_name = uploaded_file.name
file_extension = Path(file_name).suffix.lower()

questionnaire = None
codebook = None
sheet_names = []

try:

    if file_extension in [".xlsx", ".xls"]:

        sheet_names = get_excel_sheet_names(file_bytes)

        selected_sheet = st.selectbox(
            "Select worksheet",
            sheet_names
        )

        df = load_excel_sheet(
            file_bytes,
            selected_sheet
        )

        questionnaire = load_optional_sheet(
            file_bytes,
            sheet_names,
            "Questionnaire"
        )

        codebook = load_optional_sheet(
            file_bytes,
            sheet_names,
            "Codebook"
        )

        source_description = f"Excel worksheet: {selected_sheet}"

    elif file_extension == ".csv":

        df = load_csv(file_bytes)
        source_description = "CSV file"

    else:

        st.error("Unsupported file format.")
        st.stop()


    # Standardize column names
    df.columns = [
        str(col).strip() for col in df.columns
    ]

    st.success(f"Successfully loaded: {file_name}")
    st.caption(source_description)

    if df.empty:
        st.warning("The selected file contains no data.")
        st.stop()


    # --------------------------------------------------
    # DATA OVERVIEW
    # --------------------------------------------------

    st.markdown("---")
    st.header("1. Data Overview")

    quality = basic_data_quality_checks(df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Rows", f"{quality['rows']:,}")
    col2.metric("Columns", f"{quality['columns']:,}")
    col3.metric("Missing Cells", f"{quality['missing_cells']:,}")
    col4.metric("Duplicate Rows", f"{quality['duplicate_rows']:,}")

    st.markdown("### Data Preview")

    preview_rows = st.slider(
        "Number of rows to preview",
        min_value=1,
        max_value=min(50, len(df)),
        value=min(10, len(df))
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True
    )


    # --------------------------------------------------
    # COLUMN PROFILE
    # --------------------------------------------------

    st.markdown("---")
    st.header("2. Column Profile")

    profile = create_column_profile(df)

    st.dataframe(
        profile,
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------
    # AUTOMATIC MR STRUCTURE IDENTIFICATION
    # --------------------------------------------------

    st.markdown("---")
    st.header("3. MR Data Structure Identification")

    dataset_type = detect_mr_dataset(df)

    st.info(f"Identified dataset type: **{dataset_type}**")


    # --------------------------------------------------
    # TABULATION IDENTIFICATION
    # --------------------------------------------------

    if dataset_type == "Tabulations":

        st.subheader("Tabulation Analysis")

        results, warnings = identify_tabulations(
            df,
            questionnaire
        )

        if results is None:

            st.error("Tabulation identification failed.")

        else:

            st.success("Tabulation structure identified.")

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Questions Identified",
                len(results)
            )

            if warnings:
                st.warning("Validation warnings")

                for warning in warnings:
                    st.write(f"- {warning}")

            else:
                st.success("No validation warnings detected.")


    # --------------------------------------------------
    # CROSS-TABULATION IDENTIFICATION
    # --------------------------------------------------

    elif dataset_type == "Cross-tabulation":

        st.subheader("Cross-Tabulation Analysis")

        summary, details, warnings = identify_crosstabs(df)

        if summary is None:

            st.error("Cross-tabulation identification failed.")

        else:

            st.success("Cross-tabulation structure identified.")

            st.markdown("**Question and Segment Summary**")

            st.dataframe(
                summary,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("**Individual Demographic Segments**")

            st.dataframe(
                details,
                use_container_width=True,
                hide_index=True
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Question-Segment Combinations",
                len(summary)
            )

            col2.metric(
                "Individual Segments",
                len(details)
            )

            if warnings:

                st.warning("Validation warnings")

                for warning in warnings:
                    st.write(f"- {warning}")

            else:

                st.success("No validation warnings detected.")


    # --------------------------------------------------
    # RESPONDENT-LEVEL IDENTIFICATION
    # --------------------------------------------------

    elif dataset_type == "Respondent-level data":

        st.subheader("Respondent-Level Data Analysis")

        summary, variable_profile, warnings = (
            identify_respondent_data(
                df,
                questionnaire,
                codebook
            )
        )

        st.success("Respondent-level structure identified.")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Respondents",
            summary["Total Respondents"]
        )

        col2.metric(
            "Demographic Variables",
            summary["Demographic Variables"]
        )

        col3.metric(
            "Question Variables",
            summary["Question Response Variables"]
        )

        col4.metric(
            "Multiple Response Fields",
            summary["Multiple Response Variables"]
        )

        st.markdown("**Variable Identification Profile**")

        st.dataframe(
            variable_profile,
            use_container_width=True,
            hide_index=True
        )

        if warnings:

            st.warning("Validation warnings")

            for warning in warnings:
                st.write(f"- {warning}")

        else:

            st.success("No validation warnings detected.")


    # --------------------------------------------------
    # QUESTIONNAIRE AND CODEBOOK
    # --------------------------------------------------

    elif dataset_type == "Questionnaire":

        st.subheader("Questionnaire Structure")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.metric("Questions", len(df))


    elif dataset_type == "Codebook":

        st.subheader("Codebook Structure")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.metric("Variables Documented", len(df))


    else:

        st.warning(
            "The application could not identify a recognised "
            "market research dataset structure. "
            "The file is still available for general inspection."
        )


    # --------------------------------------------------
    # GENERAL DATA QUALITY CHECKS
    # --------------------------------------------------

    st.markdown("---")
    st.header("4. General Data Quality Checks")

    checks = [
        ("Entirely blank rows", quality["blank_rows"]),
        ("Entirely blank columns", quality["blank_columns"]),
        ("Duplicate records", quality["duplicate_rows"]),
        ("Missing cells", quality["missing_cells"])
    ]

    for label, value in checks:

        if value == 0:
            st.write(f"✅ {label}: {value}")

        else:
            st.warning(
                f"{label}: {value} — review before analysis."
            )


    # --------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------

    st.markdown("---")
    st.header("5. Download")

    csv_output = df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "Download loaded data as CSV",
        data=csv_output,
        file_name=f"{Path(file_name).stem}_loaded.csv",
        mime="text/csv"
    )


    # --------------------------------------------------
    # PHASE 4: AUTOMATED MR CHART GENERATION
    # --------------------------------------------------

    st.markdown("---")
    st.header("6. Automated MR Chart Generation")

    if dataset_type == "Tabulations":

        st.write(
            "Generate interactive charts automatically "
            "for each market research question."
        )

        available_questions = sorted(
            df["Question_No"].dropna().astype(str).unique()
        )

        selected_question = st.selectbox(
            "Select a research question",
            available_questions,
            key="chart_question_selector"
        )

        try:

            chart_result = generate_question_chart(
                df,
                selected_question,
                questionnaire
            )

            st.subheader(chart_result["question_text"])

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Question Type",
                chart_result["question_type"]
            )

            col2.metric(
                "Respondent Base",
                chart_result["base_n"]
                if chart_result["base_n"] is not None
                else "Not available"
            )

            col3.metric(
                "Response Categories",
                chart_result["response_count"]
            )

            st.caption(
                f"Chart Type: {chart_result['chart_type']}"
            )

            st.plotly_chart(
                chart_result["figure"],
                use_container_width=True
            )

            chart_html = chart_result["figure"].to_html(
                full_html=True,
                include_plotlyjs="cdn"
            )

            st.download_button(
                "Download Chart as HTML",
                data=chart_html,
                file_name=f"{selected_question}_chart.html",
                mime="text/html"
            )

        except Exception as chart_error:

            st.error(
                f"Chart generation failed: {chart_error}"
            )

    else:

        st.info(
            "Select the Tabulations worksheet to "
            "generate market research charts."
        )


except Exception as exc:

    st.error(
        "The file could not be processed. "
        "Check the file structure and try again."
    )

    st.exception(exc)
