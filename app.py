
from flask import Flask, render_template, request, send_file, jsonify, after_this_request
from urllib.parse import urlparse
import os
import re
import uuid
import subprocess
import sys
import importlib.util

app = Flask(__name__)

# Download folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Allowed Instagram domains
ALLOWED_HOSTS = {"instagram.com", "www.instagram.com"}


# Validate Instagram URL
def valid_instagram_url(url):
    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname in ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in {None, 80, 443}
            and bool(re.match(r"^/(reel|p|tv)/", parsed.path))
        )

    except (ValueError, AttributeError):
        return False


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Download Instagram video
@app.route("/download", methods=["POST"])
def download():

    url = request.form.get("url", "").strip()

    if not valid_instagram_url(url):
        return jsonify(
            error="Please enter a valid Instagram Reel or post URL."
        ), 400

    if importlib.util.find_spec("yt_dlp") is None:
        return jsonify(
            error="yt-dlp is not installed. Run pip install -r requirements.txt"
        ), 500

    job = uuid.uuid4().hex

    output_template = os.path.join(
        DOWNLOAD_DIR, job + ".%(ext)s"
    )

    command = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--no-playlist",
        "--no-warnings",
        "--restrict-filenames",
        "-f",
        "best[ext=mp4]/best",
        "-o",
        output_template,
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
            error="Download timed out. Please try again."
        ), 504

    matches = [
        os.path.join(DOWNLOAD_DIR, filename)
        for filename in os.listdir(DOWNLOAD_DIR)
        if filename.startswith(job + ".")
    ]

    if result.returncode != 0 or not matches:
        return jsonify(
            error=(
                "Unable to download this post. "
                "It may be private, unavailable, age-restricted, "
                "or unsupported. Access controls are not bypassed."
            )
        ), 422

    path = matches[0]

    @after_this_request
    def cleanup(response):
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            app.logger.warning("Could not remove temporary download file.")
        return response

    return send_file(
        path,
        as_attachment=True,
        download_name="instagram_video" + os.path.splitext(path)[1]
    )


# Render deployment configuration
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
