from download_audio import download_youtube_audio
from transcription import transcribe_audio
from singlevideo import psl_from_transcription
from pathlib import Path

# ==============================
# Main Pipeline
# ==============================
def main():
    youtube_url = input("🎬 Enter YouTube URL: ")

    # Step 1: Download audio
    print("\n🎬 Step 1: Downloading audio...")
    audio_path = download_youtube_audio(youtube_url)
    print(f"✅ Audio downloaded: {audio_path}\n")

    # Step 2: Transcribe audio (or load existing)
    print("🎤 Step 2: Transcribing audio...")
    segments = transcribe_audio(audio_path)
    if not segments:
        print("⚠ No transcription segments returned. Exiting.")
        return

    # Save full transcript text (optional, for reference)
    full_text_path = Path("data/text") / f"{Path(audio_path).stem}_full.txt"
    with open(full_text_path, "w", encoding="utf-8") as f:
        f.write(" ".join([seg.get("text", "") for seg in segments]))
    print(f"✅ Full transcript saved: {full_text_path}\n")

    # Step 3: Play PSL video sequence in real-time
    print("🤟 Step 3: Displaying PSL video in real-time...")
    psl_from_transcription(segments)

    print("\n🎉 Pipeline finished successfully!")

# ==============================
# Run
# ==============================
if __name__ == "__main__":
    main()