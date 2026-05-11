# Password Manager

Encrypted local password vault with a master password. Built with Python standard library only.

## Files

```
password_manager/
├── app.py        # Server + all logic
├── index.html    # Browser UI
├── passwords.db  # SQLite database (auto-created on first run)
├── master.hash   # Stores master password hash (auto-created on setup)
└── README.md
```

## Run

```bash
python app.py
```

Then open: http://localhost:8003

## Features

- Set a master password (min 6 characters) on first run
- Add, view, copy, and delete password entries
- Passwords are XOR-encrypted with PBKDF2-derived keys and per-entry salts
- Built-in password generator (length, uppercase, digits, symbols)
- Master password is never stored — only its HMAC hash

## Requirements

Python 3.6+ — no external packages needed.
