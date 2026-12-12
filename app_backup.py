import io
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="MR Intelligence | Data Ingestion",
    page_icon="📊",
    layout="wide"
)

st.title("MR Intelligence")
st.subheader("Phase 2 — Data Ingestion")
st.write(
    "Upload a processed market research Excel or CSV file, inspect its contents, "
    "and review basic data-quality checks."
)


def load_csv(file_bytes: bytes) -> pd.DataFrame:
    """Load CSV using common encodings."""
    try:
        return pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(io.BytesIO(file_bytes), encoding="latin1")


def get_excel_sheet_names(file_bytes: bytes) -> list[str]:
    """Return worksheet names from an Excel workbook."""
    excel_file = pd.ExcelFile(io.BytesIO(file_bytes))
    return excel_file.sheet_names


def load_excel_sheet(file_bytes: bytes, sheet_name: str) -> pd.DataFrame:
    """Load one worksheet from an Excel workbook."""
    return pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet_name)


def basic_data_quality_checks(df: pd.DataFrame) -> dict:
    """Calculate basic structural and missing-value checks."""
    blank_rows = int(df.isna().all(axis=1).sum())
    blank_columns = int(df.isna().all(axis=0).sum())
    missing_cells = int(df.isna().sum().sum())

    # These are exact duplicate records across all columns.
    duplicate_rows = int(df.duplicated().sum())

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_cells": missing_cells,
        "blank_rows": blank_rows,
        "blank_columns": blank_columns,
        "duplicate_rows": duplicate_rows,
    }


def classify_columns(df: pd.DataFrame) -> dict:
    """Provide a first-pass classification; this is not final MR question detection."""
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    categorical_columns = [
        col for col in df.columns
        if col not in numeric_columns
    ]

    possible_id_columns = [
        col for col in df.columns
        if any(term in str(col).lower() for term in ["id", "respondent", "record"])
    ]

    return {
        "numeric": numeric_columns,
        "categorical": categorical_columns,
        "possible_ids": possible_id_columns,
    }


uploaded_file = st.file_uploader(
    "Upload a processed MR file",
    type=["xlsx", "xls", "csv"],
    help="Supported formats: Excel (.xlsx/.xls) and CSV (.csv)."
)

if uploaded_file is None:
    st.info("Upload an Excel or CSV file to begin.")
    st.markdown(
        """
        **For your first test:** use `MR_Smartphone_Research_Demo.xlsx` and select
        the `Tabulations` worksheet. You can also test `Cross_Tabs` and
        `Respondent_Data`.
        """
    )
    st.stop()

file_bytes = uploaded_file.getvalue()
file_name = uploaded_file.name
file_extension = Path(file_name).suffix.lower()

try:
    if file_extension in [".xlsx", ".xls"]:
        sheet_names = get_excel_sheet_names(file_bytes)
        selected_sheet = st.selectbox("Select worksheet", sheet_names)
        df = load_excel_sheet(file_bytes, selected_sheet)
        source_description = f"Excel worksheet: {selected_sheet}"
    elif file_extension == ".csv":
        df = load_csv(file_bytes)
        source_description = "CSV file"
    else:
        st.error("Unsupported file format.")
        st.stop()

    # Standardize column labels for easier downstream processing.
    df.columns = [str(col).strip() for col in df.columns]

    st.success(f"Successfully loaded: {file_name}")
    st.caption(source_description)

    if df.empty:
        st.warning("The selected file or worksheet contains no data.")
        st.stop()

    st.markdown("### Data overview")
    quality = basic_data_quality_checks(df)
    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Rows", f"{quality['rows']:,}")
    metric2.metric("Columns", f"{quality['columns']:,}")
    metric3.metric("Missing cells", f"{quality['missing_cells']:,}")
    metric4.metric("Duplicate rows", f"{quality['duplicate_rows']:,}")

    st.markdown("### Data preview")
    preview_rows = st.slider(
        "Number of rows to preview",
        min_value=5,
        max_value=min(50, max(5, len(df))),
        value=min(10, max(5, len(df)))
    )
    st.dataframe(df.head(preview_rows), use_container_width=True)

    st.markdown("### Column profile")
    profile = pd.DataFrame({
        "Column": df.columns,
        "Data type": [str(dtype) for dtype in df.dtypes],
        "Non-empty values": [int(df[col].notna().sum()) for col in df.columns],
        "Missing values": [int(df[col].isna().sum()) for col in df.columns],
        "Unique values": [int(df[col].nunique(dropna=True)) for col in df.columns],
    })
    st.dataframe(profile, use_container_width=True)

    column_types = classify_columns(df)
    left, right = st.columns(2)
    with left:
        st.markdown("**Numeric columns**")
        st.write(column_types["numeric"] or "None detected")
    with right:
        st.markdown("**Categorical/text columns**")
        st.write(column_types["categorical"] or "None detected")

    if column_types["possible_ids"]:
        st.markdown("**Possible identifier columns**")
        st.write(column_types["possible_ids"])

    st.markdown("### Data-quality checks")
    checks = [
        ("Entirely blank rows", quality["blank_rows"]),
        ("Entirely blank columns", quality["blank_columns"]),
        ("Duplicate records", quality["duplicate_rows"]),
        ("Missing cells", quality["missing_cells"]),
    ]
    for label, value in checks:
        if value == 0:
            st.write(f"✅ {label}: {value}")
        else:
            st.warning(f"{label}: {value} — review before analysis.")

    st.markdown("### Download loaded data")
    csv_output = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download selected data as CSV",
        data=csv_output,
        file_name=f"{Path(file_name).stem}_loaded.csv",
        mime="text/csv"
    )

    st.caption(
        "Note: This is the Phase 2 ingestion module. It performs structural checks "
        "only; it does not yet validate MR bases, percentages, question logic, "
        "or statistical significance."
    )

except Exception as exc:
    st.error("The file could not be read. Check that it is a valid Excel or CSV file.")
    st.exception(exc)
