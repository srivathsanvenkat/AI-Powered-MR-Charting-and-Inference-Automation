
import os
import json
import re

from dotenv import load_dotenv
from google import genai

from gemini_model_manager import get_selected_models


load_dotenv()


def prepare_question_data(tabulations_df, question_no, questionnaire_df=None):
    """Prepare verified statistics for one research question."""

    required_columns = {
        "Question_No", "Response", "Count", "Base_N", "Percentage"
    }

    if not required_columns.issubset(tabulations_df.columns):
        raise ValueError("Tabulations dataset is missing required columns.")

    question_data = tabulations_df[
        tabulations_df["Question_No"].astype(str).str.strip()
        == str(question_no).strip()
    ].copy()

    if question_data.empty:
        raise ValueError(f"No data found for {question_no}.")

    for column in ["Count", "Base_N", "Percentage"]:
        question_data[column] = __import__("pandas").to_numeric(
            question_data[column], errors="raise"
        )

    if (question_data["Count"] < 0).any():
        raise ValueError("Negative response counts found.")

    if (question_data["Base_N"] <= 0).any():
        raise ValueError("Invalid respondent base found.")

    question_data["Verified_Percentage"] = (
        question_data["Count"] / question_data["Base_N"] * 100
    ).round(1)

    question_text = str(question_no)

    if questionnaire_df is not None:
        match = questionnaire_df[
            questionnaire_df["Question_No"].astype(str).str.strip()
            == str(question_no).strip()
        ]

        if not match.empty:
            question_text = match.iloc[0]["Question_Text"]

    results = []

    for _, row in question_data.iterrows():
        results.append({
            "response": str(row["Response"]),
            "count": int(row["Count"]),
            "base": int(row["Base_N"]),
            "percentage": float(row["Verified_Percentage"])
        })

    return {
        "question_no": str(question_no),
        "question_text": str(question_text),
        "results": results
    }


def generate_question_inference(
    tabulations_df,
    question_no,
    questionnaire_df=None
):
    """Generate an AI-powered inference using the latest eligible model."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")

    verified_data = prepare_question_data(
        tabulations_df,
        question_no,
        questionnaire_df
    )

    client = genai.Client(api_key=api_key)

    try:
        models = get_selected_models(api_key)

        if not models:
            raise RuntimeError("No eligible Gemini models found.")

        prompt = f"""
You are an experienced market research analyst.

Analyse the following verified market research results.

QUESTION:
{verified_data['question_text']}

QUESTION NUMBER:
{verified_data['question_no']}

VERIFIED RESULTS:
{json.dumps(verified_data['results'], indent=2)}

INSTRUCTIONS:

1. Identify the most important finding.
2. Explain the response pattern.
3. Explain its possible business implication.
4. Use simple, professional market research language.
5. Use only the supplied numerical values.
6. Do not invent percentages, counts or respondent characteristics.
7. Do not claim statistical significance.
8. Clearly distinguish observed findings from possible explanations.

FORMAT:

Key Finding:
Data Interpretation:
Business Implication:
"""

        for model in models:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response.text:
                    return {
                        "question_no": verified_data["question_no"],
                        "question_text": verified_data["question_text"],
                        "inference": response.text,
                        "model_used": model,
                        "verified_data": verified_data
                    }

            except Exception as error:
                print(f"Model {model} failed: {error}")
                error_code = getattr(error, "code", None)

                if error_code not in [404, 429, 500, 502, 503, 504]:
                    raise

                print("Trying the backup model...")

        raise RuntimeError("All available Gemini models failed.")

    finally:
        client.close()
