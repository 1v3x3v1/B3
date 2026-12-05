import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
DB_URL = os.environ.get("DB_URL", "sqlite:///prod.db")
LOG_PATH = os.path.join(os.path.dirname(__file__), "app_errors.log")

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logging.getLogger("werkzeug").setLevel(logging.WARNING)

def database_is_broken():
    return DB_URL.startswith("postgres://")

@app.route("/")
def home():
    return "<h1 style='color:green'>System is healthy</h1>", 200

@app.route("/api/health")
def health():
    if database_is_broken():
        logging.error("Database connection failure: invalid database configuration")
        return jsonify({"status": "error", "message": "Database connection failed"}), 500
    return jsonify({"status": "healthy", "database": "connected"}), 200

@app.route("/api/data")
def data():
    if database_is_broken():
        logging.error("Data request failed due to database configuration")
        return jsonify({"error": "Database connection failed"}), 500
    return jsonify({"data": "secret data"}), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
