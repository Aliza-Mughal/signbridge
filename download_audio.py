import yt_dlp
import ffmpeg
from pathlib import Path

OUTPUT_DIR = Path("data/audio")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def download_youtube_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': str(OUTPUT_DIR / '%(id)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info.get('id')
        ext = info.get('ext', 'webm')

        input_file = OUTPUT_DIR / f"{video_id}.{ext}"
        wav_file = OUTPUT_DIR / f"{video_id}.wav"

        print("🎧 Converting FULL audio...")

        (
            ffmpeg
            .input(str(input_file))
            .output(str(wav_file), ar=16000, ac=1, format='wav')
            .overwrite_output()
            .run(quiet=True)
        )

        print(f"✅ Full audio saved: {wav_file}")

        return str(wav_file)


if __name__ == "__main__":
    youtube_url = input("Enter YouTube URL: ")
    download_youtube_audio(youtube_url)