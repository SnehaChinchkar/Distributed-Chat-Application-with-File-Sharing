import threading
import json
import time
import os
import requests
from websocket import create_connection, WebSocketConnectionClosedException

from dotenv import load_dotenv
import os

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DOWNLOAD_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "storage", "uploads")
)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


class WSClient(threading.Thread):
    def __init__(self, url, token, on_message_callback=None, on_online_users_callback=None):
        """
        :param url: WebSocket URL
        :param token: auth token
        :param on_message_callback: called with any incoming message dict
        :param on_online_users_callback: called with list of online usernames
        """
        super().__init__(daemon=True)
        self.url = f"{url}?token={token}"
        self.running = True
        self.ws = None
        self.token = token
        self.on_message_callback = on_message_callback
        self.on_online_users_callback = on_online_users_callback
        self.online_users = []

    def run(self):
        try:
            self.ws = create_connection(self.url)
            print("[INFO] Connected to WebSocket:", self.url)
        except Exception as e:
            print("[ERROR] WebSocket connection failed:", e)
            return

        while self.running:
            try:
                data = self.ws.recv()
                if not data:
                    continue
                msg = json.loads(data)

                msg_type = msg.get("type")

                if msg_type == "online_users":
                    users = msg.get("users", [])
                    self.update_online_users(users)

                else:
                    if self.on_message_callback:
                        self.on_message_callback(msg)
                    else:
                        print("", msg)

                if msg_type == "file":
                    self.handle_file_notification(msg)

            except WebSocketConnectionClosedException:
                print("[WARNING] WebSocket closed. Reconnecting in 2s...")
                time.sleep(2)
                self.reconnect()
            except Exception as e:
                print("[WARNING] WebSocket error:", e)
                time.sleep(3)


    # Online Users Handling
    def update_online_users(self, users):
        self.online_users = users
        if self.on_online_users_callback:
            self.on_online_users_callback(users)
        else:
            print("Online users:", users)

    # File handling
    def handle_file_notification(self, msg):
        filename = msg.get("filename", "unknown")
        file_id = msg.get("file_id")
        if not file_id:
            print("[WARNING] Missing file_id in message:", msg)
            return

        print(f"📁 Incoming file: {filename}")

        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        HOST = os.getenv("BASE_URL", "http://localhost")   
        PORT = 8000                                       

        # url = f"http://10.215.5.223:8000/api/v1/files/download/{file_id}"
        url = f"{HOST}:{PORT}/api/v1/files/download/{file_id}"

        headers = {"Authorization": f"Bearer {self.token}"}

        try:
            r = requests.get(url, headers=headers, timeout=30)
            if r.status_code == 200:
                save_path = os.path.join(DOWNLOAD_DIR, filename)
                with open(save_path, "wb") as f:
                    f.write(r.content)
                print(f"[INFO] File saved: {save_path}")
            else:
                print(f"[ERROR] Failed to download file ({r.status_code}): {r.text}")
        except Exception as e:
            print("[WARNING] Download error:", e)

    def send_file_notification(self, file_id: str, filename: str, to_user_id: str = None):
        payload = {
            "type": "file",
            "file_id": file_id,
            "filename": filename
        }
        if to_user_id:
            payload["to_user_id"] = to_user_id
        self.send(payload)

    # Sending messages
    def send(self, payload: dict):
        if not self.ws:
            print("[WARNING] Not connected to server.")
            return
        try:
            self.ws.send(json.dumps(payload))
        except Exception as e:
            print("[WARNING] Send failed:", e)

    def send_message(self, text: str, to_user_id: str = None):
        """Send a text message. If to_user_id is None, it's broadcast."""
        payload = {"type": "message", "text": text}
        if to_user_id:
            payload["to_user_id"] = to_user_id
        self.send(payload)

    def broadcast(self, text: str):
        """Broadcast a message to all users"""
        self.send_message(text)

    def reconnect(self):
        """Attempt to reconnect the WebSocket"""
        try:
            self.ws = create_connection(self.url)
            print("[SUCCESS] Reconnected to WebSocket:", self.url)
        except Exception as e:
            print("[ERROR] Reconnection failed:", e)
            time.sleep(5)

    def stop(self):
        self.running = False
        try:
            if self.ws:
                self.ws.close()
        except Exception:
            pass
        print(" WebSocket client stopped.")
