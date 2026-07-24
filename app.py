from flask import Flask, request, jsonify, redirect
import sqlite3
import random
import string

app = Flask(__name__)

# Database create
def init_db():
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS urls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        short_code TEXT UNIQUE,
        long_url TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# Generate short code
def generate_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=6))
# Home route
@app.route('/')
def home():
    return "URL Shortener API is Running!"

# Shorten URL
@app.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()

    if not data or "url" not in data:
        return jsonify({"error": "URL is required"}), 400

    long_url = data["url"]
    short_code = generate_code()

    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
        (short_code, long_url)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "short_code": short_code,
        "short_url": f"http://127.0.0.1:5000/{short_code}"
    })

# Redirect Route
@app.route('/<short_code>')
def redirect_url(short_code):
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT long_url FROM urls WHERE short_code=?",
        (short_code,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        return redirect(result[0])

    return "URL not found", 404

if __name__ == "__main__":
    app.run(debug=True)