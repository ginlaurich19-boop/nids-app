from style import apply_style, hero
import sqlite3, hashlib, hmac, os, re
import streamlit as st

DB = "users.db"

def _conn():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL,
        salt BLOB NOT NULL,
        pw_hash BLOB NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return conn

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)

def register_user(username, email, password, confirm):
    username = username.strip().lower()
    email = email.strip()
    if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
        return False, "Username must be 3-20 characters (letters, numbers, underscore)."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if password != confirm:
        return False, "Passwords do not match."
    salt = os.urandom(16)
    try:
        with _conn() as c:
            c.execute(
                "INSERT INTO users (username, email, salt, pw_hash) VALUES (?, ?, ?, ?)",
                (username, email, salt, _hash(password, salt)),
            )
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Account created. You can now log in."

def check_login(username, password):
    row = _conn().execute(
        "SELECT salt, pw_hash FROM users WHERE username = ?",
        (username.strip().lower(),),
    ).fetchone()
    if not row:
        return False
    return hmac.compare_digest(_hash(password, row[0]), row[1])

def require_login():
    """Call this near the top of every page. Stops the page unless logged in."""
    apply_style()
    st.sidebar.markdown("### 🛡️ NIDS")

    if st.session_state.get("user"):
        st.sidebar.write(f"Logged in as **{st.session_state['user']}**")
        if st.sidebar.button("Log out"):
            st.session_state.pop("user", None)
            st.rerun()
        return

    hero("🛡️ Network Intrusion Detection System",
         "Identify suspicious network activity with machine learning.")
    _, center, _ = st.columns([1, 2, 1])
    with center:
        tab_login, tab_reg = st.tabs(["Log in", "Register"])

        with tab_login:
            with st.form("login_form"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                if st.form_submit_button("Log in", use_container_width=True):
                    if check_login(u, p):
                        st.session_state["user"] = u.strip().lower()
                        st.rerun()
                    else:
                        st.error("Incorrect username or password.")

        with tab_reg:
            with st.form("register_form"):
                ru = st.text_input("Choose a username")
                re_mail = st.text_input("Email")
                rp = st.text_input("Password (min. 8 characters)", type="password")
                rc = st.text_input("Confirm password", type="password")
                if st.form_submit_button("Create account", use_container_width=True):
                    ok, msg = register_user(ru, re_mail, rp, rc)
                    (st.success if ok else st.error)(msg)

    st.stop()