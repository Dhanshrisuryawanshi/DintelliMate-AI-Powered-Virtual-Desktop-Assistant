from flask import Flask, render_template
from dintellemate_backend import run_assistant
from multiprocessing import Process
import threading
import webbrowser
import time

app = Flask(__name__, static_folder="www", template_folder="www")

@app.route('/')
def index():
    return render_template('index.html')

# ---------------- Helper Functions ----------------
def open_browser():
    time.sleep(1)  # Wait a moment for Flask server
    webbrowser.open("http://127.0.0.1:5000")

# ---------------- Main ----------------
if __name__ == "__main__":
    # 1️⃣ Start assistant in a separate process (ensures mic works)
    assistant_process = Process(target=run_assistant)
    assistant_process.start()

    # 2️⃣ Open browser automatically in a separate thread
    threading.Thread(target=open_browser).start()

    # 3️⃣ Start Flask server (UI)
    try:
        app.run(debug=False, use_reloader=False)
    finally:
        # Terminate assistant process when Flask closes
        assistant_process.terminate()
