import streamlit as st
import streamlit.components.v1 as components
import json
import base64

st.set_page_config(page_title="Roulette", page_icon="🎰")
st.title("🎰 Meeting Roulette")
st.write("会議のファシリテータを決めましょう。")

# 参加人数スライダー
max_people = st.slider("参加人数", 2, 20, 8)

names = []
for i in range(max_people):
    name = st.text_input(f"{i+1}番")
    if name.strip():
        names.append(name)

# 音声ファイルをBase64化
def load_audio_base64(path):
    with open(path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

click_audio = load_audio_base64("click.wav")
drum_audio = load_audio_base64("drum.wav")
fanfare_audio = load_audio_base64("fanfare.wav")

if len(names) > 1:
    names_json = json.dumps(names)

    html = f"""
<html>
<head>
<style>
body {{
    background:#020617;
    color:white;
    text-align:center;
    font-family:sans-serif;
}}
.title {{
    font-size:40px;
    color:#22c55e;
    animation:neon 1.5s infinite alternate;
}}
@keyframes neon {{
    from{{text-shadow:0 0 10px #22c55e}}
    to{{text-shadow:0 0 30px #4ade80}}
}}
button {{
    font-size:22px;
    padding:12px 40px;
    background:#22c55e;
    border:none;
    border-radius:10px;
    cursor:pointer;
    box-shadow:0 0 20px #22c55e;
}}
#result {{
    font-size:32px;
    margin-top:30px;
    color:#facc15;
}}
canvas {{
    margin-top:20px;
}}
</style>
</head>

<body>
<div class="title">🎡 ROULETTE</div>
<canvas id="wheel" width="500" height="500"></canvas>
<br><br>
<button onclick="spin()">🎲 SPIN</button>
<div id="result"></div>

<!-- Base64埋め込み音声 -->
<audio id="click" src="data:audio/wav;base64,{click_audio}"></audio>
<audio id="drum" src="data:audio/wav;base64,{drum_audio}"></audio>
<audio id="fanfare" src="data:audio/wav;base64,{fanfare_audio}"></audio>

<script>
const names={names_json};
const canvas=document.getElementById("wheel");
const ctx=canvas.getContext("2d");
const radius=250;
const arc=2*Math.PI/names.length;
let rotation=0;
let lastTick=0;

// 音声再生関数
function playSound(id){{
    const a=document.getElementById(id);
    a.currentTime=0;
    a.play().catch(()=>{{}});
}}

function drawWheel(){{
    ctx.clearRect(0,0,500,500);
    for(let i=0;i<names.length;i++){{
        let angle=i*arc+rotation;
        ctx.beginPath();
        ctx.moveTo(radius,radius);
        ctx.arc(radius,radius,radius,angle,angle+arc);
        ctx.fillStyle=`hsl(${{i*360/names.length}},80%,50%)`;
        ctx.fill();
        ctx.save();
        ctx.translate(radius,radius);
        ctx.rotate(angle+arc/2);
        ctx.textAlign="right";
        ctx.fillStyle="white";
        ctx.font="18px sans-serif";
        ctx.fillText(names[i],radius-15,5);
        ctx.restore();
    }}
    // ポインタ
    ctx.beginPath();
    ctx.moveTo(radius-15,10);
    ctx.lineTo(radius+15,10);
    ctx.lineTo(radius,45);
    ctx.fillStyle="white";
    ctx.fill();
}}
drawWheel();

let spinning=false;
function spin(){{
    if(spinning) return;
    spinning=true;
    document.getElementById("result").innerHTML="";
    playSound("drum");

    let velocity=0.45+Math.random()*0.3;
    let friction=0.985;

    function animate(){{
        rotation+=velocity;
        velocity*=friction;
        drawWheel();

        let tick=Math.floor(rotation/arc);
        if(tick!=lastTick){{
            playSound("click");
            lastTick=tick;
        }}

        if(velocity>0.002){{
            requestAnimationFrame(animate);
        }} else {{
            let normalized=(2*Math.PI-(rotation%(2*Math.PI)))%(2*Math.PI);
            let index=Math.floor(normalized/arc)%names.length;
            let winner=names[index];
            playSound("fanfare");
            document.getElementById("result").innerHTML=
                "🎤 今日のファシリテータ<br><br><b>"+winner+"</b>";
            spinning=false;
        }}
    }}
    animate();
}}
</script>
</body>
</html>
"""

    components.html(html, height=760)
else:
    st.info("2人以上入力してください")
