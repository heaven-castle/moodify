import streamlit as st
from utils import detect_mood_with_gemini, get_spotify_token, search_spotify_tracks
from PIL import Image

st.set_page_config(page_title="Moodify 🎵", layout="centered")

# ==========================
# HEADER SECTION
# ==========================

st.markdown("<h1 style='text-align: center;'>🎧 Moodify: Musik yang Mengerti Hatimu</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Tulis isi hatimu dan biarkan AI memilihkan musik yang sesuai dengan suasana jiwamu ✨</p>", unsafe_allow_html=True)

st.markdown("---")

# ==========================
# USER INPUT
# ==========================

user_input = st.text_area("Tulis perasaanmu di sini:", placeholder="Contoh: Hari ini aku merasa sangat senang dan penuh semangat...", height=150)

if st.button("🎶 Temukan Musik"):
    if not user_input.strip():
        st.warning("Tolong isi perasaanmu terlebih dahulu.")
    else:
        with st.spinner("Mendeteksi mood dan mencari musik terbaik..."):
            mood = detect_mood_with_gemini(user_input)
            token = get_spotify_token()
            if not token:
                st.error("Gagal mendapatkan akses ke Spotify.")
            else:
                tracks = search_spotify_tracks(mood, token)

        st.success(f"Mood terdeteksi: **{mood.capitalize()}** 🎯")
        st.markdown("---")

        if tracks:
            st.subheader("Rekomendasi Playlist:")
            for idx, track in enumerate(tracks, 1):
                st.markdown(f"**{idx}. {track['title']}** — {track['artist']}  \n[▶️ Dengarkan di Spotify]({track['url']})")
        else:
            st.error("Tidak ada lagu ditemukan untuk mood ini.")
