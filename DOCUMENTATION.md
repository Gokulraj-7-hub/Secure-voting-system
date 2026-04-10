# 🔒 Secure Digital Voting System — Complete Documentation

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Security Requirements](#3-security-requirements)
4. [System Architecture](#4-system-architecture)
5. [File Structure](#5-file-structure)
6. [Modules & Functions — Detailed Breakdown](#6-modules--functions--detailed-breakdown)
7. [Security Implementation Details](#7-security-implementation-details)
8. [Data Flow Diagrams](#8-data-flow-diagrams)
9. [Database Format (Before vs After)](#9-database-format-before-vs-after)
10. [How to Run](#10-how-to-run)
11. [User Guide](#11-user-guide)
12. [Libraries Used](#12-libraries-used)
13. [Testing & Verification](#13-testing--verification)
14. [Future Enhancements](#14-future-enhancements)

---

## 1. Project Overview

The **Secure Digital Voting System** is a Python-based desktop application that allows students to cast votes for candidates in a student election. The system uses **tkinter** for the graphical user interface and implements **SHA-256 cryptographic hashing** with a **secure salt** to ensure that no sensitive data (candidate names, student IDs) is ever stored in plaintext in the database files.

**Key Objective:** Transform a basic plaintext voting system into a cryptographically secured system that prevents vote tampering, ensures voter anonymity in stored data, and enforces one-vote-per-user.

---

## 2. Problem Statement

The original voting system (`voting.py`) had the following security vulnerabilities:

| Vulnerability | Description |
|---|---|
| **Plaintext Votes** | Candidate names stored directly in `votes.txt` (e.g., `Alice:3`) |
| **Plaintext Voter IDs** | Student IDs stored directly in `voted.txt` |
| **No Tamper Detection** | Anyone could edit `votes.txt` to change vote counts |
| **Plaintext Logs** | Audit log revealed who voted for whom |
| **No Salt Protection** | If hashing were added, it would be vulnerable to rainbow table attacks |

**Goal:** Eliminate all plaintext storage and add integrity verification.

---

## 3. Security Requirements

| # | Requirement | Status |
|---|---|:---:|
| 1 | SHA-256 hashing of candidate votes before storing | ✅ Implemented |
| 2 | Database should never store candidate names directly | ✅ Implemented |
| 3 | Each vote stored as hashed value | ✅ Implemented |
| 4 | Prevent vote tampering by verifying stored hash integrity | ✅ Implemented |
| 5 | Maintain vote counting logic using hashed comparisons | ✅ Implemented |
| 6 | Add secure salt value for extra protection | ✅ Implemented |
| 7 | Ensure one user can vote only once | ✅ Implemented |

---

## 4. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    SECURE VOTING SYSTEM                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────────┐    ┌──────────────┐  │
│  │   Student     │    │   Cryptographic  │    │   Admin      │  │
│  │   Login       │───▶│   Engine         │◀───│   Panel      │  │
│  │   Module      │    │                  │    │   Module     │  │
│  └──────────────┘    │  • SHA-256 Hash   │    └──────────────┘  │
│                      │  • Salt Manager   │                      │
│  ┌──────────────┐    │  • HMAC Verify    │    ┌──────────────┐  │
│  │   Vote       │───▶│  • ID Hashing    │───▶│   Secure     │  │
│  │   Screen     │    │                  │    │   Storage    │  │
│  │   Module     │    └──────────────────┘    │   Layer      │  │
│  └──────────────┘                            └──────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    DATA FILES                             │  │
│  │  votes_secure.txt │ voted_secure.txt │ log_secure.txt    │  │
│  │  salt.key         │ integrity.hmac   │ student_ids.txt   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. File Structure

```
Python_project--main/
│
├── voting.py                 # Original voting system (UNCHANGED)
├── secure_voting.py          # 🔒 NEW — Secure voting system
├── DOCUMENTATION.md          # 📄 This documentation file
│
├── student_ids.txt           # Registered student IDs (73152426001–73152426063)
│
├── votes_secure.txt          # 🔐 Hashed vote counts (NO plaintext names)
├── voted_secure.txt          # 🔐 Hashed voter IDs (NO real student IDs)
├── log_secure.txt            # 🔐 Audit log with hashed values only
├── salt.key                  # 🔑 256-bit cryptographic salt
├── integrity.hmac            # 🛡️ HMAC-SHA256 signature for tamper detection
│
├── votes.txt                 # Old plaintext votes (from original system)
├── voted.txt                 # Old plaintext voted list
├── log.txt                   # Old plaintext log
│
├── final document.pdf        # Project document
└── votingppt.pdf             # Project presentation
```

---

## 6. Modules & Functions — Detailed Breakdown

### 6.1 Imports

```python
import tkinter as tk          # GUI framework
from tkinter import messagebox # Dialog boxes
import os                      # File operations
import hashlib                 # SHA-256 hashing
import hmac                    # HMAC integrity verification
import secrets                 # Cryptographic random salt generation
from datetime import datetime  # Timestamps for audit log
```

---

### 6.2 Configuration Constants

```python
CANDIDATES = ["Alice", "Bob", "Charlie"]    # Candidate list (in-memory only)
VOTES_FILE = "votes_secure.txt"             # Stores hashed vote counts
VOTED_FILE = "voted_secure.txt"             # Stores hashed voter IDs
STUDENT_IDS_FILE = "student_ids.txt"        # Valid student ID registry
LOG_FILE = "log_secure.txt"                 # Secure audit log
SALT_FILE = "salt.key"                      # Cryptographic salt storage
INTEGRITY_FILE = "integrity.hmac"           # HMAC tamper-detection signature
ADMIN_PASSWORD = "1718"                     # Admin login password
```

---

### 6.3 Cryptographic Utility Functions

#### `load_or_create_salt()`
- **Purpose:** Generate or load a 256-bit cryptographic salt
- **Logic:** If `salt.key` exists, load it. Otherwise, generate a new random salt using `secrets.token_hex(32)` and save it.
- **Why:** The salt ensures that even if two voting systems use the same candidate names, their hashes will be different. Prevents rainbow table attacks.

```python
def load_or_create_salt():
    if os.path.exists(SALT_FILE):
        with open(SALT_FILE, "r") as f:
            return f.read().strip()
    else:
        salt = secrets.token_hex(32)  # 256-bit salt
        with open(SALT_FILE, "w") as f:
            f.write(salt)
        return salt
```

#### `hash_value(value)`
- **Purpose:** Core hashing function — generates salted SHA-256 hash
- **Input:** Any string value
- **Output:** 64-character hexadecimal hash string
- **Formula:** `SHA-256(salt + ":" + value)`

```python
def hash_value(value):
    salted = f"{SALT}:{value}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()
```

#### `hash_candidate(candidate_name)`
- **Purpose:** Hash a candidate name with domain prefix
- **Formula:** `SHA-256(salt + ":candidate:" + name)`
- **Example:** `hash_candidate("Alice")` → `8a7a2a04eed047f8...`

#### `hash_student_id(student_id)`
- **Purpose:** Hash a student ID with domain prefix
- **Formula:** `SHA-256(salt + ":voter:" + student_id)`
- **Example:** `hash_student_id("73152426001")` → `f3a8c9d1e2b74f60...`

> **Why domain prefixes?** Using `"candidate:"` and `"voter:"` prefixes prevents hash collisions between candidate names and student IDs. Without this, if a candidate's name happened to match a student ID, their hashes would be identical.

#### `compute_integrity_hmac(data)`
- **Purpose:** Compute HMAC-SHA256 signature over vote data
- **Key:** Uses the salt as the HMAC key
- **Why HMAC instead of plain hash?** HMAC is specifically designed for message authentication and is resistant to length-extension attacks.

```python
def compute_integrity_hmac(data):
    return hmac.new(
        SALT.encode("utf-8"),
        data.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
```

#### `save_integrity(votes_content)`
- **Purpose:** Store the HMAC signature after every write to the votes file
- **Called by:** `save_votes()` and `init_files()`

#### `verify_integrity(votes_content)`
- **Purpose:** Compare stored HMAC against computed HMAC
- **Returns:** `True` if data is untampered, `False` if modified
- **Uses:** `hmac.compare_digest()` for timing-safe comparison (prevents timing attacks)

```python
def verify_integrity(votes_content):
    if not os.path.exists(INTEGRITY_FILE):
        return True  # First run — no HMAC yet
    with open(INTEGRITY_FILE, "r") as f:
        stored_mac = f.read().strip()
    expected_mac = compute_integrity_hmac(votes_content)
    return hmac.compare_digest(stored_mac, expected_mac)
```

---

### 6.4 Runtime Hash Mapping

```python
# Build a lookup table: hash → candidate name (kept in memory only)
CANDIDATE_HASH_MAP = {hash_candidate(c): c for c in CANDIDATES}
# Reverse lookup: candidate name → hash
CANDIDATE_NAME_TO_HASH = {c: hash_candidate(c) for c in CANDIDATES}
```

- These dictionaries exist **only in RAM** during program execution
- They are **never written to any file**
- Used by the admin panel to display human-readable results

---

### 6.5 File Initialisation — `init_files()`

Creates all necessary data files on first run:

| File | Initial Content |
|---|---|
| `votes_secure.txt` | Three lines of `<candidate_hash>:0` |
| `voted_secure.txt` | Empty file |
| `student_ids.txt` | IDs from 73152426001 to 73152426063 |
| `log_secure.txt` | Empty file |
| `integrity.hmac` | HMAC of initial votes content |

---

### 6.6 Secure Storage Operations

#### `get_votes()`
1. Reads `votes_secure.txt` raw content
2. **Verifies HMAC integrity** — if tampered, shows SECURITY ALERT and returns `None`
3. Parses `hash:count` format into dictionary
4. Returns `{candidate_hash: vote_count}`

#### `save_votes(votes)`
1. Writes `hash:count` lines to `votes_secure.txt`
2. **Recomputes and saves HMAC** signature to `integrity.hmac`

#### `add_voted_id(student_id)`
1. Hashes the student ID using `hash_student_id()`
2. Appends the **hash** (not the real ID) to `voted_secure.txt`

#### `has_already_voted(student_id)`
1. Hashes the input student ID
2. Checks if that hash exists in `voted_secure.txt`
3. Returns `True`/`False`

#### `log_vote(student_id, candidate_name)`
1. Hashes both the student ID and candidate name
2. Writes only **truncated hashes** (first 16 characters) to the audit log
3. Format: `[timestamp] voter=abc123... voted=def456...`

---

### 6.7 GUI Modules

#### Student Login Flow
```
student_login() → check_id() → vote_screen(sid) → submit_vote()
```

1. Student enters ID → validated against `student_ids.txt`
2. Hashed ID checked against `voted_secure.txt` for duplicate prevention
3. Candidate selection → vote confirmed via dialog
4. Vote stored as hash increment → voter ID hashed and recorded

#### Admin Login Flow
```
admin_login() → verify() → admin_panel() → [action]
```

Admin panel provides 5 actions:

| Button | Function | Description |
|---|---|---|
| View Results | `show_results()` | Resolves hashes to names at runtime, displays counts |
| View Winner | `show_winner()` | Finds max vote count, resolves winner name(s) |
| Verify Integrity | `verify_integrity_ui()` | Manually checks HMAC against votes file |
| Show Audit Log | `show_log()` | Displays the hashed audit log in a scrollable window |
| Reset Election | `reset_data()` | Clears all votes, voter records, logs; regenerates HMAC |

---

## 7. Security Implementation Details

### 7.1 SHA-256 Hashing

**SHA-256** (Secure Hash Algorithm 256-bit) produces a 64-character hexadecimal output from any input. It is:
- **One-way:** Cannot reverse a hash to get the original value
- **Deterministic:** Same input always produces same hash
- **Collision-resistant:** Extremely unlikely for two different inputs to produce the same hash

**Application:** Every candidate name and student ID is hashed before storage.

### 7.2 Salt Protection

**What is a salt?**
A random value prepended to data before hashing. This ensures:
- Same candidate name in different elections produces different hashes
- Prevents **rainbow table attacks** (precomputed hash dictionaries)

**Implementation:**
```
Hash = SHA-256( "d9ae69dbbc08f80a..." + ":" + "candidate:Alice" )
                ↑ 256-bit salt                  ↑ domain-prefixed value
```

**Salt generation:** Uses Python's `secrets.token_hex(32)` — cryptographically secure random number generator.

### 7.3 HMAC Integrity Verification

**What is HMAC?**
Hash-based Message Authentication Code — a mechanism to verify both integrity and authenticity of data.

**How it works in this system:**
1. After every vote, compute `HMAC-SHA256(salt_key, votes_file_content)`
2. Store the result in `integrity.hmac`
3. Before reading votes, recompute HMAC and compare with stored value
4. If they differ → file was tampered with → **SECURITY ALERT**

**Why not just plain hash?**
HMAC uses a secret key (our salt), so an attacker who modifies `votes_secure.txt` cannot recompute the correct HMAC without knowing the salt.

### 7.4 Timing-Safe Comparison

```python
hmac.compare_digest(stored_mac, expected_mac)
```

This function compares two strings in **constant time**, preventing **timing attacks** where an attacker measures response time to guess correct characters.

### 7.5 Domain Separation

Candidate hashes use prefix `"candidate:"` and voter ID hashes use prefix `"voter:"`:
```python
hash_value(f"candidate:{candidate_name}")  # For candidates
hash_value(f"voter:{student_id}")          # For voter IDs
```
This prevents cross-domain hash collisions.

---

## 8. Data Flow Diagrams

### 8.1 Voting Flow

```
Student enters ID: "73152426001"
        │
        ▼
Validate against student_ids.txt ──── Invalid ──▶ Error message
        │
        ▼ (Valid)
Hash ID: SHA-256(salt + ":voter:73152426001")
        │
        ▼
Check voted_secure.txt for hash ──── Found ──▶ "Already voted"
        │
        ▼ (Not found)
Show candidate selection screen
        │
        ▼
Student selects "Alice" and confirms
        │
        ▼
Verify integrity (HMAC check) ──── FAIL ──▶ SECURITY ALERT
        │
        ▼ (PASS)
Hash candidate: SHA-256(salt + ":candidate:Alice") = "8a7a2a..."
        │
        ▼
Increment votes["8a7a2a..."]:0 → votes["8a7a2a..."]:1
        │
        ▼
Save votes_secure.txt + Recompute integrity.hmac
        │
        ▼
Append hash("73152426001") to voted_secure.txt
        │
        ▼
Append truncated hashes to log_secure.txt
        │
        ▼
"Vote cast successfully!"
```

### 8.2 Integrity Verification Flow

```
Admin clicks "Verify Integrity"
        │
        ▼
Read votes_secure.txt content
        │
        ▼
Compute HMAC-SHA256(salt, content) = expected_mac
        │
        ▼
Read integrity.hmac = stored_mac
        │
        ▼
hmac.compare_digest(stored_mac, expected_mac)
        │
   ┌────┴─────┐
   │           │
Match?      Mismatch?
   │           │
   ▼           ▼
"✅ No       "❌ INTEGRITY
tampering     VIOLATION
detected"     DETECTED!"
```

---

## 9. Database Format (Before vs After)

### votes.txt (BEFORE — Insecure)
```
Alice:3
Bob:5
Charlie:2
```
❌ Anyone can see candidate names and change vote counts

### votes_secure.txt (AFTER — Secure)
```
8a7a2a04eed047f8162897ff2996b5f854b41a6dd6af8e4a28cd5a6d3fd95e37:3
fbe8cf742ec38c09bcba2191a2ae0f772be7df7d44a4c6ec85fbd0d9aa5a1c2e:5
623f7b2d2a00a3385bf71113a6d6a57a943accf1998acbf796d9e2d810a6474e:2
```
✅ Candidate names hidden behind SHA-256 hashes

### voted.txt (BEFORE — Insecure)
```
73152426001
73152426005
73152426012
```
❌ Anyone can see which student IDs voted

### voted_secure.txt (AFTER — Secure)
```
f3a8c9d1e2b74f60a3b8c9d1e2b74f60a3b8c9d1e2b74f60a3b8c9d1e2b74f60
a1b2c3d4e5f6a7b8a1b2c3d4e5f6a7b8a1b2c3d4e5f6a7b8a1b2c3d4e5f6a7b8
d4e5f6a7b8c9d1e2d4e5f6a7b8c9d1e2d4e5f6a7b8c9d1e2d4e5f6a7b8c9d1e2
```
✅ Student IDs hashed — voter anonymity preserved

### log.txt (BEFORE — Insecure)
```
73152426001 voted for Alice at 2026-04-09 12:34:56
```
❌ Full plaintext — reveals who voted for whom

### log_secure.txt (AFTER — Secure)
```
[2026-04-09 12:34:56] voter=f3a8c9d1e2b74f60... voted=8a7a2a04eed047f8...
```
✅ Only truncated hashes — no plaintext data

---

## 10. How to Run

### Prerequisites
- **Python 3.6+** (uses `secrets` module introduced in Python 3.6)
- **tkinter** (included with standard Python installation on Windows)

### Command
```powershell
cd "c:\Users\gokul\Downloads\Python_project--main (1)\Python_project--main"
python secure_voting.py
```

### First Run
On first execution, the system automatically:
1. Generates a 256-bit cryptographic salt → `salt.key`
2. Creates `votes_secure.txt` with hashed candidate entries at zero votes
3. Computes initial HMAC signature → `integrity.hmac`
4. Creates empty `voted_secure.txt` and `log_secure.txt`
5. Creates `student_ids.txt` if not present (IDs 73152426001–73152426063)

---

## 11. User Guide

### 11.1 Student Voting
1. Click **"Vote"** on the main screen
2. Enter your Student ID (e.g., `73152426001`)
3. Select a candidate from the radio buttons
4. Click **"Submit Vote"**
5. Confirm your choice in the dialog
6. A success message shows your vote's hash representation

### 11.2 Admin Panel
1. Click **"Admin Panel"** on the main screen
2. Enter admin password: `1718`
3. Available actions:
   - **View Results** — See vote counts per candidate
   - **View Winner** — See the election winner or tie
   - **Verify Integrity** — Check if votes file was tampered with
   - **Show Audit Log** — View hashed voting activity
   - **Reset Election** — Clear all data and start fresh

---

## 12. Libraries Used

| Library | Module | Purpose | Built-in? |
|---|---|---|:---:|
| `tkinter` | `tk`, `messagebox` | GUI framework and dialog boxes | ✅ Yes |
| `hashlib` | `sha256` | SHA-256 cryptographic hashing | ✅ Yes |
| `hmac` | `new`, `compare_digest` | HMAC-SHA256 integrity verification | ✅ Yes |
| `secrets` | `token_hex` | Cryptographically secure random salt | ✅ Yes |
| `os` | `path`, `getsize` | File existence checks and size | ✅ Yes |
| `datetime` | `now`, `strftime` | Timestamps for audit logging | ✅ Yes |

> **Note:** No external packages need to be installed. All libraries are part of the Python standard library.

---

## 13. Testing & Verification

### Test 1: No Plaintext in Database
- ✅ `votes_secure.txt` contains only 64-character hex hashes, no candidate names
- ✅ `voted_secure.txt` contains only 64-character hex hashes, no student IDs
- ✅ `log_secure.txt` contains only truncated hashes, no plaintext

### Test 2: Salt Generation
- ✅ `salt.key` contains a 64-character hex string (256-bit)
- ✅ Generated using `secrets.token_hex(32)` — cryptographically secure

### Test 3: HMAC Integrity
- ✅ `integrity.hmac` created on first run
- ✅ Updated after every vote
- ✅ Manual edit of `votes_secure.txt` triggers SECURITY ALERT

### Test 4: One-Vote-Per-User
- ✅ First vote: accepted and hashed ID stored
- ✅ Second attempt with same ID: "Already Voted" message

### Test 5: Application Launch
- ✅ Launches without errors on Python 3.6+
- ✅ All GUI windows render correctly
- ✅ Admin panel functions work with hashed data

### Tamper Detection Test
To manually test tamper detection:
1. Run the application and cast a vote
2. Close the application
3. Open `votes_secure.txt` in a text editor
4. Change any vote count (e.g., change `:1` to `:99`)
5. Save and reopen the application
6. Try to view results or cast another vote
7. **Expected:** SECURITY ALERT — "Vote database integrity check FAILED!"

---

## 14. Future Enhancements

| Enhancement | Description |
|---|---|
| **Database Backend** | Replace text files with SQLite or PostgreSQL for production use |
| **Encryption at Rest** | Encrypt the votes file using AES-256 in addition to hashing |
| **Admin Password Hashing** | Hash the admin password instead of storing as plaintext constant |
| **Multi-factor Authentication** | Add OTP or email verification for student login |
| **Blockchain Ledger** | Store vote hashes in an append-only blockchain for auditability |
| **Network Support** | Enable remote voting over HTTPS with TLS encryption |
| **Rate Limiting** | Prevent brute-force attacks on student ID login |
| **Audit Export** | Export election results as signed PDF reports |

---

## Document Information

| Field | Value |
|---|---|
| **Project** | Secure Digital Voting System |
| **File** | `secure_voting.py` |
| **Language** | Python 3.6+ |
| **GUI Framework** | tkinter |
| **Hashing Algorithm** | SHA-256 with salt |
| **Integrity Check** | HMAC-SHA256 |
| **Author** | Student Project |
| **Date** | April 2026 |
| **Original System** | `voting.py` (preserved unchanged) |
