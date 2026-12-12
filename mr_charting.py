
import pandas as pd
import plotly.express as px


REQUIRED_COLUMNS = {
    "Question_No",
    "Response",
    "Count",
    "Base_N",
    "Percentage",
}


def generate_question_chart(tabulations_df, question_no, questionnaire_df=None):
    """
    Generate a percentage-based chart for one MR question.

    The input must be the Tabulations dataset.
    Python uses the supplied counts and percentages; it does not
    estimate or invent survey results.
    """

    missing_columns = REQUIRED_COLUMNS - set(tabulations_df.columns)

    if missing_columns:
        raise ValueError(
            f"Tabulations dataset is missing columns: "
            f"{', '.join(sorted(missing_columns))}"
        )

    question_data = tabulations_df[
        tabulations_df["Question_No"].astype(str) == str(question_no)
    ].copy()

    if question_data.empty:
        raise ValueError(f"No tabulation data found for {question_no}.")

    question_data["Count"] = pd.to_numeric(
        question_data["Count"], errors="coerce"
    )
    question_data["Percentage"] = pd.to_numeric(
        question_data["Percentage"], errors="coerce"
    )
    question_data["Base_N"] = pd.to_numeric(
        question_data["Base_N"], errors="coerce"
    )

    question_data = question_data.dropna(
        subset=["Response", "Count", "Percentage"]
    )

    if question_data.empty:
        raise ValueError(f"No valid response data found for {question_no}.")

    # Get the question wording and type, if the Questionnaire sheet is supplied.
    question_text = str(question_no)
    question_type = "Single response"

    if (
        questionnaire_df is not None
        and {"Question_No", "Question_Text"}.issubset(questionnaire_df.columns)
    ):
        matching_question = questionnaire_df[
            questionnaire_df["Question_No"].astype(str) == str(question_no)
        ]

        if not matching_question.empty:
            question_text = str(
                matching_question.iloc[0]["Question_Text"]
            )

            if "Question_Type" in questionnaire_df.columns:
                question_type = str(
                    matching_question.iloc[0]["Question_Type"]
                )

    # Determine the chart title and axis labels.
    question_type_lower = question_type.lower()

    if "multiple" in question_type_lower:
        chart_type = "Multiple-response bar chart"
    elif "rating" in question_type_lower or "scale" in question_type_lower:
        chart_type = "Rating-scale bar chart"
    else:
        chart_type = "Single-response bar chart"

    # Use the actual survey percentages.
    # Horizontal bars make longer response labels easier to read.
    fig = px.bar(
        question_data,
        x="Percentage",
        y="Response",
        orientation="h",
        text="Percentage",
        hover_data=["Count", "Base_N"],
        title=question_text,
        labels={
            "Percentage": "Percentage (%)",
            "Response": "Response",
            "Count": "Number of respondents",
            "Base_N": "Base size",
        },
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        cliponaxis=False,
    )

    fig.update_layout(
        xaxis_title="Percentage (%)",
        yaxis_title="Response category",
        yaxis=dict(autorange="reversed"),
        height=max(400, len(question_data) * 45),
        margin=dict(l=20, r=60, t=70, b=40),
        showlegend=False,
    )

    base_values = question_data["Base_N"].dropna()

    base_n = (
        int(base_values.iloc[0])
        if not base_values.empty
        else None
    )

    return {
        "figure": fig,
        "question_no": str(question_no),
        "question_text": question_text,
        "question_type": question_type,
        "chart_type": chart_type,
        "base_n": base_n,
        "response_count": len(question_data),
    }
