import tkinter as tk
from tkinter import messagebox
import os
from datetime import datetime

# Config
CANDIDATES = ["Alice", "Bob", "Charlie"]
VOTES_FILE = "votes.txt"
VOTED_FILE = "voted.txt"
STUDENT_IDS_FILE = "student_ids.txt"
LOG_FILE = "log.txt"
ADMIN_PASSWORD = "1718"

# File setup
def init_files():
    if not os.path.exists(VOTES_FILE):
        with open(VOTES_FILE, "w") as f:
            for c in CANDIDATES:
                f.write(f"{c}:0\n")

    if not os.path.exists(VOTED_FILE):
        open(VOTED_FILE, "w").close()

    if not os.path.exists(STUDENT_IDS_FILE):
        with open(STUDENT_IDS_FILE, "w") as f:
            for i in range(73152426001, 73152426064):
                f.write(f"{i}\n")

    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, "w").close()

# Voting operations
def get_votes():
    with open(VOTES_FILE) as f:
        return {line.split(":")[0]: int(line.split(":")[1]) for line in f}

def save_votes(votes):
    with open(VOTES_FILE, "w") as f:
        for name, count in votes.items():
            f.write(f"{name}:{count}\n")

def get_voted_ids():
    with open(VOTED_FILE) as f:
        return [line.strip() for line in f]

def add_voted_id(sid):
    with open(VOTED_FILE, "a") as f:
        f.write(f"{sid}\n")

def get_valid_ids():
    with open(STUDENT_IDS_FILE) as f:
        return [line.strip() for line in f]

# Vote window
def vote_screen(sid):
    win = tk.Toplevel(root)
    win.title("Cast Vote")
    win.geometry("600x300")
    win.configure(bg="white")

    tk.Label(win, text="Select a candidate:", font=("Segoe UI", 12), bg="white").pack(pady=10)

    vote_var = tk.StringVar()
    for c in CANDIDATES:
        tk.Radiobutton(win, text=c, variable=vote_var, value=c, font=("Segoe UI", 11), bg="white").pack(anchor="w", padx=40)

    def submit_vote():
        choice = vote_var.get()
        if not choice:
            messagebox.showwarning("No Selection", "Please select a candidate.")
            return

        if not messagebox.askyesno("Confirm", f"Confirm your vote for {choice}?"):
            return

        votes = get_votes()
        votes[choice] += 1
        save_votes(votes)
        add_voted_id(sid)

        with open(LOG_FILE, "a") as f:
            f.write(f"{sid} voted for {choice} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        messagebox.showinfo("Success", f"Vote cast for {choice}.")
        win.destroy()

    tk.Button(win, text="Submit Vote", command=submit_vote, bg="#2b6cb0", fg="white",
              font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=20)

# Student login
def student_login():
    win = tk.Toplevel(root)
    win.title("Student Login")
    win.geometry("400x200")
    win.configure(bg="white")

    tk.Label(win, text="Enter Student ID:", font=("Segoe UI", 10), bg="white").pack(pady=10)

    entry = tk.Entry(win, font=("Segoe UI", 10))
    entry.pack(pady=5)

    def check_id():
        sid = entry.get().strip()
        if not sid:
            messagebox.showwarning("Empty", "Please enter your ID.")
            return
        if sid not in get_valid_ids():
            messagebox.showerror("Invalid", "Student ID not recognized.")
            return
        if sid in get_voted_ids():
            messagebox.showinfo("Already Voted", "You have already voted.")
            return

        win.destroy()
        vote_screen(sid)

    tk.Button(win, text="Login", command=check_id, bg="#2b6cb0", fg="white",
              font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=10)

# Admin login
def admin_login():
    win = tk.Toplevel(root)
    win.title("Admin Login")
    win.geometry("400x250")
    win.configure(bg="white")

    tk.Label(win, text="Enter Admin Password:", font=("Segoe UI", 10), bg="white").pack(pady=10)
    entry = tk.Entry(win, show="*", font=("Segoe UI", 10))
    entry.pack(pady=5)

    def toggle_pw():
        if entry.cget("show") == "*":
            entry.config(show="")
            toggle_btn.config(text="Hide")
        else:
            entry.config(show="*")
            toggle_btn.config(text="Show")

    toggle_btn = tk.Button(win, text="Show", command=toggle_pw, bg="#2b6cb0", fg="white",
                           font=("Segoe UI", 9), relief="flat")
    toggle_btn.pack(pady=5)

    def verify():
        if entry.get() == ADMIN_PASSWORD:
            win.destroy()
            admin_panel()
        else:
            messagebox.showerror("Error", "Incorrect password.")

    tk.Button(win, text="Login", command=verify, bg="#2b6cb0", fg="white",
              font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=10)

# Admin panel
def admin_panel():
    win = tk.Toplevel(root)
    win.title("Admin Panel")
    win.geometry("500x400")
    win.configure(bg="white")

    tk.Label(win, text="Admin Panel", font=("Segoe UI", 14, "bold"), bg="white", fg="#2b6cb0").pack(pady=15)

    actions = [
        ("View Results", show_results),
        ("View Winner", show_winner),
        ("Show Log", show_log),
        ("Reset Election", reset_data)
    ]

    for text, func in actions:
        color = "#c0392b" if "Reset" in text else "#2b6cb0"
        tk.Button(win, text=text, command=func, bg=color, fg="white",
                  font=("Segoe UI", 10), relief="flat", padx=10, pady=6, width=25).pack(pady=10)

# Admin features
def show_results():
    votes = get_votes()
    results = "\n".join(f"{name}: {count}" for name, count in votes.items())
    messagebox.showinfo("Results", results)

def show_winner():
    votes = get_votes()
    if not any(votes.values()):
        messagebox.showinfo("No Votes", "No votes have been cast.")
        return
    max_votes = max(votes.values())
    winners = [k for k, v in votes.items() if v == max_votes]
    result = f"The winner is {winners[0]}" if len(winners) == 1 else f"Tie: {', '.join(winners)}"
    messagebox.showinfo("Winner", result)

def show_log():
    if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
        messagebox.showinfo("Log", "No voting activity recorded.")
        return
    with open(LOG_FILE) as f:
        data = f.read()

    win = tk.Toplevel(root)
    win.title("Activity Log")
    win.geometry("600x400")
    win.configure(bg="white")

    tk.Label(win, text="Activity Log", font=("Segoe UI", 12, "bold"), bg="white", fg="#2b6cb0").pack(pady=10)
    text = tk.Text(win, wrap="word", font=("Segoe UI", 10), bg="#f5f5f5")
    text.insert("1.0", data)
    text.config(state="disabled")
    text.pack(padx=10, pady=10, fill="both", expand=True)

def reset_data():
    if messagebox.askyesno("Reset", "Are you sure you want to reset all data?"):
        save_votes({c: 0 for c in CANDIDATES})
        open(VOTED_FILE, "w").close()
        open(LOG_FILE, "w").close()
        messagebox.showinfo("Reset", "Election data has been cleared.")

# Main GUI
init_files()
root = tk.Tk()
root.title("Snow in Sanskrit - Voting System")
root.geometry("600x400")
root.configure(bg="#f5f5f5")

frame = tk.Frame(root, bg="white", bd=1, relief="solid")
frame.pack(padx=30, pady=30, fill="both", expand=True)

tk.Label(frame, text="Student Voting System", font=("Segoe UI", 16, "bold"),
         bg="white", fg="#2b6cb0").pack(pady=20)

tk.Button(frame, text="Vote", command=student_login, bg="#2b6cb0", fg="white",
          font=("Segoe UI", 10), relief="flat", width=30, pady=8).pack(pady=10)

tk.Label(frame, text="Admin Access", font=("Segoe UI", 12), bg="white", fg="#2d3748").pack(pady=15)

tk.Button(frame, text="Admin Panel", command=admin_login, bg="#2b6cb0", fg="white",
          font=("Segoe UI", 10), relief="flat", width=30, pady=8).pack(pady=5)

root.mainloop()
