
import pandas as pd

from mr_ai_engine import generate_question_inference

# Load the synthetic market research dataset
file_path = "MR_Smartphone_Research_Demo.xlsx"

tabulations_df = pd.read_excel(
    file_path,
    sheet_name="Tabulations"
)

questionnaire_df = pd.read_excel(
    file_path,
    sheet_name="Questionnaire"
)

print("\nAI MARKET RESEARCH INFERENCE TEST")
print("=" * 50)

# Start with Q1: Preferred Smartphone Brand
result = generate_question_inference(
    tabulations_df=tabulations_df,
    question_no="Q1",
    questionnaire_df=questionnaire_df
)

print("\nQUESTION:", result["question_text"])

print("\nVERIFIED DATA:")
for item in result["verified_data"]["results"]:
    print(
        f"{item['response']}: "
        f"{item['count']} respondents "
        f"({item['percentage']}%)"
    )

print("\nAI-GENERATED INFERENCE:")
print("-" * 50)
print(result["inference"])

print("\nMODEL USED:", result["model_used"])

print("\nTEST COMPLETED SUCCESSFULLY!")