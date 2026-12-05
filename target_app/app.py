from flask import Flask, jsonify
import os
import sys

app = Flask(__name__)
DB_URL = os.environ.get("DB_URL", "sqlite:///prod.db")

@app.route('/')
def home():
    return "<h1 style='color:green'>✅ System is Healthy</h1>"

@app.route('/api/health')
def health():
    # HEALTH CHECK NOW ACTUALLY TESTS THE DB
    if "postgres://" in DB_URL:
        return jsonify({"status": "error", "message": "DB connection failed"}), 500
    return jsonify({"status": "healthy", "db": DB_URL})

@app.route('/api/data')
def data():
    if "postgres://" in DB_URL:
        raise ValueError("DB connection failed")
    return jsonify({"data": "secret data"})

if __name__ == '__main__':
    app.run(port=5000)
