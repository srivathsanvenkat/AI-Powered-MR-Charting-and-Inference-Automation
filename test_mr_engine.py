
import pandas as pd
from mr_engine import identify_tabulations

# Load the demo workbook
file_path = "MR_Smartphone_Research_Demo.xlsx"

tabulations = pd.read_excel(
    file_path,
    sheet_name="Tabulations"
)

questionnaire = pd.read_excel(
    file_path,
    sheet_name="Questionnaire"
)

# Run the identification engine
results, warnings = identify_tabulations(
    tabulations,
    questionnaire
)

print("\n========== MR STRUCTURE IDENTIFICATION TEST ==========\n")

if results is None:
    print("TEST FAILED")
    for warning in warnings:
        print(warning)

else:
    print("TEST PASSED: Tabulation structure identified.\n")

    print(results.to_string(index=False))

    print("\n========== VALIDATION WARNINGS ==========\n")

    if warnings:
        for warning in warnings:
            print("-", warning)
    else:
        print("No validation warnings detected.")

    # Basic automated checks
    assert len(results) == 6, "Expected 6 questions."

    assert set(results["Question"]) == {
        "Q1", "Q2", "Q3", "Q4", "Q5", "Q6"
    }, "Question identification is incomplete."

    assert results["Response Categories"].sum() == 29, (
        "Expected 29 response categories in total."
    )

    assert (
        results.loc[
            results["Question"] == "Q6",
            "Question Type"
        ].iloc[0] == "Multiple response"
    ), "Q6 should be identified as a multiple-response question."

    assert (
        results.loc[
            results["Question"] == "Q3",
            "Question Type"
        ].iloc[0] == "Rating scale (5-point)"
    ), "Q3 should be identified as a rating-scale question."

    print("\nALL AUTOMATED CHECKS PASSED.")
