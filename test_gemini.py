import os
from dotenv import load_dotenv
from google import genai


def main():
    load_dotenv()
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    model_name = os.getenv("GEMINI_FLASH_MODEL", "gemini-flash-lite-latest")
    response = client.models.generate_content(
        model=model_name,
        contents="Hi",
    )
    print(response.text)


if __name__ == "__main__":
    main()