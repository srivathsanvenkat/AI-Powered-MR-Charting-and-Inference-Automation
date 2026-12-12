
import pandas as pd

from mr_engine import identify_respondent_data

file_path = "MR_Smartphone_Research_Demo.xlsx"

# Load workbook sheets
respondents = pd.read_excel(
    file_path,
    sheet_name="Respondent_Data"
)

questionnaire = pd.read_excel(
    file_path,
    sheet_name="Questionnaire"
)

codebook = pd.read_excel(
    file_path,
    sheet_name="Codebook"
)

# Run identification engine
summary, profile, warnings = identify_respondent_data(
    respondents,
    questionnaire,
    codebook
)

print("\n========== RESPONDENT DATA IDENTIFICATION ==========\n")

print("DATASET SUMMARY:\n")

for key, value in summary.items():
    print(f"{key}: {value}")

print("\nVARIABLE IDENTIFICATION:\n")
print(profile.to_string(index=False))

print("\nVALIDATION WARNINGS:\n")

if warnings:
    for warning in warnings:
        print("-", warning)
else:
    print("No validation warnings detected.")

# Automated checks
assert summary["Total Respondents"] == 300
assert summary["Total Variables"] == 15

assert summary["Respondent ID Column"] == "Respondent_ID"

assert summary["Demographic Variables"] == 4
assert summary["Question Response Variables"] == 5
assert summary["Multiple Response Variables"] == 5
assert summary["Unclassified Variables"] == 0

assert profile["Missing Values"].sum() == 0

assert warnings == [], (
    "Unexpected data quality warnings detected."
)

print("\nALL RESPONDENT DATA CHECKS PASSED.")
