import time
import requests
import pyperclip

API_URL = "http://127.0.0.1:8000/clips"


def start_watching():
    last_content = ""

    while True:
        try:
            current_content = pyperclip.paste()

            if current_content and current_content != last_content:
                last_content = current_content
                requests.post(API_URL, json={
                    "content": current_content,
                    "content_type": "text"
                })

        except Exception as error:
            print(f"Watcher error: {error}")

        time.sleep(1)


if __name__ == "__main__":
    start_watching()