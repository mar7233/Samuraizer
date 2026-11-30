"""Flask backend for Samuraizer.

Serves the static pages and exposes a JSON API that summarizes uploaded
PDF and Word documents.

    pip install -r requirements.txt
    python app.py
    # open http://localhost:5000
"""

import io
import os

from flask import Flask, jsonify, request, send_from_directory

from summarize_file import SUPPORTED_EXTENSIONS, SummarizerError, summarize_file

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PAGES = {"index.html", "about.html", "why-us.html", "contact.html",
         "login.html", "register.html", "summarize.html"}

MAX_SENTENCES = 15

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit


@app.get("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/<page>")
def page(page):
    if page not in PAGES:
        return jsonify(error="Page not found."), 404
    return send_from_directory(BASE_DIR, page)


@app.post("/api/summarize")
def api_summarize():
    uploaded = request.files.get("file")
    if uploaded is None or uploaded.filename == "":
        return jsonify(error="Please choose a file to upload."), 400

    if not uploaded.filename.lower().endswith(SUPPORTED_EXTENSIONS):
        return jsonify(error="Unsupported file format. Please upload a PDF or DOCX file."), 400

    try:
        num_sentences = int(request.form.get("sentences", 3))
    except ValueError:
        return jsonify(error="Number of sentences must be a whole number."), 400
    num_sentences = max(1, min(num_sentences, MAX_SENTENCES))

    try:
        data = io.BytesIO(uploaded.read())
        summary = summarize_file(data, uploaded.filename, num_sentences)
    except SummarizerError as e:
        return jsonify(error=str(e)), 422

    return jsonify(filename=uploaded.filename, sentences=num_sentences, summary=summary)


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File is too large. The limit is 10 MB."), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
