import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from ghostgram.server import run_server
from ghostgram.client import request

def start_backend():
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    for _ in range(30):
        try:
            request({"action": "users"})
            return
        except OSError:
            time.sleep(0.15)
    raise RuntimeError("Could not start local backend on 127.0.0.1:8765")

class GhostGramApp:
    def __init__(self, root):
        self.root = root
        self.user = None
        self.last_message_id = 0
        root.title("GhostGram")
        root.geometry("900x620")
        root.minsize(760, 520)
        root.configure(bg="#14141b")
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#14141b")
        self.style.configure("TLabel", background="#14141b", foreground="#eeeeF5")
        self.style.configure("TButton", padding=8)
        self.style.configure("TEntry", padding=7)
        self.style.configure("Title.TLabel", font=("Arial", 25, "bold"), foreground="#c5a3ff")
        self.show_auth()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_auth(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=35)
        frame.place(relx=.5, rely=.5, anchor="center")
        ttk.Label(frame, text="👻 GhostGram", style="Title.TLabel").pack(pady=(0, 8))
        ttk.Label(frame, text="Your private local social space").pack(pady=(0, 22))
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        ttk.Label(frame, text="Username").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.username, width=34).pack(pady=(4, 12))
        ttk.Label(frame, text="Password").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.password, show="*", width=34).pack(pady=(4, 16))
        row = ttk.Frame(frame)
        row.pack(fill="x")
        ttk.Button(row, text="Log in", command=self.login).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ttk.Button(row, text="Create account", command=self.register).pack(side="left", expand=True, fill="x", padx=(5, 0))
        ttk.Label(frame, text="Local demo only • never use a real password", foreground="#999999").pack(pady=18)

    def register(self):
        try:
            result = request({"action": "register", "username": self.username.get(), "password": self.password.get()})
            if result["ok"]:
                messagebox.showinfo("GhostGram", result["message"])
            else:
                messagebox.showerror("Registration", result["error"])
        except Exception as exc:
            messagebox.showerror("Connection error", str(exc))

    def login(self):
        try:
            result = request({"action": "login", "username": self.username.get(), "password": self.password.get()})
            if not result["ok"]:
                messagebox.showerror("Login", result["error"])
                return
            self.user = result["user"]
            self.show_dashboard()
        except Exception as exc:
            messagebox.showerror("Connection error", str(exc))

    def show_dashboard(self):
        self.clear()
        top = ttk.Frame(self.root, padding=16)
        top.pack(fill="x")
        ttk.Label(top, text="👻 GhostGram", style="Title.TLabel").pack(side="left")
        ttk.Label(top, text=f"Logged in as @{self.user['username']}").pack(side="left", padx=22)
        ttk.Button(top, text="Log out", command=self.logout).pack(side="right")
        body = ttk.Frame(self.root, padding=16)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y", padx=(0, 16))
        ttk.Label(left, text="People").pack(anchor="w", pady=(0, 8))
        self.people = tk.Listbox(left, width=24, bg="#22222d", fg="white",
                                 selectbackground="#7651b5", relief="flat",
                                 highlightthickness=0, font=("Arial", 11))
        self.people.pack(fill="y", expand=True)
        ttk.Button(left, text="Refresh users", command=self.refresh_users).pack(fill="x", pady=8)
        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True)
        self.chat_title = ttk.Label(right, text="Select a person to start chatting", font=("Arial", 14, "bold"))
        self.chat_title.pack(anchor="w", pady=(0, 10))
        self.chat = tk.Text(right, bg="#20202a", fg="#f1f1f5", insertbackground="white",
                            relief="flat", wrap="word", state="disabled", font=("Arial", 11))
        self.chat.pack(fill="both", expand=True)
        sendrow = ttk.Frame(right)
        sendrow.pack(fill="x", pady=(10, 0))
        self.message = tk.StringVar()
        ttk.Entry(sendrow, textvariable=self.message).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(sendrow, text="Send", command=self.send).pack(side="right")
        self.people.bind("<<ListboxSelect>>", self.select_person)
        self.selected = None
        self.refresh_users()
        self.poll_inbox()

    def refresh_users(self):
        try:
            result = request({"action": "users"})
            if not result["ok"]:
                return
            self.people.delete(0, "end")
            for person in result["users"]:
                if person["id"] != self.user["id"]:
                    self.people.insert("end", person["username"])
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def select_person(self, _event=None):
        selected = self.people.curselection()
        if not selected:
            return
        self.selected = self.people.get(selected[0])
        self.chat_title.config(text=f"Chat with @{self.selected}")
        result = request({"action": "history", "user_id": self.user["id"], "other": self.selected})
        if result["ok"]:
            self.chat.configure(state="normal")
            self.chat.delete("1.0", "end")
            for msg in result["messages"]:
                self.chat.insert("end", f"{msg['sender']}  •  {msg['created_at']}\n{msg['body']}\n\n")
            self.chat.configure(state="disabled")
            self.chat.see("end")

    def send(self):
        if not self.selected:
            messagebox.showinfo("Choose a person", "Select a user from the People list first.")
            return
        body = self.message.get().strip()
        if not body:
            return
        result = request({"action": "send", "user_id": self.user["id"],
                          "recipient": self.selected, "body": body})
        if result["ok"]:
            self.message.set("")
            self.select_person()
        else:
            messagebox.showerror("Message", result["error"])

    def poll_inbox(self):
        if not self.user:
            return
        try:
            result = request({"action": "inbox", "user_id": self.user["id"], "after_id": self.last_message_id})
            if result["ok"]:
                for msg in result["messages"]:
                    self.last_message_id = max(self.last_message_id, msg["id"])
                    if self.selected == msg["sender"]:
                        self.select_person()
                    else:
                        self.root.title(f"GhostGram • New message from {msg['sender']}")
        except Exception:
            pass
        self.root.after(1800, self.poll_inbox)

    def logout(self):
        self.user = None
        self.show_auth()

if __name__ == "__main__":
    try:
        start_backend()
        root = tk.Tk()
        GhostGramApp(root)
        root.mainloop()
    except Exception as exc:
        messagebox.showerror("GhostGram startup error", str(exc))
