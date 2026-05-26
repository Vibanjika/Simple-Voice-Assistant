let mediaRecorder;
let chunks = [];
let isRecording = false;

const chat = document.getElementById("chat");
const micBtn = document.getElementById("micBtn");

micBtn.onclick = async () => {

  if (!isRecording) {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    mediaRecorder = new MediaRecorder(stream);
    chunks = [];

    mediaRecorder.start();
    isRecording = true;
    micBtn.innerText = "⏹ Stop";

    mediaRecorder.ondataavailable = (e) => {
      chunks.push(e.data);
    };

  } else {

    mediaRecorder.stop();
    isRecording = false;
    micBtn.innerText = "🎤 Start";

    mediaRecorder.onstop = async () => {

      const blob = new Blob(chunks, { type: "audio/webm" });
      chunks = [];

      addMessage("Processing...", "user");

      const fd = new FormData();

      // ✅ VERY IMPORTANT (matches FastAPI)
      fd.append("file", blob, "speech.webm");
      fd.append("session_id", "demo");

      try {
        const res = await fetch("http://127.0.0.1:8000/assistant", {
          method: "POST",
          body: fd
        });

        console.log("Status:", res.status);

        if (!res.ok) {
          throw new Error("Server error");
        }

        const data = await res.json();
        console.log(data);

        addMessage(data.response, "bot");

        const audio = new Audio("data:audio/mp3;base64," + data.audio_base64);
        audio.play();

      } catch (err) {
        console.error(err);
        addMessage("❌ Error: " + err.message, "bot");
      }
    };
  }
};

function addMessage(text, sender) {
  const div = document.createElement("div");
  div.innerText = sender + ": " + text;
  chat.appendChild(div);
}