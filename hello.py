import streamlit as st
import streamlit.components.v1 as components
import pyttsx3
import requests
import base64
import os

st.set_page_config(page_title="Project AURA - 3D Digital Human", layout="centered")
st.title("Project AURA - 3D Digital Human")

st.sidebar.header("AURA Settings")
avatar_choice = st.sidebar.selectbox(
    "Choose Avatar:", 
    ["Realistic 3D Girl (Local File)", "3D Cyber AI Avatar"]
)
voice_choice = st.sidebar.selectbox("Select Voice:", ["Female (Zira)", "Male (David)"])
voice_rate = st.sidebar.slider("Voice Speed:", min_value=120, max_value=220, value=165)

def speak(text, voice_type, rate):
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        if "Female" in voice_type and len(voices) > 1:
            engine.setProperty('voice', voices[1].id)
        elif len(voices) > 0:
            engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', rate)
        engine.say(text)
        engine.runAndWait()
    except Exception:
        pass

def ask_ollama(prompt, model_name="llama3.2"):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model_name,
                "prompt": prompt,
                "stream": False
            }
        )
        if response.status_code == 200:
            return response.json().get("response", "Sorry, I couldn't understand.")
        else:
            return f"Ollama Error: Status {response.status_code}"
    except Exception:
        return "Error: Ollama is not running. Please start Ollama first."

# पहले वाला 3D Cyber AI Avatar (हमेशा चलने वाला बैकअप)
cyber_avatar_html = """
<div style="width: 100%; height: 420px; background: radial-gradient(circle, #2b3252 0%, #141726 100%); border-radius: 14px; display: flex; justify-content: center; align-items: center; overflow: hidden;">
  <canvas id="auraCanvas" width="600" height="420"></canvas>
</div>
<script>
  const canvas = document.getElementById('auraCanvas');
  const ctx = canvas.getContext('2d');
  let t = 0;

  const ringPoints = [];
  for (let i = 0; i < 60; i++) {
    let angle = (i / 60) * Math.PI * 2;
    ringPoints.push({ x: Math.cos(angle) * 110, y: 0, z: Math.sin(angle) * 110 });
  }

  const headPoints = [];
  for (let lat = -Math.PI / 2; lat <= Math.PI / 2; lat += 0.25) {
    for (let lon = 0; lon < Math.PI * 2; lon += 0.25) {
      headPoints.push({
        x: Math.cos(lat) * Math.cos(lon) * 65,
        y: Math.sin(lat) * 65 - 20,
        z: Math.cos(lat) * Math.sin(lon) * 65
      });
    }
  }

  function project(p, rotY, bobY) {
    let x1 = p.x * Math.cos(rotY) - p.z * Math.sin(rotY);
    let z1 = p.x * Math.sin(rotY) + p.z * Math.cos(rotY);
    let y1 = p.y + bobY;
    let scale = 350 / (350 + z1);
    return {
      x: canvas.width / 2 + x1 * scale,
      y: canvas.height / 2 + y1 * scale,
      scale: scale,
      z: z1
    };
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    t += 0.03;
    let rotY = Math.sin(t * 0.7) * 0.5;
    let bobY = Math.sin(t * 2) * 8;

    ringPoints.forEach((p, idx) => {
      let angle = t * 1.5 + (idx / ringPoints.length) * Math.PI * 2;
      let rp = { x: Math.cos(angle) * 115, y: 15, z: Math.sin(angle) * 115 };
      let proj = project(rp, 0, bobY);
      ctx.fillStyle = `rgba(0, 242, 254, ${proj.scale * 0.8})`;
      ctx.beginPath();
      ctx.arc(proj.x, proj.y, 2.5 * proj.scale, 0, Math.PI * 2);
      ctx.fill();
    });

    headPoints.forEach(p => {
      let proj = project(p, rotY, bobY);
      ctx.fillStyle = proj.z < 0 ? 'rgba(58, 134, 255, 0.9)' : 'rgba(58, 134, 255, 0.25)';
      ctx.beginPath();
      ctx.arc(proj.x, proj.y, 2 * proj.scale, 0, Math.PI * 2);
      ctx.fill();
    });

    const eyes = [
      { x: -24, y: -25, z: -58 },
      { x: 24, y: -25, z: -58 }
    ];
    eyes.forEach(e => {
      let proj = project(e, rotY, bobY);
      ctx.shadowBlur = 15;
      ctx.shadowColor = '#00f2fe';
      ctx.fillStyle = '#00f2fe';
      ctx.beginPath();
      ctx.arc(proj.x, proj.y, 7 * proj.scale, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
    });

    for (let x = -75; x <= 75; x += 12) {
      let sp = { x: x, y: 75 + Math.abs(x) * 0.2, z: -10 };
      let proj = project(sp, rotY, bobY);
      ctx.fillStyle = 'rgba(0, 242, 254, 0.7)';
      ctx.beginPath();
      ctx.arc(proj.x, proj.y, 3 * proj.scale, 0, Math.PI * 2);
      ctx.fill();
    }

    requestAnimationFrame(draw);
  }
  draw();
</script>
"""

if avatar_choice == "Realistic 3D Girl (Local File)":
    if os.path.exists("girl.glb"):
        with open("girl.glb", "rb") as f:
            glb_b64 = base64.b64encode(f.read()).decode()
        
        local_girl_html = f"""
        <script type="module" src="https://googleapis.com"></script>
        <model-viewer 
            src="data:model/gltf-binary;base64,{glb_b64}" 
            alt="Realistic 3D Girl"
            auto-rotate 
            camera-controls 
            autoplay
            camera-orbit="0deg 85deg 1.4m"
            camera-target="0m 1.45m 0m"
            style="width: 100%; height: 420px; background: radial-gradient(circle, #2c2541 0%, #110e1b 100%); border-radius: 14px;">
        </model-viewer>
        """
        components.html(local_girl_html, height=440)
    else:
        st.warning("⚠️ 'project_aura' फोल्डर में 'girl.glb' फाइल नहीं मिली! कृपया कोई भी 3D मॉडल डाउनलोड करके उसका नाम 'girl.glb' रखें और इसी फोल्डर में सेव करें।")
        components.html(cyber_avatar_html, height=420)
else:
    components.html(cyber_avatar_html, height=420)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Talk to AURA...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):
        reply = ask_ollama(question, model_name="llama3.2")
    
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)
    
    speak(reply, voice_choice, voice_rate)