INSTASAVE - LOCAL FLASK WEBSITE

REQUIREMENTS
- Python 3.10 or newer
- Internet connection for yt-dlp to access supported public posts

RUN ON WINDOWS
1. Extract this ZIP file.
2. Open the extracted instasave_website folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment (recommended):
   py -m venv venv
5. Activate it:
   venv\Scripts\activate
6. Install dependencies:
   pip install -r requirements.txt
7. Start the website:
   python app.py
8. Open this address in your browser:
   http://127.0.0.1:5000

NOTES
- This is a local development starter, not a hosted public website.
- It attempts to download publicly accessible Instagram Reel/post videos using yt-dlp.
- It does not use Instagram login cookies, access private accounts, or bypass access controls.
- Some posts may fail because of Instagram restrictions, format changes, age restrictions, regional availability, or tool compatibility.
- Only download content you own or have permission to use. Respect copyright and Instagram's terms.
- Do not expose this development server publicly without adding production security, rate limiting, and proper deployment configuration.
