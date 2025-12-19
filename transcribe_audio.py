from groq import Groq
import os

# 🪪 Step 1: Load Groq API key from environment variable
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 🎧 Step 2: Path of your audio file
audio_path = r"C:\SignStream\sign-fyp\data\audio\wheel.wav"

# 🗣️ Step 3: Send the file to Groq Whisper for transcription
with open(audio_path, "rb") as f:
    transcript = client.audio.transcriptions.create(
        file=f,
        model="whisper-large-v3"
    )

# 📝 Step 4: Print the result
print("\n🎤 Transcription Result:")
print(transcript.text)
