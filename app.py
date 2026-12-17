import io
import pyotp
import qrcode
import qrcode.image.svg
from flask import Flask, request, render_template_string, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "super_secret_mfa_key_sadia"
users = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Flask MFA with Google Authenticator</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
        .card { background: #1e293b; padding: 25px; border-radius: 12px; width: 90%; max-width: 400px; box-shadow: 0 4px 15px rgba(0,0,0,0.4); text-align: center; }
        h2 { color: #38bdf8; margin-bottom: 15px; }
        input { width: 90%; padding: 10px; margin: 8px 0; border-radius: 6px; border: 1px solid #334155; background: #0f172a; color: white; font-size: 16px; }
        button { width: 95%; padding: 12px; background: #2563eb; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; margin-top: 10px; font-weight: bold; }
        .qr-box { background: white; padding: 15px; border-radius: 8px; display: inline-block; margin: 15px 0; }
        .secret { background: #0f172a; padding: 10px; border-radius: 6px; font-family: monospace; color: #4ade80; font-size: 15px; user-select: all; margin: 10px 0; }
        .msg { color: #f87171; margin: 10px 0; font-weight: bold; }
        .success { color: #4ade80; font-size: 18px; font-weight: bold; }
        a { color: #38bdf8; text-decoration: none; display: inline-block; margin-top: 15px; }
    </style>
</head>
<body>
    <div class="card">
        {% if page == 'register' %}
            <h2>Create Account (MFA)</h2>
            {% if error %}<p class="msg">{{ error }}</p>{% endif %}
            <form method="POST">
                <input type="text" name="username" placeholder="Enter Username" required>
                <input type="password" name="password" placeholder="Enter Password" required>
                <button type="submit">Register & Setup 2FA</button>
            </form>
            <a href="/login">Already have an account? Login</a>

        {% elif page == 'setup_mfa' %}
            <h2>Setup Google Authenticator</h2>
            <p>Copy ONLY the code below and paste into Google Authenticator:</p>
            <div class="qr-box">{{ qr_svg | safe }}</div>
            <div class="secret">{{ secret }}</div>
            {% if error %}<p class="msg">{{ error }}</p>{% endif %}
            <form method="POST" action="/verify_setup">
                <input type="text" name="otp" placeholder="Enter 6-digit code" maxlength="6" required>
                <button type="submit">Verify & Complete Setup</button>
            </form>

        {% elif page == 'login' %}
            <h2>Login</h2>
            {% if error %}<p class="msg">{{ error }}</p>{% endif %}
            <form method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Next: 2FA Verification</button>
            </form>
            <a href="/">Create new account</a>

        {% elif page == 'verify_login' %}
            <h2>Two-Factor Verification</h2>
            <p>Enter the 6-digit code from Google Authenticator:</p>
            {% if error %}<p class="msg">{{ error }}</p>{% endif %}
            <form method="POST">
                <input type="text" name="otp" placeholder="6-digit OTP" maxlength="6" required>
                <button type="submit">Verify & Login</button>
            </form>

        {% elif page == 'dashboard' %}
            <h2>Welcome, {{ user }}!</h2>
            <p class="success">✔ MFA Authentication Successful!</p>
            <p>Your account is protected with Time-based One-Time Password (TOTP).</p>
            <a href="/logout"><button style="background:#dc2626;">Logout</button></a>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        if username in users:
            return render_template_string(HTML_TEMPLATE, page="register", error="User already exists!")
        secret = pyotp.random_base32()
        session["temp_user"] = username
        session["temp_pass"] = password
        session["temp_secret"] = secret
        return redirect(url_for("setup_mfa"))
    return render_template_string(HTML_TEMPLATE, page="register")

@app.route("/setup_mfa")
def setup_mfa():
    username = session.get("temp_user")
    secret = session.get("temp_secret")
    if not username or not secret:
        return redirect(url_for("register"))
    uri = pyotp.totp.TOTP(secret).provisioning_uri(name=username, issuer_name="Sadia_MFA_App")
    factory = qrcode.image.svg.SvgPathImage
    img = qrcode.make(uri, image_factory=factory)
    stream = io.BytesIO()
    img.save(stream)
    qr_svg = stream.getvalue().decode("utf-8")
    return render_template_string(HTML_TEMPLATE, page="setup_mfa", qr_svg=qr_svg, secret=secret)

@app.route("/verify_setup", methods=["POST"])
def verify_setup():
    otp = request.form["otp"].strip().replace(" ", "")
    secret = session.get("temp_secret")
    username = session.get("temp_user")
    password = session.get("temp_pass")
    if not secret:
        return redirect(url_for("register"))
    totp = pyotp.TOTP(secret)
    if totp.verify(otp, valid_window=2):
        users[username] = {"password": password, "secret": secret}
        session["logged_in_user"] = username
        return redirect(url_for("dashboard"))
    uri = totp.provisioning_uri(name=username, issuer_name="Sadia_MFA_App")
    img = qrcode.make(uri, image_factory=qrcode.image.svg.SvgPathImage)
    stream = io.BytesIO()
    img.save(stream)
    return render_template_string(HTML_TEMPLATE, page="setup_mfa", qr_svg=stream.getvalue().decode("utf-8"), secret=secret, error="Wrong code! Check the latest key in Authenticator.")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        user = users.get(username)
        if not user or user["password"] != password:
            return render_template_string(HTML_TEMPLATE, page="login", error="Invalid username or password!")
        session["pending_user"] = username
        return redirect(url_for("verify_login"))
    return render_template_string(HTML_TEMPLATE, page="login")

@app.route("/verify_login", methods=["GET", "POST"])
def verify_login():
    username = session.get("pending_user")
    if not username:
        return redirect(url_for("login"))
    if request.method == "POST":
        otp = request.form["otp"].strip().replace(" ", "")
        secret = users[username]["secret"]
        if pyotp.TOTP(secret).verify(otp, valid_window=2):
            session["logged_in_user"] = username
            return redirect(url_for("dashboard"))
        return render_template_string(HTML_TEMPLATE, page="verify_login", error="Wrong 6-digit code!")
    return render_template_string(HTML_TEMPLATE, page="verify_login")

@app.route("/dashboard")
def dashboard():
    user = session.get("logged_in_user")
    if not user:
        return redirect(url_for("login"))
    return render_template_string(HTML_TEMPLATE, page="dashboard", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
