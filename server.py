import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from download_audio import download_youtube_audio
from transcription import transcribe_audio
from translate_hf import translate_to_english
from singlevideo import psl_from_transcription, PLAYBACK_SPEED

# 🔥 NEW: language detection
from langdetect import detect

app = Flask(__name__)
CORS(app)

print("🚀 Server running on http://127.0.0.1:5000")

PSL_DIR = "data/videos/pk-hfad-1.videos-mp4"
os.makedirs(PSL_DIR, exist_ok=True)


@app.route('/psl/<path:filename>')
def serve_psl(filename):
    return send_from_directory(PSL_DIR, filename)


@app.route('/process', methods=['POST'])
def process_video():
    data = request.get_json()

    if not data or "youtube_url" not in data:
        return jsonify({"status": "error", "message": "No YouTube URL"}), 400

    youtube_url = data["youtube_url"]
    print(f"\n🎬 Processing video: {youtube_url}")

    try:
        # ==============================
        # STEP 1 — Download Audio
        # ==============================
        audio_path = download_youtube_audio(youtube_url)
        print(f"🎧 Audio downloaded: {audio_path}")

        # ==============================
        # STEP 2 — Transcribe
        # ==============================
        segments = transcribe_audio(audio_path)

        if not segments:
            return jsonify({"status": "error", "message": "Transcription failed"}), 500

        print(f"🧠 {len(segments)} transcript segments")

        # ==============================
        # STEP 3 — LANGUAGE DETECTION
        # ==============================
        print("🌍 Checking language...")

        sample_text = " ".join([
            seg.get("text", "") for seg in segments[:5]
        ])

        try:
            detected_lang = detect(sample_text)
        except:
            detected_lang = "unknown"

        print(f"🔍 Detected language: {detected_lang}")

        translated_segments = []

        # ==============================
        # CASE 1 — English (SKIP TRANSLATION)
        # ==============================
        if detected_lang == "en":
            print("⚡ English detected → skipping translation")

            for seg in segments:
                translated_segments.append({
                    "start": seg.get("start", 0),
                    "end": seg.get("end", 0),
                    "text": seg.get("text", "").lower()
                })

        # ==============================
        # CASE 2 — NON-ENGLISH → TRANSLATE
        # ==============================
        else:
            print("🌍 Translating to English...")

            for seg in segments:
                text = seg.get("text", "").strip()

                if not text:
                    continue

                english_text = translate_to_english(text, src_lang="ur")

                translated_segments.append({
                    "start": seg.get("start", 0),
                    "end": seg.get("end", 0),
                    "text": english_text.lower()
                })

        print(f"✅ Processing complete: {len(translated_segments)} segments")

        # ==============================
        # STEP 4 — PSL Conversion
        # ==============================
        sequence = []
        MIN_WORD_DURATION = 0.5

        for seg in translated_segments:
            start = seg["start"]
            end = seg["end"]
            text = seg["text"]

            words = text.split()

            if not words:
                continue

            segment_duration = max(end - start, 0.1)
            per_word_duration = max(segment_duration / len(words), MIN_WORD_DURATION)

            for i, word in enumerate(words):
                try:
                    mapped = psl_from_transcription(
                        [{"text": word}],
                        return_sequence=True
                    )

                    if mapped:
                        if isinstance(mapped[0], tuple):
                            video_path, original_speed = mapped[0]
                        else:
                            video_path = mapped[0]
                            original_speed = PLAYBACK_SPEED

                        filename = os.path.basename(video_path)
                    else:
                        filename = "pk-hfad-1_wordless.mp4"
                        original_speed = PLAYBACK_SPEED

                except Exception as e:
                    print("⚠️ PSL mapping error:", e)
                    filename = "pk-hfad-1_wordless.mp4"
                    original_speed = PLAYBACK_SPEED

                word_start = start + i * per_word_duration
                word_end = min(start + (i + 1) * per_word_duration, end)

                clip_speed = original_speed * (original_speed / per_word_duration)
                clip_speed = max(0.5, min(clip_speed, 4.0))

                sequence.append({
                    "video": filename,
                    "start": word_start,
                    "end": word_end,
                    "speed": clip_speed
                })

        print(f"🤟 PSL sequence generated: {len(sequence)} clips")

        return jsonify({
            "status": "success",
            "sequence": sequence
        })

    except Exception as e:
        print("❌ ERROR:", e)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":
    os.makedirs("data/audio", exist_ok=True)

    # 🔥 IMPORTANT: prevent reload (avoids model reloading again)
    app.run(debug=True, use_reloader=False)