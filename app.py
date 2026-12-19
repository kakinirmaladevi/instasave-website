
from flask import Flask, render_template, request, send_file, jsonify
from urllib.parse import urlparse
import os
import re
import uuid
import subprocess
import shutil

app = Flask(__name__)

DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

ALLOWED_HOSTS = {"instagram.com", "www.instagram.com"}


def valid_instagram_url(url):
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()

        return (
            parsed.scheme in {"http", "https"}
            and host in ALLOWED_HOSTS
            and bool(re.match(r"^/(reel|p|tv)/", parsed.path))
        )
    except Exception:
        return False


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():

    url = request.form.get("url", "").strip()

    if not valid_instagram_url(url):
        return jsonify(
            error="Please enter a valid public Instagram Reel or post URL."
        ), 400

    if not shutil.which("yt-dlp"):
        return jsonify(
            error="yt-dlp is not installed."
        ), 500

    job = uuid.uuid4().hex

    output_template = os.path.join(
        DOWNLOAD_DIR, job + ".%(ext)s"
    )

    command = [
        "yt-dlp",
        "--no-playlist",
        "--no-warnings",
        "--restrict-filenames",
        "-f", "best[ext=mp4]/best",
        "-o", output_template,
        url
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=90
        )

    except subprocess.TimeoutExpired:
        return jsonify(
            error="The download took too long. Please try again later."
        ), 504

    matches = [
        os.path.join(DOWNLOAD_DIR, f)
        for f in os.listdir(DOWNLOAD_DIR)
        if f.startswith(job + ".")
    ]

    if result.returncode != 0 or not matches:
        return jsonify(
            error="Could not download this post. It may be private, unavailable, age-restricted, or unsupported. Private content and access controls are not bypassed."
        ), 422

    path = matches[0]

    return send_file(
        path,
        as_attachment=True,
        download_name="instagram_video" + os.path.splitext(path)[1]
    )


if __name__ == "__main__":
    app.run(
        debug=False,
        host="127.0.0.1",
        port=5000
    )
