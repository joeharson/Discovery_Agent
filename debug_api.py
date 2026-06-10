import os
from dotenv import load_dotenv
from google import genai

def list_available_models():
    load_dotenv()
    try:
        client = genai.Client()
        print("Authenticating and fetching available models...\n")
        
        # Iterate through models and find ones that support content generation
        for model in client.models.list():
            if 'generateContent' in model.supported_actions:
                print(f"✅ Found Supported Model: {model.name}")
                
    except Exception as e:
        print(f"API Error: {e}")

if __name__ == "__main__":
    list_available_models()