import os
import certifi
from dotenv import load_dotenv
from google import genai

# Force Python to use certifi's SSL certificates
os.environ["SSL_CERT_FILE"] = certifi.where()

# Load .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
print("API Key Loaded:", bool(api_key))  # True if key is found

if not api_key:
    raise Exception("GEMINI_API_KEY not found in environment")

# Initialize client
try:
    client = genai.Client(api_key=api_key)
    print("✅ Gemini client initialized successfully")
    
    # Quick test request
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Hello Gemini! Ping test."
    )
    
    print("Response from Gemini:", resp.text)
except Exception as e:
    print("Error:", e)

