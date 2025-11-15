import tkinter as tk
from tkinter import messagebox

class LoginWindow(tk.Frame):
    def __init__(self, master, http_client, on_login_success):
        super().__init__(master, bg="#f0f4f8")
        self.master = master
        self.http = http_client
        self.on_login_success = on_login_success
        self.pack(fill="both", expand=True)
        
        self.master.configure(bg="#f0f4f8")

        container = tk.Frame(self, bg="#ffffff", relief="flat", bd=0)
        container.place(relx=0.5, rely=0.5, anchor="center", width=420, height=400)
        
        shadow = tk.Frame(self, bg="#d1d9e0")
        shadow.place(relx=0.5, rely=0.5, anchor="center", width=426, height=406)
        
        container.lift()
        
        header_frame = tk.Frame(container, bg="#4f46e5", height=70)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = tk.Label(
            header_frame, 
            text="Welcome", 
            font=("Segoe UI", 24, "bold"),
            bg="#4f46e5",
            fg="white"
        )
        title_label.pack(pady=20)
        
        form_frame = tk.Frame(container, bg="#ffffff")
        form_frame.pack(fill="both", expand=True, padx=40, pady=30)

        tk.Label(
            form_frame, 
            text="Username", 
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#64748b"
        ).pack(anchor="w", pady=(0, 5))
        
        username_frame = tk.Frame(form_frame, bg="#f1f5f9", relief="flat")
        username_frame.pack(fill="x", pady=(0, 20))
        
        self.username_entry = tk.Entry(
            username_frame,
            font=("Segoe UI", 12),
            bg="#f1f5f9",
            fg="#1e293b",
            relief="flat",
            bd=0,
            insertbackground="#4f46e5"
        )
        self.username_entry.pack(fill="x", padx=15, pady=12)

        tk.Label(
            form_frame, 
            text="Password", 
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#64748b"
        ).pack(anchor="w", pady=(0, 5))
        
        password_frame = tk.Frame(form_frame, bg="#f1f5f9", relief="flat")
        password_frame.pack(fill="x", pady=(0, 30))
        
        self.password_entry = tk.Entry(
            password_frame,
            font=("Segoe UI", 12),
            bg="#f1f5f9",
            fg="#1e293b",
            relief="flat",
            show="●",
            bd=0,
            insertbackground="#4f46e5"
        )
        self.password_entry.pack(fill="x", padx=15, pady=12)
        
        button_container = tk.Frame(form_frame, bg="#ffffff")
        button_container.pack(fill="x")
        
        login_frame = tk.Frame(button_container, bg="#4f46e5", highlightthickness=0)
        login_frame.pack(side="left", padx=(0, 8), expand=True, fill="x")
        
        login_btn = tk.Button(
            login_frame,
            text="LOGIN",
            command=self.login,
            font=("Segoe UI", 11, "bold"),
            bg="#4f46e5",
            fg="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            activebackground="#4338ca",
            activeforeground="white",
            highlightthickness=0
        )
        login_btn.pack(padx=2, pady=2, ipady=10, fill="x")
        
        def login_enter(e):
            login_btn.config(bg="#4338ca")
            login_frame.config(bg="#4338ca")
        
        def login_leave(e):
            login_btn.config(bg="#4f46e5")
            login_frame.config(bg="#4f46e5")
        
        login_btn.bind("<Enter>", login_enter)
        login_btn.bind("<Leave>", login_leave)
        
        register_frame = tk.Frame(button_container, bg="#4f46e5", highlightthickness=0)
        register_frame.pack(side="left", padx=(8, 0), expand=True, fill="x")
        
        register_btn = tk.Button(
            register_frame,
            text="REGISTER",
            command=self.register,
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#4f46e5",
            relief="flat",
            bd=0,
            cursor="hand2",
            activebackground="#f1f5f9",
            activeforeground="#4338ca",
            highlightthickness=0
        )
        register_btn.pack(padx=2, pady=2, ipady=10, fill="x")
        
        def register_enter(e):
            register_btn.config(bg="#f1f5f9")
        
        def register_leave(e):
            register_btn.config(bg="#ffffff")
        
        register_btn.bind("<Enter>", register_enter)
        register_btn.bind("<Leave>", register_leave)
        
        self.username_entry.bind("<Return>", lambda e: self.login())
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        self.username_entry.focus()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Error", "Enter both username and password")
            return
        try:
            res = self.http.login(username, password)
            token = res["access_token"]
            messagebox.showinfo("Success", "Login successful!")
            self.on_login_success(username, token)
        except Exception as e:
            messagebox.showerror("Login failed", str(e))

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Error", "Enter both username and password")
            return
        try:
            res = self.http.register(username, password)
            messagebox.showinfo("Registered", "Account created! Now login.")
        except Exception as e:
            messagebox.showerror("Registration failed", str(e))