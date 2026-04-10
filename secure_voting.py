"""
Secure Digital Voting System
=============================
Security Features:
  - SHA-256 hashing of candidate votes (no plaintext in database)
  - Secure salt value for rainbow-table protection
  - HMAC-based integrity verification to detect vote tampering
  - Hashed student IDs — voted.txt never stores real IDs
  - One-vote-per-user enforcement via hashed comparison
  - Audit log records only hashed values
"""

import tkinter as tk
from tkinter import messagebox
import os
import hashlib
import hmac
import secrets
from datetime import datetime

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
CANDIDATES = ["Alice", "Bob", "Charlie"]
VOTES_FILE = "votes_secure.txt"
VOTED_FILE = "voted_secure.txt"
STUDENT_IDS_FILE = "student_ids.txt"
LOG_FILE = "log_secure.txt"
SALT_FILE = "salt.key"
INTEGRITY_FILE = "integrity.hmac"
ADMIN_PASSWORD = "1718"

# ──────────────────────────────────────────────
# Cryptographic Utilities
# ──────────────────────────────────────────────

def load_or_create_salt():
    """Load existing salt or generate a new 32-byte cryptographic salt."""
    if os.path.exists(SALT_FILE):
        with open(SALT_FILE, "r") as f:
            return f.read().strip()
    else:
        salt = secrets.token_hex(32)  # 256-bit salt
        with open(SALT_FILE, "w") as f:
            f.write(salt)
        return salt


# Global salt — loaded once at startup
SALT = load_or_create_salt()


def hash_value(value):
    """
    Generate a salted SHA-256 hash of the given value.
    The salt prevents rainbow-table and precomputation attacks.
    """
    salted = f"{SALT}:{value}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()


def hash_candidate(candidate_name):
    """Hash a candidate name with salt using SHA-256."""
    return hash_value(f"candidate:{candidate_name}")


def hash_student_id(student_id):
    """Hash a student ID with salt using SHA-256."""
    return hash_value(f"voter:{student_id}")


def compute_integrity_hmac(data):
    """
    Compute an HMAC-SHA256 over the given data using the salt as the key.
    This lets us detect if anyone manually edits votes.txt.
    """
    return hmac.new(
        SALT.encode("utf-8"),
        data.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def save_integrity(votes_content):
    """Store the HMAC of the current votes file content."""
    mac = compute_integrity_hmac(votes_content)
    with open(INTEGRITY_FILE, "w") as f:
        f.write(mac)


def verify_integrity(votes_content):
    """
    Verify the stored HMAC against the current votes file content.
    Returns True if untampered, False if data has been modified.
    """
    if not os.path.exists(INTEGRITY_FILE):
        return True  # First run — no HMAC yet
    with open(INTEGRITY_FILE, "r") as f:
        stored_mac = f.read().strip()
    expected_mac = compute_integrity_hmac(votes_content)
    return hmac.compare_digest(stored_mac, expected_mac)


# ──────────────────────────────────────────────
# Candidate Hash Mapping (runtime only, never stored)
# ──────────────────────────────────────────────

# Build a lookup table: hash → candidate name (kept in memory only)
CANDIDATE_HASH_MAP = {hash_candidate(c): c for c in CANDIDATES}
# Reverse lookup: candidate name → hash
CANDIDATE_NAME_TO_HASH = {c: hash_candidate(c) for c in CANDIDATES}


# ──────────────────────────────────────────────
# File Initialisation
# ──────────────────────────────────────────────

def init_files():
    """Create data files if they don't exist. Votes file stores hashes only."""
    if not os.path.exists(VOTES_FILE):
        lines = []
        for c in CANDIDATES:
            h = hash_candidate(c)
            lines.append(f"{h}:0")
        content = "\n".join(lines) + "\n"
        with open(VOTES_FILE, "w") as f:
            f.write(content)
        save_integrity(content)

    if not os.path.exists(VOTED_FILE):
        open(VOTED_FILE, "w").close()

    if not os.path.exists(STUDENT_IDS_FILE):
        with open(STUDENT_IDS_FILE, "w") as f:
            for i in range(73152426001, 73152426064):
                f.write(f"{i}\n")

    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, "w").close()


# ──────────────────────────────────────────────
# Secure Vote Storage Operations
# ──────────────────────────────────────────────

def get_votes_raw():
    """Read the raw votes file content as a string."""
    with open(VOTES_FILE, "r") as f:
        return f.read()


def get_votes():
    """
    Read votes from the secure database.
    Returns dict of {candidate_hash: vote_count}.
    Verifies integrity before returning.
    """
    raw = get_votes_raw()

    # ── Integrity check ──
    if not verify_integrity(raw):
        messagebox.showerror(
            "SECURITY ALERT",
            "Vote database integrity check FAILED!\n\n"
            "The votes file appears to have been tampered with.\n"
            "Please contact the election administrator."
        )
        return None

    votes = {}
    for line in raw.strip().split("\n"):
        if ":" in line:
            parts = line.strip().split(":")
            candidate_hash = parts[0]
            count = int(parts[1])
            votes[candidate_hash] = count
    return votes


def save_votes(votes):
    """
    Save votes to file (hashes only) and update the integrity HMAC.
    """
    lines = []
    for candidate_hash, count in votes.items():
        lines.append(f"{candidate_hash}:{count}")
    content = "\n".join(lines) + "\n"
    with open(VOTES_FILE, "w") as f:
        f.write(content)
    save_integrity(content)


def get_voted_ids():
    """Read the list of hashed voter IDs who have already voted."""
    with open(VOTED_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]


def add_voted_id(student_id):
    """Store the hashed student ID (never the actual ID)."""
    hashed_id = hash_student_id(student_id)
    with open(VOTED_FILE, "a") as f:
        f.write(f"{hashed_id}\n")


def has_already_voted(student_id):
    """Check if a student has already voted using hash comparison."""
    hashed_id = hash_student_id(student_id)
    return hashed_id in get_voted_ids()


def get_valid_ids():
    """Load valid student IDs from the registration file."""
    with open(STUDENT_IDS_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]


# ──────────────────────────────────────────────
# Secure Logging
# ──────────────────────────────────────────────

def log_vote(student_id, candidate_name):
    """
    Log vote activity using hashed values only.
    Neither real student ID nor candidate name appears in the log.
    """
    hashed_sid = hash_student_id(student_id)
    hashed_candidate = hash_candidate(candidate_name)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] voter={hashed_sid[:16]}... voted={hashed_candidate[:16]}...\n")


# ──────────────────────────────────────────────
# GUI — Vote Screen
# ──────────────────────────────────────────────

def vote_screen(sid):
    win = tk.Toplevel(root)
    win.title("Cast Vote — Secure Mode")
    win.geometry("600x350")
    win.configure(bg="white")

    tk.Label(win, text="🔒 Secure Voting", font=("Segoe UI", 14, "bold"),
             bg="white", fg="#2b6cb0").pack(pady=(15, 5))
    tk.Label(win, text="Select a candidate:", font=("Segoe UI", 11),
             bg="white").pack(pady=5)

    vote_var = tk.StringVar()
    for c in CANDIDATES:
        tk.Radiobutton(win, text=c, variable=vote_var, value=c,
                       font=("Segoe UI", 11), bg="white").pack(anchor="w", padx=50)

    def submit_vote():
        choice = vote_var.get()
        if not choice:
            messagebox.showwarning("No Selection", "Please select a candidate.")
            return

        if not messagebox.askyesno("Confirm", f"Confirm your vote for {choice}?"):
            return

        # Read current votes (with integrity verification)
        votes = get_votes()
        if votes is None:
            win.destroy()
            return  # Integrity failure — abort

        # Increment vote using the candidate's hash
        candidate_hash = CANDIDATE_NAME_TO_HASH[choice]
        if candidate_hash not in votes:
            messagebox.showerror("Error", "Candidate hash not found in database.")
            return

        votes[candidate_hash] += 1
        save_votes(votes)

        # Record hashed voter ID
        add_voted_id(sid)

        # Secure audit log
        log_vote(sid, choice)

        messagebox.showinfo("Success",
                            f"Vote cast for {choice}.\n\n"
                            f"Your vote is stored as:\n{candidate_hash[:32]}...")
        win.destroy()

    tk.Button(win, text="Submit Vote", command=submit_vote,
              bg="#2b6cb0", fg="white", font=("Segoe UI", 10),
              relief="flat", padx=10, pady=5).pack(pady=20)


# ──────────────────────────────────────────────
# GUI — Student Login
# ──────────────────────────────────────────────

def student_login():
    win = tk.Toplevel(root)
    win.title("Student Login")
    win.geometry("420x220")
    win.configure(bg="white")

    tk.Label(win, text="Enter Student ID:", font=("Segoe UI", 10),
             bg="white").pack(pady=10)

    entry = tk.Entry(win, font=("Segoe UI", 10))
    entry.pack(pady=5)

    def check_id():
        sid = entry.get().strip()
        if not sid:
            messagebox.showwarning("Empty", "Please enter your Student ID.")
            return
        if sid not in get_valid_ids():
            messagebox.showerror("Invalid", "Student ID not recognised.")
            return
        if has_already_voted(sid):
            messagebox.showinfo("Already Voted",
                                "You have already voted.\nOne vote per student is enforced.")
            return

        win.destroy()
        vote_screen(sid)

    tk.Button(win, text="Login", command=check_id, bg="#2b6cb0", fg="white",
              font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=10)


# ──────────────────────────────────────────────
# GUI — Admin Login
# ──────────────────────────────────────────────

def admin_login():
    win = tk.Toplevel(root)
    win.title("Admin Login")
    win.geometry("400x250")
    win.configure(bg="white")

    tk.Label(win, text="Enter Admin Password:", font=("Segoe UI", 10),
             bg="white").pack(pady=10)
    entry = tk.Entry(win, show="*", font=("Segoe UI", 10))
    entry.pack(pady=5)

    def toggle_pw():
        if entry.cget("show") == "*":
            entry.config(show="")
            toggle_btn.config(text="Hide")
        else:
            entry.config(show="*")
            toggle_btn.config(text="Show")

    toggle_btn = tk.Button(win, text="Show", command=toggle_pw,
                           bg="#2b6cb0", fg="white", font=("Segoe UI", 9), relief="flat")
    toggle_btn.pack(pady=5)

    def verify():
        if entry.get() == ADMIN_PASSWORD:
            win.destroy()
            admin_panel()
        else:
            messagebox.showerror("Error", "Incorrect password.")

    tk.Button(win, text="Login", command=verify, bg="#2b6cb0", fg="white",
              font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=10)


# ──────────────────────────────────────────────
# GUI — Admin Panel
# ──────────────────────────────────────────────

def admin_panel():
    win = tk.Toplevel(root)
    win.title("Admin Panel — Secure")
    win.geometry("550x500")
    win.configure(bg="white")

    tk.Label(win, text="🔐 Admin Panel", font=("Segoe UI", 14, "bold"),
             bg="white", fg="#2b6cb0").pack(pady=15)

    actions = [
        ("View Results", show_results),
        ("View Winner", show_winner),
        ("Verify Integrity", verify_integrity_ui),
        ("Show Audit Log", show_log),
        ("Reset Election", reset_data),
    ]

    for text, func in actions:
        if "Reset" in text:
            color = "#c0392b"
        elif "Integrity" in text:
            color = "#27ae60"
        else:
            color = "#2b6cb0"
        tk.Button(win, text=text, command=func, bg=color, fg="white",
                  font=("Segoe UI", 10), relief="flat", padx=10, pady=6,
                  width=30).pack(pady=8)


# ──────────────────────────────────────────────
# Admin Features
# ──────────────────────────────────────────────

def show_results():
    """Display results by resolving hashes to candidate names at runtime."""
    votes = get_votes()
    if votes is None:
        return

    lines = []
    for candidate_hash, count in votes.items():
        name = CANDIDATE_HASH_MAP.get(candidate_hash, f"Unknown ({candidate_hash[:16]}...)")
        lines.append(f"{name}: {count} vote(s)")

    total = sum(votes.values())
    lines.append(f"\n{'─' * 30}")
    lines.append(f"Total votes cast: {total}")

    messagebox.showinfo("Election Results", "\n".join(lines))


def show_winner():
    """Determine winner using hashed vote data."""
    votes = get_votes()
    if votes is None:
        return

    if not any(votes.values()):
        messagebox.showinfo("No Votes", "No votes have been cast yet.")
        return

    max_votes = max(votes.values())
    winner_hashes = [h for h, v in votes.items() if v == max_votes]
    winner_names = [
        CANDIDATE_HASH_MAP.get(h, f"Unknown ({h[:16]}...)")
        for h in winner_hashes
    ]

    if len(winner_names) == 1:
        result = f"🏆 The winner is: {winner_names[0]} with {max_votes} vote(s)"
    else:
        result = f"🤝 Tie between: {', '.join(winner_names)} with {max_votes} vote(s) each"

    messagebox.showinfo("Winner", result)


def verify_integrity_ui():
    """Admin tool to manually verify vote database integrity."""
    raw = get_votes_raw()
    if verify_integrity(raw):
        messagebox.showinfo(
            "Integrity Check ✅",
            "Vote database integrity verified.\n\n"
            "HMAC signature matches — no tampering detected."
        )
    else:
        messagebox.showerror(
            "Integrity Check ❌",
            "INTEGRITY VIOLATION DETECTED!\n\n"
            "The votes file has been modified outside the application.\n"
            "The election may be compromised."
        )


def show_log():
    """Show the secure audit log (contains only hashed values)."""
    if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
        messagebox.showinfo("Audit Log", "No voting activity recorded.")
        return

    with open(LOG_FILE, "r") as f:
        data = f.read()

    win = tk.Toplevel(root)
    win.title("Secure Audit Log")
    win.geometry("650x400")
    win.configure(bg="white")

    tk.Label(win, text="🔍 Secure Audit Log",
             font=("Segoe UI", 12, "bold"), bg="white", fg="#2b6cb0").pack(pady=10)
    tk.Label(win, text="(All values are SHA-256 hashed — no plaintext stored)",
             font=("Segoe UI", 9), bg="white", fg="#888").pack()

    text = tk.Text(win, wrap="word", font=("Consolas", 9), bg="#f5f5f5")
    text.insert("1.0", data)
    text.config(state="disabled")
    text.pack(padx=10, pady=10, fill="both", expand=True)


def reset_data():
    """Reset all election data and regenerate integrity HMAC."""
    if messagebox.askyesno("Reset", "Are you sure you want to reset ALL election data?\n\n"
                                     "This will clear all votes, voter records, and logs."):
        # Recreate votes file with hashed candidate names
        lines = []
        for c in CANDIDATES:
            h = hash_candidate(c)
            lines.append(f"{h}:0")
        content = "\n".join(lines) + "\n"
        with open(VOTES_FILE, "w") as f:
            f.write(content)
        save_integrity(content)

        open(VOTED_FILE, "w").close()
        open(LOG_FILE, "w").close()
        messagebox.showinfo("Reset", "Election data has been securely cleared.")


# ──────────────────────────────────────────────
# Main Application
# ──────────────────────────────────────────────

init_files()

root = tk.Tk()
root.title("🔒 Secure Student Voting System")
root.geometry("600x420")
root.configure(bg="#f5f5f5")

frame = tk.Frame(root, bg="white", bd=1, relief="solid")
frame.pack(padx=30, pady=30, fill="both", expand=True)

tk.Label(frame, text="🔒 Secure Student Voting System",
         font=("Segoe UI", 16, "bold"), bg="white", fg="#2b6cb0").pack(pady=20)

tk.Label(frame, text="All votes are SHA-256 hashed with secure salt",
         font=("Segoe UI", 9), bg="white", fg="#888").pack()

tk.Button(frame, text="Vote", command=student_login, bg="#2b6cb0", fg="white",
          font=("Segoe UI", 10), relief="flat", width=30, pady=8).pack(pady=15)

tk.Label(frame, text="Admin Access", font=("Segoe UI", 12),
         bg="white", fg="#2d3748").pack(pady=10)

tk.Button(frame, text="Admin Panel", command=admin_login, bg="#2b6cb0", fg="white",
          font=("Segoe UI", 10), relief="flat", width=30, pady=8).pack(pady=5)

root.mainloop()
