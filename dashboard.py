from flask import Flask, jsonify, render_template_string
import requests, time

app = Flask(__name__)

EDGE = "http://127.0.0.1:5000/process"
CLOUD = "http://127.0.0.1:8000/process"

html = """
<!DOCTYPE html>
<html>
<head>
<title>STARK INDUSTRIES – JARVIS HUD V2 (MARK II)</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-doughnutlabel@3.0.0"></script>

<style>

/* --------------------------------------
   GLOBAL
-------------------------------------- */
body {
    margin: 0;
    background: radial-gradient(circle at center, #00111d 0%, #000000 85%);
    font-family: "Segoe UI", Arial;
    color: #dffcff;
    overflow-x: hidden;
}

/* --------------------------------------
   STARK INDUSTRIES LOGO
-------------------------------------- */
#stark-logo {
    position: fixed;
    top: 20px;
    left: 40px;
    font-size: 34px;
    letter-spacing: 4px;
    color: cyan;
    text-shadow: 0 0 25px cyan;
    font-weight: bold;
    z-index: 99999;
    opacity: 0.9;
}

/* --------------------------------------
   ARC REACTOR (MARK II)
-------------------------------------- */
.reactor-container {
    position: fixed;
    top: 50%;
    left: 50%;
    width: 260px;
    height: 260px;
    margin-left: -130px;
    margin-top: -130px;
    z-index: 0;
    opacity: 0.24;
}

.reactor-core {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: radial-gradient(circle,
        rgba(0,255,255,0.9) 0%,
        rgba(0,180,255,0.4) 40%,
        rgba(0,140,255,0.15) 70%,
        transparent 100%
    );
    animation: corePulse 3s ease-in-out infinite;
}

@keyframes corePulse {
    0%   { transform: scale(1); filter: blur(2px);}
    50%  { transform: scale(1.08); filter: blur(7px);}
    100% { transform: scale(1); filter: blur(2px);}
}

/* Outer Rings */
.reactor-ring {
    position: absolute;
    top: -30px;
    left: -30px;
    width: 320px;
    height: 320px;
    border-radius: 50%;
    border: 2px solid rgba(0,255,255,0.18);
    animation: spinRing 12s linear infinite;
}
.reactor-ring:nth-child(2) { border-color: rgba(0,180,255,0.18); animation-duration: 20s; }
.reactor-ring:nth-child(3) { border-color: rgba(0,255,200,0.18); animation-duration: 28s; }

@keyframes spinRing {
    from {transform: rotate(0deg);}
    to   {transform: rotate(360deg);}
}

/* --------------------------------------
   RADAR SWEEP
-------------------------------------- */
.radar {
    position: fixed;
    top: 50%;
    left: 50%;
    width: 900px;
    height: 900px;
    margin-left: -450px;
    margin-top: -450px;
    border-radius: 50%;
    overflow: hidden;
    z-index: -1;
    opacity: 0.12;
}

.radar-sweep {
    position: absolute;
    width: 100%;
    height: 100%;
    background: conic-gradient(rgba(0,255,255,0.35), transparent 40%);
    animation: sweep 5s linear infinite;
}

@keyframes sweep {
    from {transform: rotate(0deg);}
    to   {transform: rotate(360deg);}
}

/* --------------------------------------
   HOLOGRAM CUBES
-------------------------------------- */
.holo-cube {
    position: fixed;
    width: 45px;
    height: 45px;
    border: 2px solid rgba(0,255,255,0.45);
    transform-style: preserve-3d;
    animation: cubeRotate 7s infinite linear;
    opacity: 0.6;
}

@keyframes cubeRotate {
    0%   { transform: rotateX(0) rotateY(0); }
    100% { transform: rotateX(360deg) rotateY(360deg); }
}

/* --------------------------------------
   BUTTONS
-------------------------------------- */
button {
    background: rgba(0,255,255,0.15);
    border: 1px solid cyan;
    padding: 12px 30px;
    font-size: 16px;
    border-radius: 10px;
    cursor: pointer;
    color: cyan;
    margin: 5px;
    transition: 0.25s ease;
    position: relative;
    overflow: hidden;
}

button:hover {
    background: cyan;
    color: black;
    box-shadow: 0 0 20px cyan, 0 0 55px cyan;
    transform: scale(1.06);
}

button:after {
    content:"";
    position:absolute;
    top:0; left:-100%;
    width:100%; height:100%;
    background: rgba(255,255,255,0.2);
    transition:left 0.4s;
}
button:hover:after { left:100%; }

/* --------------------------------------
   CARDS + METRICS
-------------------------------------- */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(2,1fr);
    gap: 20px;
    width: 70%;
    margin: 50px auto;
}

.card {
    background: rgba(0, 80, 120, 0.18);
    border: 1px solid rgba(0,255,255,0.25);
    border-radius: 14px;
    padding: 20px;
    backdrop-filter: blur(12px);
    animation: fadeIn 1s ease;
    box-shadow: 0 0 30px rgba(0,255,255,0.15);
}

@keyframes fadeIn {
    from {opacity:0; transform: translateY(20px);}
    to   {opacity:1; transform: translateY(0);}
}

.card h3 {
    color: #88ffff;
    text-shadow: 0 0 12px cyan;
}
.card h2 {
    font-size: 42px;
    margin: 0;
    text-shadow: 0 0 15px cyan;
}

/* --------------------------------------
   ALERT BOX
-------------------------------------- */
.alert-box {
    display: none;
    background: rgba(255,60,60,0.28);
    padding: 12px;
    border: 1px solid red;
    border-radius: 10px;
    margin-top: 10px;
    animation: pulse 1s infinite alternate;
}
@keyframes pulse {
    from {transform:scale(1);}
    to   {transform:scale(1.05);}
}

/* --------------------------------------
   PROGRESS BAR
-------------------------------------- */
.progress-container {
    width: 100%;
    height: 14px;
    background: rgba(255,255,255,0.12);
    border-radius: 10px;
}

.progress-bar {
    height: 100%;
    width: 0%;
    background: cyan;
    border-radius: 10px;
    transition: width 0.4s ease;
}

</style>
</head>

<body>

<div id="stark-logo">STARK INDUSTRIES</div>

<!-- ARC REACTOR CENTER -->
<div class="reactor-container">
    <div class="reactor-core"></div>
    <div class="reactor-ring"></div>
    <div class="reactor-ring"></div>
    <div class="reactor-ring"></div>
</div>

<!-- RADAR -->
<div class="radar"><div class="radar-sweep"></div></div>

<!-- FLOATING HOLOGRAM CUBES -->
<script>
for (let i = 0; i < 12; i++) {
    let c = document.createElement("div");
    c.classList.add("holo-cube");
    c.style.left = (Math.random()*90) + "vw";
    c.style.top  = (Math.random()*80) + "vh";
    c.style.animationDuration = (4 + Math.random()*6) + "s";
    document.body.appendChild(c);
}
</script>

<h1 style="
    text-align:center;
    margin-top:120px;
    color:cyan;
    text-shadow:0 0 25px cyan;
">
    JARVIS REAL-TIME LATENCY HUD – MARK II
</h1>

<div style="text-align:center; margin-top:20px;">
    <button onclick="testBoth()">Test Once</button>
    <button onclick="startAutoTest()">Start Auto</button>
    <button onclick="stopAutoTest()">Stop Auto</button>
</div>

<!-- METRICS -->
<div class="metric-grid">

    <div class="card">
        <h3>Edge Latency</h3>
        <h2 id="edge">-- ms</h2>
    </div>

    <div class="card">
        <h3>Cloud Latency</h3>
        <h2 id="cloud">-- ms</h2>
    </div>

    <div class="card">
        <h3>Difference</h3>
        <h2 id="diff">-- ms</h2>
        <div id="alert" class="alert-box">⚠ CRITICAL LATENCY SPIKE DETECTED</div>
    </div>

    <div class="card">
        <h3>% Faster</h3>
        <div class="progress-container">
            <div id="progress" class="progress-bar"></div>
        </div>
        <p id="percentText" style="margin-top:8px;">--%</p>
    </div>

</div>

<!-- GAUGES -->
<div class="card" style="width:70%; margin:0 auto;">
    <h3>Latency Difference Gauge</h3>
    <canvas id="gauge1" height="220"></canvas>
</div>

<div class="card" style="width:70%; margin:25px auto;">
    <h3>Edge Stability Gauge</h3>
    <canvas id="gauge2" height="220"></canvas>
</div>

<div class="card" style="width:80%; margin:40px auto;">
    <h3>Latency Trend Graph</h3>
    <canvas id="chart" height="140"></canvas>
</div>

<!-- JS ENGINE -->
<script>

// Sound FX
const beep = new Audio("https://cdn.pixabay.com/download/audio/2021/08/04/audio_74ce91cce9.mp3?filename=ui-click-21156.mp3");
const alertBeep = new Audio("https://cdn.pixabay.com/download/audio/2022/03/15/audio_1eb4ba21c2.mp3?filename=warning-108388.mp3");

// JARVIS Voice
function jarvis(text){
    let u = new SpeechSynthesisUtterance(text);
    u.pitch = 0.75;
    u.rate  = 0.92;
    u.volume = 1;
    speechSynthesis.speak(u);
}

// Trend Chart
let labels = [];
let edgeData = [];
let cloudData = [];

const ctx = document.getElementById("chart");
const chart = new Chart(ctx,{
    type:"line",
    data:{
        labels:labels,
        datasets:[
            { label:"Edge", borderColor:"cyan", data:edgeData, borderWidth:2 },
            { label:"Cloud", borderColor:"red", data:cloudData, borderWidth:2 }
        ]
    },
    options:{
        plugins:{
            legend:{ labels:{color:"cyan"} }
        },
        scales:{
            x:{ ticks:{color:"cyan"} },
            y:{ ticks:{color:"cyan"} }
        }
    }
});

// Gauge Factory
function makeGauge(id,labelTxt){
    return new Chart(document.getElementById(id),{
        type:"doughnut",
        data:{
            datasets:[{
                data:[0,300],
                backgroundColor:["cyan","rgba(255,255,255,0.12)"],
                borderWidth:0
            }]
        },
        options:{
            cutout:"72%",
            plugins:{
                doughnutLabel:{
                    labels:[
                        {text:"0 ms",font:{size:22},color:"cyan"},
                        {text:labelTxt,font:{size:14},color:"#88ffff"}
                    ]
                }
            },
            animation:{ animateRotate:true, animateScale:true }
        }
    });
}

let gauge1 = makeGauge("gauge1","Difference");
let gauge2 = makeGauge("gauge2","Stability");

// Auto Loop
let loop = null;

function startAutoTest(){
    if(loop) return;
    beep.play();
    jarvis("Auto testing activated.");
    loop = setInterval(testBoth,1200);
}

function stopAutoTest(){
    beep.play();
    jarvis("Auto testing stopped.");
    clearInterval(loop);
    loop = null;
}

// MAIN TEST ENGINE
async function testBoth(){
    beep.play();

    // EDGE
    let e = await fetch("/edge");
    let edge = await e.json();

    // CLOUD
    let c = await fetch("/cloud");
    let cloud = await c.json();

    document.getElementById("edge").innerHTML = edge.latency + " ms";
    document.getElementById("cloud").innerHTML = cloud.latency + " ms";

    // DIFFERENCE
    let diff = cloud.latency - edge.latency;
    let absDiff = Math.abs(diff);
    document.getElementById("diff").innerHTML = absDiff.toFixed(2)+" ms";

    // ALERT
    if(absDiff >= 200){
        document.getElementById("alert").style.display="block";
        alertBeep.play();
        jarvis("Warning. Critical latency spike detected.");
    } else {
        document.getElementById("alert").style.display="none";
    }

    // PERCENT FASTER
    let percent = ((cloud.latency - edge.latency)/cloud.latency)*100;
    percent = Math.max(0,percent);
    document.getElementById("percentText").innerHTML = percent.toFixed(1)+"% faster";
    document.getElementById("progress").style.width = percent+"%";

    // GAUGE UPDATE
    gauge1.data.datasets[0].data = [absDiff,300-absDiff];
    gauge1.options.plugins.doughnutLabel.labels[0].text = absDiff.toFixed(1)+" ms";
    gauge1.update();

    let stability = Math.abs(edge.latency - (edge.latency*(0.85+Math.random()*0.3)));
    gauge2.data.datasets[0].data = [stability,300-stability];
    gauge2.options.plugins.doughnutLabel.labels[0].text = stability.toFixed(1)+" ms";
    gauge2.update();

    // CHART
    labels.push(labels.length+1);
    edgeData.push(edge.latency);
    cloudData.push(cloud.latency);
    chart.update();
}

</script>

</body>
</html>
"""

# FLASK ROUTES
@app.route("/")
def home():
    return render_template_string(html)

@app.route("/edge")
def edge_latency():
    s = time.time()
    requests.get(EDGE)
    return jsonify({"latency": round((time.time()-s)*1000,2)})

@app.route("/cloud")
def cloud_latency():
    s = time.time()
    requests.get(CLOUD)
    return jsonify({"latency": round((time.time()-s)*1000,2)})

app.run(port=7000)
