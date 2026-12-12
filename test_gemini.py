
import os
from dotenv import load_dotenv

from gemini_model_manager import generate_with_latest_model

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file.")

prompt = """
You are assisting with a market research project.

Explain in two sentences why market research
inferences are useful for business decisions.
"""

try:
    result, selected_model = generate_with_latest_model(
        prompt,
        api_key
    )

    print("\nGENERATED RESPONSE")
    print("-" * 50)
    print(result)

    print("\nMODEL USED:", selected_model)
    print("\nSUCCESS: Automatic model selection is working!")

except Exception as error:
    print("\nERROR:", error)