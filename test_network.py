import requests

try:
    r = requests.get("https://genai.googleapis.com/v1beta2/models")
    print("Status code:", r.status_code)
except Exception as e:
    print("Network error:", e)
