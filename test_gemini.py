from google import genai
import getpass

api_key = getpass.getpass("Enter your Gemini API key: ")

try:
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say hello in one sentence."
    )

    print("\nGemini response:")
    print(response.text)

except Exception as e:
    print("\nError type:", type(e).__name__)
    print("Error details:", e)