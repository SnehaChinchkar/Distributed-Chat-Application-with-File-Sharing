import tkinter as tk
from client.http_client import HTTPClient
from client.ws_client import WSClient
from client.ui.chat_window import ChatWindow
from client.ui.login_window import LoginWindow


class ChatApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Distributed Chat App")
        self.root.geometry("800x600")
        self.http = HTTPClient()
        self.ws = None
        self.username = None
        self.token = None
        self.chat_window = None
        self.show_login()

    def show_login(self):
        self.login_frame = LoginWindow(self.root, self.http, self.on_login_success)
        self.login_frame.pack(fill="both", expand=True)

    def on_login_success(self, username, token):
        self.username = username
        self.token = token
        self.login_frame.destroy()
        self.start_websocket()

    def start_websocket(self):
        ws_url = self.http.base.replace("http", "ws") + "/ws"

        self.chat_window = ChatWindow(self.root, self.http, None, self.username)

        self.ws = WSClient(
            ws_url,
            self.token,
            on_message_callback=self.chat_window.display_incoming,
            on_online_users_callback=lambda users: self.chat_window.after(0, lambda: self.chat_window.update_online_users(users))
        )

        self.ws.start()

        self.chat_window.ws = self.ws

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ChatApp()
    app.run()
