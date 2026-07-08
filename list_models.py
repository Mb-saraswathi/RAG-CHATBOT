import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key starts with: {api_key[:10] if api_key else 'None'}")
print(f"API Key length: {len(api_key) if api_key else 0}")

try:
    genai.configure(api_key=api_key)
    print("Listing all models...")
    for m in genai.list_models():
        print(f"Model: {m.name}, supported: {m.supported_generation_methods}")
except Exception as e:
    print(f"Exception occurred: {e}")
