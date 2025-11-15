import tkinter as tk
from tkinter import ttk, filedialog
import os
import webbrowser

DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "storage", "uploads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

DOWNLOAD_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "storage", "uploads")
)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
class ChatWindow(tk.Frame):
    def __init__(self, master, http, ws, username):
        super().__init__(master)
        self.http = http
        self.ws = ws
        self.username = username
        self.online_users = []

        self.pack(fill="both", expand=True)
        self.configure(bg="#8ec9ff")

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._draw_gradient)


        self.card = tk.Frame(self.canvas, bg="white", bd=0)
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=900, height=550)
        self.card.columnconfigure(1, weight=1)
        self.card.rowconfigure(1, weight=1)

        header = tk.Frame(self.card, bg="#4f95ff", height=45)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        tk.Label(
            header,
            text=f"Connected as: {self.username}",
            bg="#4f95ff",
            fg="white",
            font=("Segoe UI Semibold", 10)
        ).pack(side="left", padx=15)

        tk.Label(
            header,
            text="Online",
            bg="#4f95ff",
            fg="white",
            font=("Segoe UI", 9)
        ).pack(side="left")

        tk.Button(
            header,
            text="Disconnect",
            bg="white",
            fg="#004fc1",
            font=("Segoe UI Semibold", 9),
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=3,
            command=self.disconnect
        ).pack(side="right", padx=15)

        sidebar = tk.Frame(self.card, width=200, bg="#f5f6fa")
        sidebar.grid(row=1, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(sidebar, text="Users Online", bg="#f5f6fa",
                 font=("Segoe UI Semibold", 10)).pack(pady=10)

        self.user_listbox = tk.Listbox(
            sidebar,
            font=("Segoe UI", 10),
            bg="white",
            fg="#333",
            selectbackground="#a8d1ff",
            activestyle="none"
        )
        self.user_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.user_listbox.bind("<<ListboxSelect>>", self.on_user_select)

        main_area = tk.Frame(self.card, bg="white")
        main_area.grid(row=1, column=1, sticky="nsew")
        main_area.columnconfigure(0, weight=1)
        main_area.rowconfigure(0, weight=1)

        self.chat_canvas = tk.Canvas(main_area, bg="white", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(main_area, orient="vertical", command=self.chat_canvas.yview)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        self.chat_frame = tk.Frame(self.chat_canvas, bg="white")
        self.chat_frame_window = self.chat_canvas.create_window((0, 0), window=self.chat_frame, anchor="nw")

        def _on_canvas_configure(event):
            self.chat_canvas.itemconfig(self.chat_frame_window, width=event.width)
            self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))

        self.chat_canvas.bind("<Configure>", _on_canvas_configure)

        self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.chat_canvas.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
        self.chat_frame.bind(
            "<Configure>",
            lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        )

        bottom = tk.Frame(self.card, bg="#f9f9f9")
        bottom.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        bottom.columnconfigure(2, weight=1)

        tk.Label(bottom, text="To:", bg="#f9f9f9", font=("Segoe UI", 9)).grid(row=0, column=0, padx=5)
        self.to_entry = tk.Entry(bottom, font=("Segoe UI", 10), width=15, relief="flat",
                                 highlightthickness=1, highlightbackground="#ccc")
        self.to_entry.grid(row=0, column=1, padx=5)

        self.msg_entry = tk.Entry(
            bottom,
            font=("Segoe UI", 10),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#ccc"
        )
        self.msg_entry.insert(0, "Type a message...")
        self.msg_entry.bind("<FocusIn>", lambda e: self.msg_entry.delete(0, "end"))
        self.msg_entry.grid(row=0, column=2, padx=5, sticky="ew")

        tk.Button(
            bottom, text="📎", font=("Segoe UI", 10),
            bg="#4e9cff", fg="white", relief="flat",
            padx=8, pady=2, command=self.send_file
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            bottom, text="Send ➤",
            font=("Segoe UI", 10, "bold"),
            bg="#4e9cff",
            fg="white", relief="flat",
            padx=10, pady=4,
            command=self.send_dm
        ).grid(row=0, column=4, padx=5)

    def disconnect(self):
        try:
            if self.ws:
                self.ws.close()
        except Exception as e:
            print("Disconnect error:", e)

        self.master.destroy()

    def _draw_gradient(self, event):
        w, h = event.width, event.height
        self.canvas.delete("gradient")
        r1, g1, b1 = (79, 149, 255)
        r2, g2, b2 = (169, 208, 255)
        for i in range(h):
            r = int(r1 + (float(i) / h) * (r2 - r1))
            g = int(g1 + (float(i) / h) * (g2 - g1))
            b = int(b1 + (float(i) / h) * (b2 - b1))
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_line(0, i, w, i, tags=("gradient",), fill=color)
        self.canvas.lower("gradient")

    def add_message(self, text, sent=True, is_file=False, filename=None):
        bubble_color = "#4e9cff" if sent else "#e9ebee"
        text_color = "white" if sent else "#000"

        row_frame = tk.Frame(self.chat_frame, bg="white")
        row_frame.pack(fill="x", pady=4, padx=10)

        bubble_frame = tk.Frame(row_frame, bg="white")

        if sent:
            bubble_frame.pack(side="right", anchor="e", padx=5)
        else:
            bubble_frame.pack(side="left", anchor="w", padx=5)

        bubble = tk.Frame(bubble_frame, bg=bubble_color, padx=10, pady=6)
        bubble.pack()

        msg_lbl = tk.Label(
            bubble,
            text=text,
            bg=bubble_color,
            fg=text_color,
            font=("Segoe UI", 10),
            wraplength=400,
            justify="left",
        )
        msg_lbl.pack()

        msg_lbl.update_idletasks()
        width = min(max(msg_lbl.winfo_reqwidth(), 80), 480)
        bubble.configure(width=width)

        msg_lbl.config(padx=8, pady=4)

        if is_file and filename:
            msg_lbl.bind("<Button-1>", lambda e: self.open_download(filename))
            msg_lbl.config(cursor="hand2", fg="blue", bg="#d0e6ff")

        try:
            self.chat_canvas.yview_moveto(1.0)
        except:
            pass

    def send_dm(self):
        to_user = self.to_entry.get().strip()
        msg = self.msg_entry.get().strip()
        if not to_user or not msg:
            self.add_message("[Error] Missing recipient or message.", sent=False)
            return

        payload = {"type": "dm", "from": self.username, "to_username": to_user, "text": msg}
        self.ws.send(payload)
        self.add_message(f"You → {to_user}: {msg}", sent=True)
        self.msg_entry.delete(0, "end")

    def send_file(self):
        to_user = self.to_entry.get().strip()
        if not to_user:
            self.add_message("[Error] Enter a recipient before sending a file.", sent=False)
            return

        path = filedialog.askopenfilename()
        if not path:
            return

        try:
            response = self.http.upload_file(target_type="dm", target=to_user, path=path, token=self.ws.token)
            filename = os.path.basename(path)
            if response:
                self.add_message(f"📎 Sent file: {filename}", sent=True, is_file=True, filename=filename)
            else:
                self.add_message("[ERROR] File upload failed.", sent=False)
        except Exception as e:
            self.add_message(f"[Error] File upload failed: {e}", sent=False)

    # Online users
    def update_online_users(self, users):
        self.user_listbox.delete(0, "end")
        for user in sorted(users):
            if user != self.username:
                self.user_listbox.insert("end", user)


    def on_user_select(self, event):
        selection = self.user_listbox.curselection()
        if selection:
            selected_user = self.user_listbox.get(selection[0])
            if selected_user != self.username:
                self.to_entry.delete(0, "end")
                self.to_entry.insert(0, selected_user)

    # Incoming message
    def display_incoming(self, msg):
        msg_type = msg.get("type")

        if msg_type == "dm":
            self.after(0, lambda: self.add_message(f"{msg['from']} → You: {msg['text']}", sent=False))

        elif msg_type == "file":
            filename = msg.get("filename", "unknown")
            self.after(
                0,
                lambda: self.add_message(
                    f"📎 {filename} received (click to open)",
                    sent=False,
                    is_file=True,
                    filename=filename
                )
            )

        elif msg_type == "online_users":
            self.after(0, lambda: self.update_online_users(msg["users"]))

    # Open downloaded files
    def open_download(self, filename):
        file_path = os.path.join(DOWNLOAD_DIR, filename)
        if os.path.exists(file_path):
            webbrowser.open(file_path)
        else:
            webbrowser.open(DOWNLOAD_DIR)
