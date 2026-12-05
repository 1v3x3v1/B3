from flask import Flask, jsonify
import os
import sys
import logging

app = Flask(__name__)
DB_URL = os.environ.get("DB_URL", "sqlite:///prod.db")

# Set up real logging to a file
logging.basicConfig(filename='app_errors.log', level=logging.ERROR, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

@app.route('/')
def home():
    return "<h1 style='color:green'>✅ System is Healthy</h1>"

@app.route('/api/health')
def health():
    if "postgres://" in DB_URL:
        error_msg = f"CRITICAL: Cannot connect to DB at {DB_URL}"
        logging.error(error_msg) # Writes to app_errors.log
        return jsonify({"status": "error", "message": error_msg}), 500
    return jsonify({"status": "healthy", "db": DB_URL})

@app.route('/api/data')
def data():
    if "postgres://" in DB_URL:
        return jsonify({"error": "DB connection failed"}), 500
    return jsonify({"data": "secret data"})

if __name__ == '__main__':
    app.run(port=5000)
