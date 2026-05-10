# web/app.py

import os
import sys
import shutil
import tempfile
import traceback
from datetime import datetime, timezone
from uuid import uuid4

from flask import Flask, request, jsonify, send_from_directory

from flask_cors import CORS

# --- Environment defaults for emulators ---
os.environ.setdefault("FIRESTORE_EMULATOR_HOST", "localhost:8080")
os.environ.setdefault("FIREBASE_STORAGE_EMULATOR_HOST", "localhost:9199")
os.environ.setdefault("GCLOUD_PROJECT", "aoem-buffcalc")
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "aoem-buffcalc")


# --- Set Project root ---
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

# from web.app_context import construct_ctx

from web.routes.run_routes import run_bp
from web.routes.sweep_routes import sweep_bp
from web.routes.compare_routes import compare_bp
from web.routes.delete_routes import delete_bp
from web.routes.batch_routes import batch_bp
from web.routes.best_threshold_routes import best_bp
from web.routes.vertical_debug import geom_bp

# --- Flask app ---
app = Flask(
    __name__,
    static_url_path="/static",
    static_folder=os.path.join(ROOT, "web", "static")
)

CORS(app)

app.register_blueprint(run_bp)
app.register_blueprint(sweep_bp)
app.register_blueprint(compare_bp)
app.register_blueprint(delete_bp)
app.register_blueprint(batch_bp)
app.register_blueprint(best_bp)
app.register_blueprint(geom_bp)

# ------------------------------------------------------------
# GLOBAL EXCEPTION HANDLER
# ------------------------------------------------------------
@app.errorhandler(Exception)
def handle_exception(e):
    print("=== GLOBAL EXCEPTION ===")
    traceback.print_exc()

    return jsonify({
        "status": "error",
        "error_type": type(e).__name__,
        "message": str(e)
    }), 500

# ------------------------------------------------------------
# STATIC INDEX
# ------------------------------------------------------------
@app.get("/")
def index():
    return send_from_directory(os.path.join(ROOT, "web", "templates"), "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
