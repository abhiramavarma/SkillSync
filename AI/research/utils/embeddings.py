import os
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def get_gemini_embedding(text: str):
    url = "https://api.gemini.com/v1/embeddings"  # Replace with correct endpoint
    headers = {"Authorization": f"Bearer {GEMINI_API_KEY}"}
    response = requests.post(url, json={"input": text}, headers=headers)
    response.raise_for_status()
    return response.json()["embedding"]
