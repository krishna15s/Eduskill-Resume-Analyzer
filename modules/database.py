"""SQLite storage for users and analysis history. Passwords are salted and hashed."""
import hashlib
import hmac
import os
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "eduskill.db"


def _run(sql, args=()):
    path = Path(os.environ.get("EDUSKILL_DB", DB_PATH))
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS users"
                           "(email TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
        connection.execute("CREATE TABLE IF NOT EXISTS history"
                           "(email TEXT, filename TEXT, role TEXT, score INTEGER,"
                           " created TEXT DEFAULT CURRENT_TIMESTAMP)")
        return connection.execute(sql, args).fetchall()


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def register(email, password):
    salt = os.urandom(16)
    try:
        _run("INSERT INTO users VALUES (?, ?, ?)", (email, salt, _hash(password, salt)))
    except sqlite3.IntegrityError:
        return False
    return True


def login(email, password):
    rows = _run("SELECT salt, hash FROM users WHERE email = ?", (email,))
    return bool(rows) and hmac.compare_digest(_hash(password, rows[0][0]), rows[0][1])


def save_analysis(email, filename, role, score):
    _run("INSERT INTO history(email, filename, role, score) VALUES (?, ?, ?, ?)",
         (email, filename, role, score))


def history(email):
    return _run("SELECT created, filename, role, score FROM history"
                " WHERE email = ? ORDER BY rowid DESC", (email,))
