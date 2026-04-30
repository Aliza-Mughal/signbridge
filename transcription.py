from groq import Groq
import os
from dotenv import load_dotenv
from pathlib import Path
import json
import ffmpeg
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==============================
# Setup
# ==============================

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found")

client = Groq(api_key=API_KEY)

TEXT_OUTPUT_DIR = Path("data/text")
TEXT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==============================
# SPLIT AUDIO
# ==============================

def split_audio(audio_path, chunk_duration=60):  # 🔥 increased from 30 → 60
    print("✂ Splitting audio into chunks...")

    chunks = []
    base = Path(audio_path).stem

    probe = ffmpeg.probe(audio_path)
    duration = float(probe['format']['duration'])

    start = 0
    index = 0

    while start < duration:
        chunk_file = f"data/audio/{base}_chunk_{index}.wav"

        (
            ffmpeg
            .input(audio_path, ss=start, t=chunk_duration)
            .output(chunk_file, ar=16000, ac=1)
            .overwrite_output()
            .run(quiet=True)
        )

        chunks.append((index, chunk_file))  # keep index
        start += chunk_duration
        index += 1

    print(f"✅ {len(chunks)} chunks created")
    return chunks


# ==============================
# PROCESS SINGLE CHUNK
# ==============================

def process_chunk(index, chunk_file):
    try:
        with open(chunk_file, "rb") as f:
            transcript = client.audio.transcriptions.create(
                file=f,
                model="whisper-large-v3",
                response_format="verbose_json"
            )

        data = transcript.model_dump()
        segments = data.get("segments", [])

        return index, segments

    except Exception as e:
        print(f"❌ Error in chunk {index}:", e)
        return index, []


# ==============================
# TRANSCRIBE (PARALLEL)
# ==============================

def transcribe_audio(audio_path):
    audio_path = Path(audio_path)

    output_file = TEXT_OUTPUT_DIR / f"{audio_path.stem}_segments.json"

    if output_file.exists():
        print("📄 Using cached transcript...")
        return json.load(open(output_file, "r", encoding="utf-8"))

    # STEP 1: split audio
    chunks = split_audio(audio_path)

    all_segments = []
    offset = 0

    print("⚡ Processing chunks in parallel...")

    # 🔥 THREAD POOL (parallel execution)
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [
            executor.submit(process_chunk, idx, chunk)
            for idx, chunk in chunks
        ]

        results = []

        for future in as_completed(futures):
            results.append(future.result())

    # ==============================
    # SORT RESULTS (important!)
    # ==============================
    results.sort(key=lambda x: x[0])

    # ==============================
    # MERGE WITH TIMESTAMPS
    # ==============================
    for idx, segments in results:
        for seg in segments:
            seg["start"] += offset
            seg["end"] += offset

        all_segments.extend(segments)
        offset += 60  # match chunk duration

    # ==============================
    # SAVE
    # ==============================
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_segments, f, indent=2)

    print(f"💾 Final transcript saved: {output_file}")
    return all_segments


# ==============================
# TEST
# ==============================

if __name__ == "__main__":
    path = input("Enter WAV path: ")
    segments = transcribe_audio(path)
    print(f"\n✅ Total segments: {len(segments)}")