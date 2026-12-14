import sys
import os

# --- Защита от ошибки (NoneType) при сборке в .ехе ---
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
# ---------------------------------------------------

import webbrowser
from threading import Timer
from app import create_app

app = create_app()

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == "__main__":
    Timer(1.5, open_browser).start()
    app.run(debug=False, host='127.0.0.1', port=5000)