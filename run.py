import threading
import time
import uvicorn
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))
sys.path.append(os.path.join(os.path.dirname(__file__), "watcher"))
sys.path.append(os.path.join(os.path.dirname(__file__), "gui"))

from clipboard_watcher import start_watching
from main_window import launch_app


def run_backend_server():
    uvicorn.run("main:app", host="127.0.0.1", port=8000, app_dir="backend")


if __name__ == "__main__":
    backend_thread = threading.Thread(target=run_backend_server, daemon=True)
    backend_thread.start()

    time.sleep(5)  # give the server a moment to start

    watcher_thread = threading.Thread(target=start_watching, daemon=True)
    watcher_thread.start()

    launch_app()