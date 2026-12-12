
from functools import lru_cache
from google import genai

@lru_cache(maxsize=1)
def get_selected_models(api_key):
    """
    Discover eligible Gemini models once and cache
    the primary and backup model names.
    """

    client = genai.Client(api_key=api_key)

    try:
        available_models = []

        for model in client.models.list():
            name = model.name.split("/")[-1]
            actions = model.supported_actions or []

            if "generateContent" not in actions:
                continue

            if "flash" not in name.lower():
                continue

            excluded = [
                "tts", "image", "embedding",
                "audio", "live", "robotics"
            ]

            if any(word in name.lower() for word in excluded):
                continue

            if any(word in name.lower() for word in [
                "preview", "experimental", "exp-"
            ]):
                continue

            available_models.append(name)

        def model_version(name):
            import re

            match = re.search(
                r"gemini-(\d+)\.(\d+)(?:\.(\d+))?",
                name.lower()
            )

            if not match:
                return (0, 0, 0, 0)

            major, minor, patch = match.groups()

            is_full_flash = "lite" not in name.lower()

            return (
                int(major),
                int(minor),
                int(patch or 0),
                int(is_full_flash)
            )

        available_models.sort(
            key=model_version,
            reverse=True
        )

        if not available_models:
            raise RuntimeError("No eligible Gemini Flash models found.")

        # Keep only primary and backup.
        selected = available_models[:2]

        print("\nSELECTED GEMINI MODELS")
        print("Primary:", selected[0])

        if len(selected) > 1:
            print("Backup:", selected[1])

        return tuple(selected)

    finally:
        client.close()

def discover_gemini_models(client):
    """
    Compatibility function for existing code.
    """
    models = []

    for model in client.models.list():
        name = model.name.split("/")[-1]

        if "generateContent" in (model.supported_actions or []):
            if "flash" in name.lower():
                models.append(name)

    return models