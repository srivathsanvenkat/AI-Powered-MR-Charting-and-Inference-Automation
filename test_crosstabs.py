
import pandas as pd
from mr_engine import identify_crosstabs

# Load the cross-tabulation sheet
file_path = "MR_Smartphone_Research_Demo.xlsx"

cross_tabs = pd.read_excel(
    file_path,
    sheet_name="Cross_Tabs"
)

# Run the identification engine
summary, details, warnings = identify_crosstabs(
    cross_tabs
)

print("\n========== CROSS-TABULATION TEST ==========\n")

if summary is None:
    print("TEST FAILED")
    for warning in warnings:
        print(warning)

else:
    print("CROSS-TABULATION STRUCTURE IDENTIFIED.\n")

    print("QUESTION AND SEGMENT SUMMARY:\n")
    print(summary.to_string(index=False))

    print("\nINDIVIDUAL DEMOGRAPHIC SEGMENTS:\n")
    print(details.to_string(index=False))

    print("\nVALIDATION WARNINGS:\n")

    if warnings:
        for warning in warnings:
            print("-", warning)
    else:
        print("No validation warnings detected.")

    # Automated checks
    assert len(cross_tabs) == 70
    assert len(summary) == 4
    assert len(details) == 14

    assert set(summary["Question_No"]) == {
        "Q1", "Q2", "Q3"
    }

    assert set(summary["Segment_Variable"]) == {
        "Gender", "Age_Group", "SEC", "Region"
    }

    assert warnings == [], (
        "Unexpected validation warnings detected."
    )

    print("\nALL CROSS-TABULATION CHECKS PASSED.")
