# SignBridge: Speech Processing and PSL Generation System

SignBridge is a browser-based system that converts spoken content from YouTube videos into Pakistan Sign Language (PSL) representations. It improves accessibility for deaf and hard-of-hearing users by transforming audio into visual sign outputs.

---

## 🚀 Features

- 🎥 Extracts audio from YouTube videos
- 🧠 Speech-to-text using Whisper (via Groq API)
- ✂️ Text simplification using rule-based processing
- 🤟 Mapping of text to Pakistan Sign Language (PSL)
- 🌐 Browser extension interface (HTML, CSS, JavaScript)
- ⚡ Chunk-based processing for long videos

---

## 🏗️ System Workflow

1. User inputs YouTube URL  
2. Audio is extracted using yt-dlp  
3. Audio is split into chunks  
4. Whisper model converts speech → text  
5. Text is simplified  
6. Words are mapped to PSL videos  
7. Output is displayed as visual sequence  

---

## 🛠️ Tech Stack

### Backend
- Python
- FastAPI
- Groq Whisper API
- NLTK (text processing)

### Frontend
- HTML, CSS, JavaScript (Browser Extension)

### Libraries
- yt-dlp
- ffmpeg
- pydub
- transformers (optional future use)

---

## ⚙️ Installation

### 1. Clone Repository
```bash
git clone https://github.com/your-username/signbridge.git
cd signbridge

Before running the project, make sure to install the following dependencies:

1. Install SpaCy Language Model
python -m spacy download en_core_web_sm
2. Install FFmpeg (System Requirement)

FFmpeg is required for audio processing.

Windows:
Download from https://ffmpeg.org/download.html
 and add it to your system PATH.

