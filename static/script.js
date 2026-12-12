let currentStream;
let mediaRecorder;
let recordedChunks = [];

const questions = [
    "Tell us about yourself.",
    "Describe a challenging problem you solved.",
    "What is your leadership experience?",
    "How do you handle teamwork conflicts?"
];
document.getElementById("questionsList").innerHTML = questions.map(q=>`<li>${q}</li>`).join("");

function showSection(sectionId){
    const sections = ['home','interview','schedule','report','admin'];
    sections.forEach(id =>
        document.getElementById(id).style.display = (id===sectionId) ? 'block' : 'none'
    );
}

// --- Role switching ---
function switchRole(role){
    fetch("/switch_role?role="+role)
    .then(res=>res.json())
    .then(data=>alert("Role switched to "+data.role));
}

// --- Video Recording ---
const video = document.getElementById("video");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const answersField = document.getElementById("answers");

startBtn.onclick = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({video:true,audio:true});
    currentStream = stream;
    video.srcObject = stream;
    mediaRecorder = new MediaRecorder(stream);
    recordedChunks = [];
    mediaRecorder.ondataavailable = e => { if(e.data.size>0) recordedChunks.push(e.data); }
    mediaRecorder.onstop = sendVideo;
    mediaRecorder.start();
    startBtn.disabled = true;
    stopBtn.disabled = false;
}

stopBtn.onclick = () => {
    mediaRecorder.stop();
    currentStream.getTracks().forEach(track=>track.stop());
    startBtn.disabled = false;
    stopBtn.disabled = true;
}

function sendVideo(){
    const blob = new Blob(recordedChunks,{type:"video/webm"});
    const formData = new FormData();
    formData.append("video", blob);
    formData.append("answers", answersField.value);

    fetch("/submit_interview",{method:"POST",body:formData})
    .then(res=>res.json())
    .then(data=>{
        document.getElementById("reportContent").innerHTML = `
            <h3>AI Evaluation Report</h3>
            <p><strong>Score:</strong> ${data.score}</p>
            <p><strong>Sentiment:</strong> ${data.sentiment}</p>
            <p><strong>Confidence:</strong> ${data.confidence}%</p>
            <p><strong>Keywords Matched:</strong> ${data.keywords_matched}</p>
        `;
        showSection('report');
        answersField.value="";
    });
}

// --- Submit Text Only Answers ---
document.getElementById("submitTextBtn").onclick = () => {
    const answers = answersField.value;
    if(!answers){ alert("Please write your answers!"); return; }

    const formData = new FormData();
    formData.append("answers", answers);

    fetch("/submit_interview",{method:"POST",body:formData})
    .then(res=>res.json())
    .then(data=>{
        document.getElementById("reportContent").innerHTML = `
            <h3>AI Evaluation Report</h3>
            <p><strong>Score:</strong> ${data.score}</p>
            <p><strong>Sentiment:</strong> ${data.sentiment}</p>
            <p><strong>Confidence:</strong> ${data.confidence}%</p>
            <p><strong>Keywords Matched:</strong> ${data.keywords_matched}</p>
        `;
        showSection('report');
        answersField.value="";
    });
}

// --- Schedule Form ---
document.getElementById("scheduleForm").addEventListener("submit", e=>{
    e.preventDefault();
    const form = e.target;
    fetch("/schedule_interview",{method:"POST",body:new URLSearchParams(new FormData(form))})
    .then(()=>alert("Slot booked!"));
});

// --- Admin Data ---
function loadAdminData(){
    fetch("/admin_data")
    .then(res=>res.json())
    .then(data=>{
        // Users table
        const usersBody = document.querySelector("#usersTable tbody");
        usersBody.innerHTML = data.users.map(u=>`<tr>
            <td>${u[0]}</td><td>${u[1]}</td><td>${u[2]}</td>
        </tr>`).join("");

        // Interviews table
        const interviewsBody = document.querySelector("#interviewsTable tbody");
        interviewsBody.innerHTML = data.interviews.map(i=>`<tr>
            <td>${i[0]}</td><td>${i[1]}</td><td>${i[2]}</td><td>${i[3]}</td>
        </tr>`).join("");

        // Schedules table
        const schedulesBody = document.querySelector("#schedulesTable tbody");
        schedulesBody.innerHTML = data.schedules.map(s=>`<tr>
            <td>${s[0]}</td><td>${s[1]}</td><td>${s[2]}</td>
            <td>${s[3]}</td><td>${s[4]}</td><td>${s[5]}</td>
        </tr>`).join("");
    });
}