
import pandas as pd
from mr_ai_engine import generate_question_inference

FILE_PATH = "MR_Smartphone_Research_Demo.xlsx"

def main():

    print("\nAI MARKET RESEARCH - ALL QUESTIONS TEST")
    print("=" * 60)

    workbook = pd.ExcelFile(FILE_PATH)

    tabulations = pd.read_excel(
        workbook,
        sheet_name="Tabulations"
    )

    questionnaire = pd.read_excel(
        workbook,
        sheet_name="Questionnaire"
    )

    questions = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]

    results = []

    for question_no in questions:

        print("\n" + "=" * 60)
        print(f"GENERATING INFERENCE FOR {question_no}")
        print("=" * 60)

        try:

            result = generate_question_inference(
                tabulations_df=tabulations,
                question_no=question_no,
                questionnaire_df=questionnaire
            )

            print("\nQUESTION:")
            print(result["verified_data"]["question_text"])

            print("\nAI INFERENCE:")
            print(result["inference"])

            print("\nMODEL USED:")
            print(result["model_used"])

            results.append({
                "Question_No": question_no,
                "Status": "SUCCESS",
                "Model": result["model_used"],
                "Inference": result["inference"]
            })

        except Exception as error:

            print(f"\nFAILED: {error}")

            results.append({
                "Question_No": question_no,
                "Status": "FAILED",
                "Model": "N/A",
                "Inference": str(error)
            })

    results_df = pd.DataFrame(results)

    results_df.to_excel(
        "AI_Inference_Test_Results.xlsx",
        index=False
    )

    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    print(results_df[["Question_No", "Status", "Model"]])

    successful = (results_df["Status"] == "SUCCESS").sum()

    print(f"\nSuccessful questions: {successful}/6")
    print("Results saved to AI_Inference_Test_Results.xlsx")

if __name__ == "__main__":
    main()