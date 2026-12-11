import re
import bcrypt
from .storage import connect
from .audit import record

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,24}$")

class AppError(Exception):
    pass

def register(username, password):
    username = (username or "").strip()
    if not USERNAME_RE.fullmatch(username):
        raise AppError("Username must be 3–24 characters: letters, numbers, dot, dash or underscore.")
    if not password or len(password) < 8:
        raise AppError("Password must contain at least 8 characters.")
    if len(password) > 72:
        raise AppError("Password must be 72 characters or fewer (bcrypt limit).")
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO users(username, password_hash) VALUES (?, ?)",
                (username, hashed)
            )
        record("register", username)
        return {"ok": True, "message": "Account created. You can now log in."}
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            raise AppError("That username is already taken.")
        raise

def login(username, password):
    username = (username or "").strip()
    with connect() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,)
        ).fetchone()
    if not row or not bcrypt.checkpw((password or "").encode("utf-8"), row["password_hash"]):
        record("login_failed", username or "unknown")
        raise AppError("Incorrect username or password.")
    record("login_success", row["username"])
    return {"ok": True, "user": {"id": row["id"], "username": row["username"]}}

def users():
    with connect() as conn:
        rows = conn.execute("SELECT id, username FROM users ORDER BY username").fetchall()
    return [{"id": r["id"], "username": r["username"]} for r in rows]

def send_message(sender_id, recipient_username, body):
    body = (body or "").strip()
    recipient_username = (recipient_username or "").strip()
    if not body:
        raise AppError("Message cannot be empty.")
    if len(body) > 2000:
        raise AppError("Message is too long (maximum 2,000 characters).")
    with connect() as conn:
        sender = conn.execute("SELECT username FROM users WHERE id=?", (sender_id,)).fetchone()
        recipient = conn.execute(
            "SELECT id FROM users WHERE username=?", (recipient_username,)
        ).fetchone()
        if not sender:
            raise AppError("Please log in again.")
        if not recipient:
            raise AppError("No such user exists.")
        if recipient["id"] == sender_id:
            raise AppError("You cannot message yourself.")
        conn.execute(
            "INSERT INTO messages(sender_id, recipient_id, body) VALUES (?, ?, ?)",
            (sender_id, recipient["id"], body)
        )
    record("message_sent", sender["username"], "to=" + recipient_username)
    return {"ok": True, "message": "Message sent."}

def inbox(user_id, after_id=0):
    with connect() as conn:
        rows = conn.execute('''
            SELECT m.id, u.username AS sender, m.body, m.created_at
            FROM messages m JOIN users u ON u.id=m.sender_id
            WHERE m.recipient_id=? AND m.id>?
            ORDER BY m.id ASC LIMIT 100
        ''', (user_id, int(after_id))).fetchall()
    return [dict(r) for r in rows]

def history(user_id, other_username, limit=100):
    with connect() as conn:
        other = conn.execute("SELECT id FROM users WHERE username=?", (other_username,)).fetchone()
        if not other:
            raise AppError("No such user exists.")
        rows = conn.execute('''
            SELECT m.id, s.username AS sender, r.username AS recipient,
                   m.body, m.created_at
            FROM messages m
            JOIN users s ON s.id=m.sender_id
            JOIN users r ON r.id=m.recipient_id
            WHERE (m.sender_id=? AND m.recipient_id=?)
               OR (m.sender_id=? AND m.recipient_id=?)
            ORDER BY m.id DESC LIMIT ?
        ''', (user_id, other["id"], other["id"], user_id, limit)).fetchall()
    return [dict(r) for r in reversed(rows)]
