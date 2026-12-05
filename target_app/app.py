from flask import Flask, jsonify
import os

app = Flask(__name__)

# We simulate a database connection using an environment variable
DB_URL = os.environ.get("DB_URL", "sqlite:///prod.db")

@app.route('/api/health')
def health():
    return jsonify({"status": "healthy", "db": DB_URL})

@app.route('/api/data')
def data():
    # This will crash if DB_URL is invalid
    if DB_URL == "sqlite:///prod.db":
        return jsonify({"data": "secret data"})
    else:
        raise ValueError(f"Failed to connect to database: {DB_URL}")

if __name__ == '__main__':
    app.run(port=5000)
