
from flask import Flask, render_template, request, jsonify
from rag.pipeline import RAGPipeline
from pathlib import Path
from werkzeug.utils import secure_filename
import uuid
import logging


app = Flask(__name__)

UPLOAD_FOLDER = Path("data")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

pipeline = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "File too large. Maximum upload size is 10 MB."
    }), 413


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_documents():

    global pipeline

    files = request.files.getlist("files")

    if not files:
        return jsonify({"error": "No files uploaded."}), 400

    saved_files = []

    try:
        for file in files:

            original_name = secure_filename(file.filename or "")

            if not original_name:
                continue

            extension = Path(original_name).suffix.lower()

            if extension not in ALLOWED_EXTENSIONS:
                return jsonify({
                    "error": f"Unsupported file type: {original_name}"
                }), 400

            safe_name = f"{uuid.uuid4().hex}{extension}"
            file_path = UPLOAD_FOLDER / safe_name

            file.save(file_path)

            saved_files.append((original_name, file_path))

        if not saved_files:
            return jsonify({
                "error": "No valid files selected."
            }), 400

        file_paths = [
            str(path) for _, path in saved_files
        ]

        new_pipeline = RAGPipeline(file_paths)

        pipeline = new_pipeline

        return jsonify({
            "message": "Documents processed successfully.",
            "files": [name for name, _ in saved_files],
            "chunks": len(pipeline.chunks)
        })

    except Exception:
        logger.exception("Document upload or processing failed.")

        for _, path in saved_files:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                logger.warning("Could not remove uploaded file.")

        return jsonify({
            "error": "Document processing failed. Please check your files and try again."
        }), 500


@app.route("/ask", methods=["POST"])
def ask_question():

    if pipeline is None:
        return jsonify({
            "error": "Please upload documents first."
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request. Please send JSON data."
        }), 400

    question = data.get("question", "")

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Please enter a valid question."
        }), 400

    try:
        result = pipeline.ask(question.strip())
        return jsonify(result)

    except Exception:
        logger.exception("Question processing failed.")

        return jsonify({
            "error": "Unable to process your question. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(debug=False)
