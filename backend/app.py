from flask import Flask
from flask_cors import CORS
from extensions import db
from routes import register_routes
import os

try:
    from dotenv import load_dotenv
    load_dotenv()  # read backend/.env if present
except ImportError:
    pass


def build_db_uri():
    """
    Prefer a full DATABASE_URL if provided. Otherwise build a MySQL URI
    from individual DB_* variables. Falls back to a local SQLite file so
    the app still runs even without MySQL configured.
    """
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("DB_HOST")
    name = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD", "")
    port = os.getenv("DB_PORT", "3306")

    if host and name and user:
        # PyMySQL driver
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}"

    # Fallback: local SQLite file (no setup needed)
    return "sqlite:///internhub.db"


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = build_db_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
CORS(app)
register_routes(app)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
