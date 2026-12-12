
import os
import pandas as pd

from mr_charting import generate_question_chart


# Load the Phase 1 synthetic research workbook.
file_path = "MR_Smartphone_Research_Demo.xlsx"

tabulations = pd.read_excel(
    file_path,
    sheet_name="Tabulations"
)

questionnaire = pd.read_excel(
    file_path,
    sheet_name="Questionnaire"
)

# Create a folder for the generated charts.
os.makedirs("generated_charts", exist_ok=True)

# Generate charts for all six research questions.
questions = sorted(
    tabulations["Question_No"].dropna().astype(str).unique()
)

print("\nMARKET RESEARCH CHART GENERATION TEST")
print("-" * 45)

for question_no in questions:

    result = generate_question_chart(
        tabulations,
        question_no,
        questionnaire
    )

    output_file = os.path.join(
        "generated_charts",
        f"{question_no}_chart.html"
    )

    result["figure"].write_html(output_file)

    print(f"\nQuestion: {result['question_no']}")
    print(f"Question text: {result['question_text']}")
    print(f"Question type: {result['question_type']}")
    print(f"Chart type: {result['chart_type']}")
    print(f"Base size: {result['base_n']}")
    print(f"Response categories: {result['response_count']}")
    print(f"Saved: {output_file}")

print("\n" + "-" * 45)
print("CHART GENERATION TEST COMPLETED")
