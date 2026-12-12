
import pandas as pd

file_path = "MR_Smartphone_Research_Demo.xlsx"

sheets_to_inspect = [
    "Respondent_Data",
    "Questionnaire",
    "Codebook"
]

for sheet in sheets_to_inspect:

    print("\n" + "=" * 65)
    print(f"SHEET: {sheet}")
    print("=" * 65)

    df = pd.read_excel(
        file_path,
        sheet_name=sheet
    )

    print("\nNumber of rows:", len(df))
    print("Number of columns:", len(df.columns))

    print("\nColumn names:")
    for column in df.columns:
        print("-", column)

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))
