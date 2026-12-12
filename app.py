import os, random
import sqlite3
from flask import Flask, render_template, request, session, jsonify

app = Flask(__name__)
app.secret_key = "super_secret_key"
DB_PATH = "database/interview.db"

# --- Initialize DB ---
def init_db():
    if not os.path.exists("database"):
        os.makedirs("database")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS schedules(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER,
        interviewer_id INTEGER,
        date TEXT,
        time TEXT,
        status TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS interviews(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        answers TEXT,
        score REAL
    )""")
    conn.commit()
    conn.close()

init_db()

# --- Ensure default admin and candidate exist ---
def init_users():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # Admin
    cur.execute("SELECT id FROM users WHERE role='admin'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                    ("admin","dummy","admin"))
    # Candidate
    cur.execute("SELECT id FROM users WHERE username='candidate'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                    ("candidate","dummy","candidate"))
    conn.commit()
    conn.close()

init_users()

# --- Auto-login default candidate/admin for testing ---
@app.before_request
def auto_login():
    if "user_id" not in session:
        # Default candidate login
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id,role FROM users WHERE username='candidate'")
        user = cur.fetchone()
        session["user_id"] = user[0]
        session["role"] = user[1]
        conn.close()

# --- AI Evaluation ---
def evaluate_interview(answers):
    if not answers:
        return {"score":0, "sentiment":"Neutral", "confidence":0.0, "keywords_matched":0}
    words = answers.split()
    score = min(len(words)*2, 100)
    sentiment = random.choice(["Positive","Neutral","Negative"])
    confidence = round(random.uniform(60,100),2)
    keywords_matched = min(len([w for w in words if w.lower() in ["team","leadership","problem","skill"]]),5)
    return {"score":score, "sentiment":sentiment, "confidence":confidence, "keywords_matched":keywords_matched}

# --- Routes ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/switch_role")
def switch_role():
    role = request.args.get("role")
    if role in ["candidate","admin"]:
        session["role"] = role
        return jsonify({"success":True,"role":role})
    return jsonify({"error":"Invalid role"})

@app.route("/schedule_interview", methods=["POST"])
def schedule_interview():
    candidate_id = session.get("user_id")
    interviewer_id = request.form.get("interviewer_id")
    date = request.form.get("date")
    time = request.form.get("time")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO schedules (candidate_id,interviewer_id,date,time,status) VALUES (?,?,?,?,?)",
                (candidate_id,interviewer_id,date,time,"Pending"))
    conn.commit()
    conn.close()
    return jsonify({"success":True})

@app.route("/submit_interview", methods=["POST"])
def submit_interview():
    user_id = session.get("user_id")
    answers = request.form.get("answers","")
    video_file = request.files.get("video")
    if video_file:
        if not os.path.exists("videos"):
            os.makedirs("videos")
        video_path = f"videos/user_{user_id}_{random.randint(1000,9999)}.webm"
        video_file.save(video_path)
    evaluation = evaluate_interview(answers)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO interviews (user_id,answers,score) VALUES (?,?,?)",
                (user_id,answers,evaluation["score"]))
    conn.commit()
    conn.close()
    return jsonify(evaluation)

@app.route("/admin_data")
def admin_data():
    if session.get("role") != "admin":
        return jsonify({"error":"Unauthorized"}), 403
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id,username,role FROM users")
    users = cur.fetchall()
    cur.execute("SELECT * FROM schedules")
    schedules = cur.fetchall()
    cur.execute("SELECT * FROM interviews")
    interviews = cur.fetchall()
    conn.close()
    return jsonify({"users":users,"schedules":schedules,"interviews":interviews})

if __name__=="__main__":
    app.run(debug=True)