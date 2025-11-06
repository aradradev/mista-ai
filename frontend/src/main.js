const chatWindow = document.getElementById("chatWindow");
const userPrompt = document.getElementById("userPrompt");
const sendBtn = document.getElementById("sendBtn");


const recordBtn = document.createElement('button')
recordBtn.id = 'recordBtn'
recordBtn.textContent = '🎙️'
document.querySelector('.chat-input').appendChild(recordBtn)


let mediaRecorder;
let audioChunks = [];
let isRecording = false;

sendBtn.addEventListener("click", sendMessage);
recordBtn.addEventListener('click', toggleRecording)
userPrompt.addEventListener("keypress", (e) => {
  if (e.key === "Enter") sendMessage();
});

async function sendMessage() {
  const prompt = userPrompt.value.trim();
  if (!prompt) return;

  // Add user message
  addMessage(prompt, "user");
  userPrompt.value = "";

  try {
    const response = await fetch("http://127.0.0.1:8000/ai/voice-chat", {
      method: "POST",
      body: new URLSearchParams({ prompt }),
    });

    const data = await response.json();
    addMessage(data.response, "ai");
  } catch (err) {
    addMessage("Error: Could not get AI response.", "ai");
    console.error(err);
  }
}


// Audio recording and sending
async function toggleRecording() {
  if (!isRecording) {
    // Start recording
    try {
      const stream = await navigator.mediaDevices.getUserMedia({audio: true})
      mediaRecorder = new MediaRecorder(stream)
      audioChunks = []

      mediaRecorder.ondataavailable = e => {
        audioChunks.push(e.data)
      }

      mediaRecorder.onstop = async () =>{
        const audioBlob = new Blob(audioChunks, {type: 'audio/m4a'})
        console.log("Recorded audio blob:", audioBlob)
        console.log("Audio blob size (bytes): ", audioBlob.size)
        await sendAudioToAi(audioBlob)
      }

      mediaRecorder.start()
      isRecording = true
      recordBtn.textContent = '⏹️'
      recordBtn.classList.add('recording')
      addMessage("🎙️ Recording...", "system")
    } catch (error) {
      console.log("Microphone access denied.", error)
      addMessage("Error: Microphone access denied.", "system")
    }
  } else {
    // Stop recording
    mediaRecorder.stop()
    isRecording = false
    recordBtn.textContent = '🎙️'
    recordBtn.classList.remove('recording')
    addMessage("🛑 Recording stopped.", "system")
  }
}

async function sendAudioToAi(audioBlob){
  try {
    const formData = new FormData()
    formData.append('file', audioBlob, 'input.m4a')

    const resp = await fetch("http://127.0.0.1:8000/ai/voice-chat", {
      method: "POST",
      body: formData
    })

    // if response is audio file, play

    const contentType = resp.headers.get('content-type')
    if (contentType && contentType.includes('audio/wav')){
      const audioData = await resp.blob()
      const audioUrl = URL.createObjectURL(audioData)
      const audio = new Audio(audioUrl)

      addMessage("🤖 (Playing AI response...)", "ai")
      audio.play()

    }
  } catch (error) {
    console.log("Error sending audio to AI:", error)
    addMessage("Error: Could not get AI response.", "ai")
  }
}




function addMessage(message, sender) {
  const msgEl = document.createElement("div");
  msgEl.className = `chat-message ${sender}`;
  msgEl.textContent = message;
  chatWindow.appendChild(msgEl);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}
