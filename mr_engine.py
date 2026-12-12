
import pandas as pd


def identify_tabulations(tabulations, questionnaire=None):
    """
    Identify question structures in a market research
    tabulation dataset.
    """

    df = tabulations.copy()

    # Clean column names
    df.columns = df.columns.astype(str).str.strip()

    # Required columns
    required_columns = [
        "Question_No",
        "Response",
        "Count",
        "Base_N",
        "Percentage"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        return None, [
            f"Missing required columns: {missing_columns}"
        ]

    # Convert numerical fields
    for col in ["Count", "Base_N", "Percentage"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    results = []
    warnings = []

    # Read questionnaire metadata if available
    question_lookup = {}

    if questionnaire is not None:
        qdf = questionnaire.copy()
        qdf.columns = qdf.columns.astype(str).str.strip()

        if {"Question_No", "Question_Text"}.issubset(qdf.columns):
            for _, row in qdf.iterrows():
                qno = str(row["Question_No"]).strip()

                question_lookup[qno] = {
                    "text": row.get(
                        "Question_Text", "Not available"
                    ),
                    "type": row.get(
                        "Question_Type", "Not specified"
                    )
                }

    # Analyse each question separately
    for question_no, group in df.groupby(
        "Question_No", sort=False
    ):

        qno = str(question_no).strip()

        metadata = question_lookup.get(qno, {})

        question_text = metadata.get(
            "text", "Question text unavailable"
        )

        question_type = metadata.get(
            "type", "Not specified"
        )

        # Identify response categories
        response_count = group["Response"].nunique()

        # Identify sample base
        bases = group["Base_N"].dropna().unique()

        if len(bases) == 1:
            base_n = bases[0]
        else:
            base_n = "Varies / Missing"

            if len(bases) > 1:
                warnings.append(
                    f"{qno}: Multiple sample bases detected."
                )

        # Calculate percentage total
        percentage_total = group["Percentage"].sum()

        # Basic validation
        if group["Count"].isna().any():
            warnings.append(
                f"{qno}: Missing or invalid count values."
            )

        if group["Percentage"].isna().any():
            warnings.append(
                f"{qno}: Missing or invalid percentage values."
            )

        if group["Base_N"].isna().any():
            warnings.append(
                f"{qno}: Missing sample base values."
            )

        if (
            str(question_type).lower().startswith("single")
            and abs(percentage_total - 100) > 1.5
        ):
            warnings.append(
                f"{qno}: Single-response percentages "
                f"total {percentage_total:.1f}%."
            )

        if (
            str(question_type).lower().startswith("multiple")
            and percentage_total > 100
        ):
            # This can be valid for multiple-response questions
            pass

        if (
            group["Count"].notna().any()
            and group["Base_N"].notna().any()
            and (group["Count"] > group["Base_N"]).any()
        ):
            warnings.append(
                f"{qno}: A response count exceeds its base."
            )

        # Store question profile
        results.append({
            "Question": qno,
            "Question Text": question_text,
            "Question Type": question_type,
            "Response Categories": response_count,
            "Sample Base": base_n,
            "Percentage Total": round(
                percentage_total, 1
            ),
            "Number of Rows": len(group)
        })

    result_df = pd.DataFrame(results)

    return result_df, warnings


def identify_crosstabs(cross_tabs):
    """
    Identify question and demographic segment structures
    in a market research cross-tabulation dataset.
    """

    df = cross_tabs.copy()
    df.columns = df.columns.astype(str).str.strip()

    required_columns = [
        "Question_No",
        "Segment_Variable",
        "Segment",
        "Response",
        "Count",
        "Segment_Base_N",
        "Row_Percentage"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        return None, None, [
            f"Missing required columns: {missing_columns}"
        ]

    # Convert numerical columns
    for col in ["Count", "Segment_Base_N", "Row_Percentage"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    warnings = []

    # Question and demographic-level summary
    summary = (
        df.groupby(
            ["Question_No", "Segment_Variable"],
            dropna=False
        )
        .agg(
            Number_of_Segments=("Segment", "nunique"),
            Response_Categories=("Response", "nunique"),
            Number_of_Records=("Response", "size"),
            Different_Sample_Bases=("Segment_Base_N", "nunique")
        )
        .reset_index()
    )

    # Individual demographic segment details
    details = []

    grouped = df.groupby(
        ["Question_No", "Segment_Variable", "Segment"],
        dropna=False,
        sort=False
    )

    for (question, variable, segment), group in grouped:

        percentage_total = group["Row_Percentage"].sum()
        count_total = group["Count"].sum()

        bases = group["Segment_Base_N"].dropna().unique()

        if len(bases) == 1:
            base_n = bases[0]
        else:
            base_n = None
            warnings.append(
                f"{question} - {variable} - {segment}: "
                "Missing or inconsistent sample base."
            )

        if abs(percentage_total - 100) > 1.5:
            warnings.append(
                f"{question} - {variable} - {segment}: "
                f"Row percentages total {percentage_total:.1f}%."
            )

        if base_n is not None and count_total != base_n:
            warnings.append(
                f"{question} - {variable} - {segment}: "
                f"Count total ({count_total}) does not match "
                f"sample base ({base_n})."
            )

        if group["Count"].isna().any():
            warnings.append(
                f"{question} - {segment}: Missing count values."
            )

        if group["Row_Percentage"].isna().any():
            warnings.append(
                f"{question} - {segment}: Missing percentage values."
            )

        details.append({
            "Question": question,
            "Segment Variable": variable,
            "Segment": segment,
            "Response Categories": group["Response"].nunique(),
            "Sample Base": base_n,
            "Total Count": count_total,
            "Percentage Total": round(percentage_total, 1)
        })

    details_df = pd.DataFrame(details)

    return summary, details_df, warnings



def identify_respondent_data(
    respondent_data,
    questionnaire=None,
    codebook=None
):
    """
    Identify respondent IDs, demographic variables,
    question variables and multiple-response fields.
    """

    df = respondent_data.copy()
    df.columns = df.columns.astype(str).str.strip()

    warnings = []
    variable_details = []

    # 1. Identify respondent ID
    id_columns = [
        col for col in df.columns
        if col.lower() in [
            "respondent_id", "respondentid", "id"
        ]
    ]

    id_column = id_columns[0] if id_columns else None

    if id_column is None:
        warnings.append("Respondent ID column not identified.")
    else:
        if df[id_column].isna().any():
            warnings.append("Missing respondent IDs detected.")

        if df[id_column].duplicated().any():
            warnings.append("Duplicate respondent IDs detected.")

    # 2. Read Codebook metadata
    codebook_lookup = {}

    if codebook is not None:
        cb = codebook.copy()
        cb.columns = cb.columns.astype(str).str.strip()

        if {"Variable", "Label", "Data_Type"}.issubset(cb.columns):
            for _, row in cb.iterrows():
                variable = str(row["Variable"]).strip()

                codebook_lookup[variable] = {
                    "label": row["Label"],
                    "data_type": row["Data_Type"],
                    "coding": row.get("Values_or_Coding", "")
                }

    # 3. Identify questionnaire question numbers
    question_lookup = {}

    if questionnaire is not None:
        qdf = questionnaire.copy()
        qdf.columns = qdf.columns.astype(str).str.strip()

        if {"Question_No", "Question_Text", "Question_Type"}.issubset(qdf.columns):
            for _, row in qdf.iterrows():
                question_lookup[str(row["Question_No"]).strip()] = {
                    "text": row["Question_Text"],
                    "type": row["Question_Type"]
                }

    # 4. Identify variable categories
    demographic_names = {
        "age_group", "gender", "region", "sec"
    }

    question_prefixes = {
        "Q1_": "Q1",
        "Q2_": "Q2",
        "Q3_": "Q3",
        "Q4_": "Q4",
        "Q5_": "Q5"
    }

    for column in df.columns:

        if column == id_column:
            category = "Respondent ID"
            question_no = "Not applicable"

        elif column.lower() in demographic_names:
            category = "Demographic"
            question_no = "Not applicable"

        elif column.startswith("Feature_"):
            category = "Multiple-response field"
            question_no = "Q6"

        else:
            matched_prefix = next(
                (
                    prefix for prefix in question_prefixes
                    if column.startswith(prefix)
                ),
                None
            )

            if matched_prefix:
                category = "Question response"
                question_no = question_prefixes[matched_prefix]
            else:
                category = "Unclassified"
                question_no = "Not identified"

        metadata = codebook_lookup.get(column, {})

        # Data quality checks
        missing_count = int(df[column].isna().sum())
        unique_count = int(df[column].nunique(dropna=True))

        if missing_count > 0:
            warnings.append(
                f"{column}: {missing_count} missing values."
            )

        # Check multiple-response binary fields
        if category == "Multiple-response field":
            valid_values = set(df[column].dropna().unique())

            if not valid_values.issubset({0, 1}):
                warnings.append(
                    f"{column}: Expected binary values 0 and 1."
                )

        # Questionnaire metadata
        question_metadata = question_lookup.get(
            question_no, {}
        )

        variable_details.append({
            "Variable": column,
            "Category": category,
            "Question No": question_no,
            "Question Type": question_metadata.get(
                "type", "Not applicable"
            ),
            "Codebook Label": metadata.get(
                "label", "Not available"
            ),
            "Data Type": str(df[column].dtype),
            "Missing Values": missing_count,
            "Unique Values": unique_count
        })

    profile = pd.DataFrame(variable_details)

    # 5. Overall dataset summary
    summary = {
        "Total Respondents": len(df),
        "Total Variables": len(df.columns),
        "Respondent ID Column": id_column,
        "Demographic Variables": int(
            (profile["Category"] == "Demographic").sum()
        ),
        "Question Response Variables": int(
            (profile["Category"] == "Question response").sum()
        ),
        "Multiple Response Variables": int(
            (profile["Category"] == "Multiple-response field").sum()
        ),
        "Unclassified Variables": int(
            (profile["Category"] == "Unclassified").sum()
        )
    }

    return summary, profile, warnings
