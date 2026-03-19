import os
import sqlite3
import hashlib
import pickle
import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

# 1. SQL Injection
@app.route("/user")
def get_user():
    conn = sqlite3.connect("app.db")
    user_id = request.args.get("id")
    query = "SELECT * FROM users WHERE id = '" + user_id + "'"
    result = conn.execute(query).fetchall()
    return jsonify(result)

# 2. OS Command Injection
@app.route("/ping")
def ping():
    host = request.args.get("host")
    result = os.popen("ping -c 1 " + host).read()
    return result

# 3. Path Traversal
@app.route("/file")
def read_file():
    filename = request.args.get("name")
    with open("/var/data/" + filename, "r") as f:
        return f.read()

# 4. Hardcoded Secrets
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
API_TOKEN = "ghp_abc123def456ghi789jkl012mno345pqr678"
DB_PASSWORD = "password123"

# 5. Weak Cryptography (MD5)
def hash_password(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()

# 6. Cross-Site Scripting (XSS)
@app.route("/search")
def search():
    q = request.args.get("q")
    return "<h1>Results for: " + q + "</h1>"

# 7. Insecure Deserialization
@app.route("/data", methods=["POST"])
def load_data():
    data = request.get_data()
    obj = pickle.loads(data)
    return jsonify(str(obj))

# 8. Subprocess Shell Injection
@app.route("/run")
def run_command():
    cmd = request.args.get("cmd")
    result = subprocess.call(cmd, shell=True)
    return str(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
