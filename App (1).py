import os, random, sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify
app = Flask(__name__)
app.secret_key = os.urandom(24)
DB = "/home/sadiaakter26/mfa_users.db"
c = sqlite3.connect(DB)
c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, email TEXT, login_time TEXT)")
c.commit(); c.close()
HTML = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="manifest" href="/manifest.json"><title>ShieldAuth</title><style>*{box-sizing:border-box;font-family:sans-serif}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0f172a;color:#fff;padding:16px}.card{background:#1e293b;border:1px solid #334155;border-radius:18px;padding:24px;width:100%;max-width:380px}h2{margin:0 0 8px;text-align:center;color:#38bdf8}p{margin:0 0 18px;font-size:13px;text-align:center;color:#94a3b8}input{width:100%;padding:12px;margin-bottom:12px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff}button{width:100%;padding:12px;border:none;border-radius:8px;background:#0284c7;color:#fff;font-weight:700;cursor:pointer}.link{display:block;text-align:center;margin-top:14px;color:#38bdf8;text-decoration:none;font-size:13px}.box{background:#0284c722;border:1px dashed #38bdf8;padding:10px;border-radius:8px;text-align:center;margin-bottom:12px;color:#7dd3fc}.err{background:#ef444433;border:1px solid #ef4444;padding:8px;border-radius:8px;text-align:center;margin-bottom:12px;font-size:13px;color:#fca5a5}</style></head><body><div class="card">{{c|safe}}</div></body></html>"""
@app.route("/manifest.json")
def mf(): return jsonify({"name":"ShieldAuth MFA","short_name":"ShieldAuth","start_url":"/","display":"standalone","background_color":"#0f172a","theme_color":"#0f172a","icons":[{"src":"https://flaticon.com","sizes":"512x512","type":"image/png"}]})
@app.route("/", methods=["GET","POST"])
def login():
    e = ""
    if request.method == "POST":
        em, pw = request.form["email"].strip(), request.form["password"]
        u = sqlite3.connect(DB).execute("SELECT name,password FROM users WHERE email=?", (em,)).fetchone()
        if u and u[1] == pw:
            session["te"], session["tn"], session["otp"] = em, u[0], str(random.randint(100000,999999))
            return redirect("/verify")
        e = "<div class='err'>Invalid Email or Password!</div>"
    return render_template_string(HTML, c=f"<h2>ShieldAuth MFA</h2><p>Zero-App Verification</p>{e}<form method='POST'><input name='email' type='email' placeholder='Email' required><input name='password' type='password' placeholder='Password' required><button>Get Verification Code</button></form><a class='link' href='/reg'>Create an Account</a>")

@app.route("/reg", methods=["GET","POST"])
def reg():
    e = ""
    if request.method == "POST":
        try:
            conn = sqlite3.connect(DB)
            conn.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)", (request.form["name"], request.form["email"].strip(), request.form["password"]))
            conn.commit(); conn.close()
            return redirect("/")
        except: e = "<div class='err'>Email already registered!</div>"
    return render_template_string(HTML, c=f"<h2>Create Account</h2><p>Zero-App 2FA Setup</p>{e}<form method='POST'><input name='name' placeholder='Full Name' required><input name='email' type='email' placeholder='Email' required><input name='password' type='password' placeholder='Password' required><button>Register</button></form><a class='link' href='/'>Back to Login</a>")

@app.route("/verify", methods=["GET","POST"])
def verify():
    if "te" not in session: return redirect("/")
    e = ""
    if request.method == "POST":
        if request.form["otp"].strip() == session.get("otp"):
            session["ue"], session["un"] = session["te"], session["tn"]
            conn = sqlite3.connect(DB)
            conn.execute("INSERT INTO logs (email,login_time) VALUES (?,?)", (session["ue"], datetime.now().strftime("%d %b %Y, %I:%M %p")))
            conn.commit(); conn.close()
            return redirect("/dash")
        e = "<div class='err'>Wrong Code!</div>"
    return render_template_string(HTML, c=f"<h2>Verify Code</h2><div class='box'>Your 6-Digit Code: <b>{session['otp']}</b></div>{e}<form method='POST'><input name='otp' placeholder='Enter 6-digit code' maxlength='6' required><button>Verify & Login</button></form><a class='link' href='/'>Cancel</a>")

@app.route("/dash")
def dash():
    if "ue" not in session: return redirect("/")
    logs = sqlite3.connect(DB).execute("SELECT login_time FROM logs WHERE email=? ORDER BY id DESC LIMIT 4", (session["ue"],)).fetchall()
    lh = "".join([f"<p style='text-align:left;margin:6px 0'>🕒 {l[0]}</p>" for l in logs])
    return render_template_string(HTML, c=f"<h2>Welcome, {session['un']}!</h2><p>✓ 2FA Verified • Security Score: 100/100</p><div class='box' style='text-align:left'><b>Recent Logins:</b>{lh}</div><a class='link' href='/out' style='color:#f87171'>Logout</a>")

@app.route("/out")
def out(): session.clear(); return redirect("/")
