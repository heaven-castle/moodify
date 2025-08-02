import os
import re
import requests
import base64
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# =========================
# MANUAL MOOD CLASSIFICATION
# =========================

MOOD_KEYWORDS = {
    "BAHAGIA": ["senang", "bahagia", "gembira", "ceria", "semangat"],
    "SEDIH": ["sedih", "kecewa", "galau", "patah hati", "murung"],
    "MARAH": ["marah", "kesal", "benci", "emosi"],
    "TAKUT": ["takut", "cemas", "khawatir", "gelisah"],
    "NETRAL": ["biasa", "normal", "baik-baik saja", "stabil"]
}

def classify_mood_manual(text):
    text = text.lower()
    for mood, keywords in MOOD_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return mood
    return "NETRAL"

# =========================
# GEMINI: EMOTION DETECTOR
# =========================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def detect_mood_with_gemini(text):
    if not GEMINI_API_KEY:
        print("[GEMINI] API Key tidak ditemukan. Gunakan metode manual.")
        return classify_mood_manual(text)

    try:
        model = genai.GenerativeModel("gemini-pro")
        prompt = (
            f"Deteksi emosi dari teks berikut: '{text}'. "
            "Pilih salah satu dari: bahagia, sedih, marah, takut, netral. "
            "Balas hanya dengan satu kata sesuai emosinya."
        )
        response = model.generate_content(prompt)
        result = response.text.strip().lower()

        for mood in MOOD_KEYWORDS.keys():
            if mood.lower() in result:
                return mood.upper()
        return "NETRAL"
    except Exception as e:
        print(f"[GEMINI ERROR] {e}")
        return classify_mood_manual(text)

# =========================
# SPOTIFY API HANDLING
# =========================

MOOD_TO_GENRE = {
    "BAHAGIA": "pop",
    "SEDIH": "acoustic",
    "MARAH": "rock",
    "TAKUT": "ambient",
    "NETRAL": "chill"
}

def get_spotify_token():
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret:
        print("[SPOTIFY] Client ID/Secret tidak ditemukan.")
        return None

    auth_str = f"{client_id}:{client_secret}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {b64_auth}"
    }
    data = {
        "grant_type": "client_credentials"
    }

    try:
        response = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)
        response.raise_for_status()
        return response.json().get("access_token")
    except Exception as e:
        print(f"[SPOTIFY TOKEN ERROR] {e}")
        return None

def search_spotify_tracks(mood, token, limit=5):
    genre = MOOD_TO_GENRE.get(mood.upper(), "pop")
    url = "https://api.spotify.com/v1/search"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    params = {
        "q": f"genre:{genre}",
        "type": "track",
        "limit": limit
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        items = response.json().get("tracks", {}).get("items", [])
        return [
            {
                "title": item["name"],
                "artist": item["artists"][0]["name"],
                "url": item["external_urls"]["spotify"]
            }
            for item in items
        ]
    except Exception as e:
        print(f"[SPOTIFY SEARCH ERROR] {e}")
        return []

