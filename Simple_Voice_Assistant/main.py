from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import OpenAI
import tempfile, base64
from dotenv import load_dotenv
import os
from fastapi import FastAPI, UploadFile, File, Form

# Create app
app = FastAPI()

# Root route (fixes "Not Found")
@app.get("/")
def home():
    return {"message": "API is working 🚀"}

# Assistant route (file upload)
@app.post("/assistant")
async def assistant(
    file: UploadFile = File(...),
    session_id: str = Form("default")
):
    try:
        # Read file
        content = await file.read()

        # Convert to text safely
        text = content.decode("utf-8", errors="ignore")

        return {
            "filename": file.filename,
            "session_id": session_id,
            "content": text
        }

    except Exception as e:
        return {"error": str(e)}

load_dotenv()

app = FastAPI()

# ✅ CORS FIX (IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.get("/")
def home():
    return {"message": "Server is running"}

# ✅ MAIN ENDPOINT
@app.post("/assistant")
async def assistant(file: UploadFile, session_id: str = Form("default")):
    
    # 🔹 Save audio
    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
        content = await file.read()
        temp_audio.write(content)
        temp_audio_path = temp_audio.name

    # 🔹 Speech to Text
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=open(temp_audio_path, "rb")
    )

    user_text = transcript.text

    # 🔹 AI Response
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful voice assistant."},
            {"role": "user", "content": user_text}
        ]
    )

    ai_text = completion.choices[0].message.content

    # 🔹 Text to Speech
    speech = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        input=ai_text,
        voice="onyx"
    )

    audio_bytes = speech.read()
    audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

    return JSONResponse({
        "transcript": user_text,
        "response": ai_text,
        "audio_base64": audio_b64
    })