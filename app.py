import os
import secrets
from functools import wraps
from flask import Flask, jsonify, redirect, render_template, render_template_string, request, session

from database import get_love_message, init_db, update_love_message

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = secrets.token_hex(32)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "hiyashruti2026")
INITIALIZED = False


@app.before_request
def initialize():
    global INITIALIZED
    if not INITIALIZED:
        init_db()
        INITIALIZED = True


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_authenticated"):
            return redirect("/admin-login")
        return f(*args, **kwargs)
    return decorated_function


@app.route("/")
def index():
    love_message = get_love_message()
    return render_template("index.html", love_message=love_message)


@app.route("/api/love-message")
def api_get_love_message():
    message = get_love_message()
    return jsonify({"message": message})


@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session["admin_authenticated"] = True
            return redirect("/admin")
        else:
            return render_template_string(LOGIN_PAGE_FAILED)

    return render_template_string(LOGIN_PAGE)


LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Lato', sans-serif;
            background: linear-gradient(135deg, #0a1628 0%, #1a365d 50%, #0a1628 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        .login-card {
            background: rgba(26, 54, 93, 0.6);
            backdrop-filter: blur(30px);
            -webkit-backdrop-filter: blur(30px);
            border: 1px solid rgba(96, 165, 250, 0.2);
            border-radius: 32px;
            padding: 3.5rem;
            width: 100%;
            max-width: 420px;
            box-shadow:
                0 25px 80px rgba(0, 0, 0, 0.5),
                0 0 100px rgba(96, 165, 250, 0.1),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
            animation: fadeIn 0.8s ease-out;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: scale(0.9) translateY(20px); }
            to { opacity: 1; transform: scale(1) translateY(0); }
        }
        h1 {
            font-family: 'Playfair Display', serif;
            color: #60a5fa;
            text-align: center;
            margin-bottom: 0.5rem;
            font-size: 2rem;
            font-weight: 600;
        }
        .subtitle {
            color: #94a3b8;
            text-align: center;
            margin-bottom: 2.5rem;
            font-size: 0.95rem;
        }
        label {
            color: #bfdbfe;
            display: block;
            margin-bottom: 0.75rem;
            font-size: 0.85rem;
            letter-spacing: 1px;
            text-transform: uppercase;
        }
        input[type="password"] {
            width: 100%;
            padding: 1.2rem 1.5rem;
            border: 2px solid rgba(96, 165, 250, 0.3);
            border-radius: 16px;
            background: rgba(10, 22, 40, 0.6);
            color: #fff;
            font-size: 1rem;
            font-family: 'Lato', sans-serif;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        input[type="password"]:focus {
            outline: none;
            border-color: #60a5fa;
            box-shadow: 0 0 30px rgba(96, 165, 250, 0.3), 0 0 60px rgba(96, 165, 250, 0.1);
        }
        button {
            width: 100%;
            padding: 1.2rem;
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            border: none;
            border-radius: 16px;
            color: white;
            font-size: 1rem;
            font-weight: 600;
            font-family: 'Lato', sans-serif;
            cursor: pointer;
            margin-top: 1.5rem;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 10px 40px rgba(37, 99, 235, 0.4);
        }
        button:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 50px rgba(37, 99, 235, 0.5);
        }
        .back-link {
            display: block;
            text-align: center;
            margin-top: 2rem;
            color: #60a5fa;
            text-decoration: none;
            font-size: 0.9rem;
            transition: all 0.3s ease;
        }
        .back-link:hover { color: #93c5fd; text-decoration: underline; }
        .icon { font-size: 3rem; display: block; text-align: center; margin-bottom: 1.5rem; }
    </style>
</head>
<body>
    <div class="login-card">
        <span class="icon">💙</span>
        <h1>Admin Access</h1>
        <p class="subtitle">Enter your secret password</p>
        <form method="POST">
            <label for="password">Password</label>
            <input type="password" id="password" name="password" required autofocus>
            <button type="submit">Enter</button>
        </form>
        <a href="/" class="back-link">← Back to Main Page</a>
    </div>
</body>
</html>
"""

LOGIN_PAGE_FAILED = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login Failed</title>
    <meta http-equiv="refresh" content="2;url=/admin-login">
    <style>
        body {
            background: linear-gradient(135deg, #0a1628 0%, #1a365d 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            margin: 0;
            font-family: 'Lato', sans-serif;
        }
        .error { color: #f87171; font-size: 1.5rem; text-align: center; }
    </style>
</head>
<body>
    <div class="error">Incorrect password. Redirecting...</div>
</body>
</html>
"""


@app.route("/admin")
@admin_required
def admin():
    current_message = get_love_message()
    return render_template_string(ADMIN_PAGE, message=current_message)


ADMIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Panel</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        :root {
            --navy-deep: #0a1628;
            --navy: #1a365d;
            --royal-blue: #2563eb;
            --sky-blue: #60a5fa;
            --light-blue: #bfdbfe;
        }
        body {
            font-family: 'Lato', sans-serif;
            background: linear-gradient(135deg, var(--navy-deep) 0%, var(--navy) 50%, var(--navy-deep) 100%);
            min-height: 100vh;
            padding: 2rem;
            color: #fff;
        }
        .admin-container { max-width: 900px; margin: 0 auto; }
        h1 {
            font-family: 'Playfair Display', serif;
            color: var(--sky-blue);
            text-align: center;
            margin-bottom: 0.5rem;
            font-size: 2.2rem;
        }
        .subtitle { color: #94a3b8; text-align: center; margin-bottom: 2rem; }
        .nav-links {
            display: flex;
            justify-content: center;
            gap: 2rem;
            margin-bottom: 2.5rem;
        }
        .nav-links a {
            color: var(--sky-blue);
            text-decoration: none;
            padding: 0.6rem 1.5rem;
            border-radius: 12px;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }
        .nav-links a:hover { background: rgba(96, 165, 250, 0.15); }
        .card {
            background: rgba(26, 54, 93, 0.6);
            backdrop-filter: blur(30px);
            -webkit-backdrop-filter: blur(30px);
            border: 1px solid rgba(96, 165, 250, 0.2);
            border-radius: 24px;
            padding: 2.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        }
        h2 {
            font-family: 'Playfair Display', serif;
            color: var(--light-blue);
            margin-bottom: 1.5rem;
            font-size: 1.3rem;
        }
        label {
            color: #bfdbfe;
            display: block;
            margin-bottom: 0.75rem;
            font-size: 0.85rem;
            letter-spacing: 1px;
            text-transform: uppercase;
        }
        textarea {
            width: 100%;
            padding: 1.5rem;
            border: 2px solid rgba(96, 165, 250, 0.3);
            border-radius: 16px;
            background: rgba(10, 22, 40, 0.6);
            color: #fff;
            font-size: 1rem;
            min-height: 200px;
            resize: vertical;
            font-family: 'Lato', sans-serif;
            line-height: 1.7;
            transition: all 0.4s ease;
        }
        textarea:focus {
            outline: none;
            border-color: var(--sky-blue);
            box-shadow: 0 0 30px rgba(96, 165, 250, 0.3);
        }
        .btn-container { display: flex; gap: 1rem; margin-top: 1.5rem; }
        button, .btn {
            flex: 1;
            padding: 1rem 1.5rem;
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            border: none;
            border-radius: 12px;
            color: white;
            font-size: 1rem;
            font-weight: 600;
            font-family: 'Lato', sans-serif;
            cursor: pointer;
            transition: all 0.4s ease;
            text-align: center;
            text-decoration: none;
            box-shadow: 0 10px 30px rgba(37, 99, 235, 0.3);
        }
        button:hover, .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 15px 40px rgba(37, 99, 235, 0.4);
        }
        .btn-secondary {
            background: rgba(96, 165, 250, 0.15);
            border: 1px solid rgba(96, 165, 250, 0.4);
        }
        .exam-list { list-style: none; color: var(--light-blue); }
        .exam-list li {
            padding: 0.8rem 0;
            border-bottom: 1px solid rgba(96, 165, 250, 0.1);
            font-size: 0.95rem;
        }
        .exam-list li:last-child { border-bottom: none; }
        .saved-msg {
            background: rgba(34, 197, 94, 0.15);
            border: 1px solid rgba(34, 197, 94, 0.4);
            color: #4ade80;
            padding: 1rem;
            border-radius: 12px;
            text-align: center;
            margin-top: 1rem;
            display: none;
        }
    </style>
</head>
<body>
    <div class="admin-container">
        <nav class="nav-links">
            <a href="/">View Site</a>
            <a href="/logout">Logout</a>
        </nav>

        <h1>✧ Admin Panel ✧</h1>
        <p class="subtitle">Update the love letter for Hiyashruti</p>

        <div class="card">
            <h2>♥ Love Letter Content</h2>
            <form id="loveForm" method="POST" action="/update-message">
                <label for="message">This message displays on the Love Letter page:</label>
                <textarea id="message" name="message">{{ message }}</textarea>
                <div class="btn-container">
                    <button type="submit">Save Changes</button>
                    <a href="/" class="btn btn-secondary">Preview Site</a>
                </div>
            </form>
            <div class="saved-msg" id="savedMsg">♥ Changes saved successfully!</div>
        </div>

        <div class="card">
            <h2>📅 Exam Schedule Reference</h2>
            <ul class="exam-list">
                <li><strong>26 May 2026</strong> — English Literature: Legal Writing, Legal Terms & Maxims</li>
                <li><strong>04 Jun 2026</strong> — Jurisprudence</li>
                <li><strong>08 Jun 2026</strong> — Constitutional Law-II</li>
                <li><strong>11 Jun 2026</strong> — Comparative Constitution / Women & Criminal Law / Direct Tax</li>
                <li><strong>16 Jun 2026</strong> — Management Accounting</li>
                <li><strong>18 Jun 2026</strong> — Political Science-IV / History-IV / Sociology-IV / Economics-IV</li>
            </ul>
        </div>
    </div>

    <script>
        // Show save confirmation
        const params = new URLSearchParams(window.location.search);
        if (params.get('saved') === 'true') {
            document.getElementById('savedMsg').style.display = 'block';
            setTimeout(() => {
                document.getElementById('savedMsg').style.display = 'none';
                window.history.replaceState({}, '', '/admin');
            }, 3000);
        }
    </script>
</body>
</html>
"""


@app.route("/update-message", methods=["POST"])
@admin_required
def handle_update_message():
    new_message = request.form.get("message", "").strip()
    if new_message:
        update_love_message(new_message)
    return redirect("/admin?saved=true")


@app.route("/logout")
def logout():
    session.pop("admin_authenticated", None)
    return redirect("/")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)