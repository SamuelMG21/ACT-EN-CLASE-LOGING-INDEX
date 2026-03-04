from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import check_password_hash
import socket

APP_USER = "SamuelMG"       # Ejemplo: diana
APP_PW_HASH = APP_USER = "SamuelMG"

APP_PW_HASH = "scrypt:32768:8:1$4CE8UJmU855mqyJz$ed3555428f6bd058c3b2b0d642f32d03dd3227f604cbdb52b4a86484d48a0a9bcffd75ba34e14a9dea680c6547457abcda5f4da09e41018537bd1f69083883b0"     # Ejemplo: "scrypt:32768:8:1$...$..."
SECRET_KEY = "a6Vcdisx9P"  # clave larga y aleatoria

TCP_HOST = "127.0.0.1"
TCP_PORT = 5001  # coincide con servidor_tcp2.py

app = Flask(__name__, template_folder="templates2", static_folder="static2", static_url_path="/static")
app.secret_key = SECRET_KEY

def is_logged_in():
    return session.get("logged_in") is True

def send_cmd(cmd: str) -> str:
    with socket.create_connection((TCP_HOST, TCP_PORT), timeout=3) as s:
        s.sendall((cmd + "\n").encode("utf-8"))
        data = b""
        while b"\n" not in data:
            chunk = s.recv(1024)
            if not chunk:
                break
            data += chunk
        return data.decode("utf-8", errors="ignore").strip()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username", "").strip()
        pw = request.form.get("password", "")
        if user == APP_USER and check_password_hash(APP_PW_HASH, pw):
            session["logged_in"] = True
            return redirect(url_for("index"))
        return render_template("login.html", error="Usuario o contraseña incorrectos")
    return render_template("login.html", error=None)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
def index():
    if not is_logged_in():
        return redirect(url_for("login"))
    return render_template("index.html")

@app.post("/set_led")
def set_led():
    if not is_logged_in():
        return jsonify({"ok": False, "error": "No autorizado"}), 401

    data = request.get_json(silent=True) or {}
    led = int(data.get("led", 0))
    value = int(data.get("value", 0))

    if led not in (1, 2, 3, 4):
        return jsonify({"ok": False, "error": "Usa led=1..4"}), 400

    if value < 0: value = 0
    if value > 255: value = 255

    cmd = f"LED{led}:{value}"
    resp = send_cmd(cmd)

    return jsonify({"ok": resp.startswith("OK"), "cmd": cmd, "resp": resp})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
