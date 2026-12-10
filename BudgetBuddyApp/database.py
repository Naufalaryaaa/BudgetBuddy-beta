import hashlib
import os
import secrets
import sqlite3
from datetime import date, timedelta


def create_connection():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "budgetbuddy.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()
    return f"sha256${salt}${digest}"


def _verify_password(stored_password: str, provided_password: str) -> bool:
    if stored_password.startswith("sha256$"):
        parts = stored_password.split("$")
        if len(parts) == 3:
            _, salt, expected = parts
            actual = hashlib.sha256(f"{salt}:{provided_password}".encode("utf-8")).hexdigest()
            return secrets.compare_digest(expected, actual)
    return secrets.compare_digest(stored_password, provided_password)


def _column_exists(cursor, table_name: str, column_name: str) -> bool:
    cursor.execute(f"PRAGMA table_info({table_name})")
    return column_name in [row[1] for row in cursor.fetchall()]


def create_tables():
    conn = create_connection()
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            category TEXT,
            description TEXT,
            amount REAL,
            subcategory TEXT DEFAULT 'Hiburan & Lainnya',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            due_date TEXT,
            category TEXT,
            description TEXT,
            amount REAL,
            status TEXT NOT NULL DEFAULT 'Belum Lunas',
            paid_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    if not _column_exists(c, "transactions", "subcategory"):
        c.execute("ALTER TABLE transactions ADD COLUMN subcategory TEXT DEFAULT 'Hiburan & Lainnya'")
    if not _column_exists(c, "bills", "status"):
        c.execute("ALTER TABLE bills ADD COLUMN status TEXT NOT NULL DEFAULT 'Belum Lunas'")
    if not _column_exists(c, "bills", "paid_at"):
        c.execute("ALTER TABLE bills ADD COLUMN paid_at TEXT")

    conn.commit()
    conn.close()


# -------------------- USERS --------------------


def create_user(username: str, password: str):
    username = username.strip()
    if not username or not password:
        raise ValueError("Username dan password wajib diisi.")
    conn = create_connection()
    c = conn.cursor()
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, _hash_password(password)))
    user_id = c.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_user(username: str, password: str):
    conn = create_connection()
    c = conn.cursor()
    c.execute("SELECT id, username, password FROM users WHERE username = ?", (username.strip(),))
    row = c.fetchone()
    conn.close()
    if row and _verify_password(row["password"], password):
        return (row["id"], row["username"], row["password"])
    return None


def get_or_create_demo_user():
    conn = create_connection()
    c = conn.cursor()
    c.execute("SELECT id, username FROM users WHERE username = ?", ("demo",))
    row = c.fetchone()
    conn.close()

    if row:
        return (row["id"], row["username"])

    user_id = create_user("demo", "demo123")
    today = date.today()
    month_start = today.replace(day=1)

    sample_tx = [
        (month_start, "Pendapatan", "Gaji Bulanan", 8500000.0, "Gaji & Utama"),
        (min(today, month_start + timedelta(days=2)), "Pendapatan", "Project Freelance", 1500000.0, "Pemasukan Lainnya"),
        (min(today, month_start + timedelta(days=1)), "Pengeluaran", "Makan Siang & Kopi", 685000.0, "Makan & Harian"),
        (min(today, month_start + timedelta(days=3)), "Pengeluaran", "Belanja Mingguan", 540000.0, "Makan & Harian"),
        (min(today, month_start + timedelta(days=4)), "Pengeluaran", "Bensin & E-Money", 390000.0, "Transportasi"),
        (min(today, month_start + timedelta(days=5)), "Pengeluaran", "Token Listrik & Internet", 790000.0, "Tagihan & Utilitas"),
        (min(today, month_start + timedelta(days=6)), "Pengeluaran", "Bioskop & Langganan Musik", 325000.0, "Hiburan & Lainnya"),
    ]
    for tx_date, cat, desc, amt, subcat in sample_tx:
        add_transaction(user_id, tx_date.strftime("%Y-%m-%d"), cat, desc, amt, subcategory=subcat)

    sample_bills = [
        ((today + timedelta(days=3)).strftime("%Y-%m-%d"), "Tagihan & Utilitas", "Internet Fiber Rumah", 375000.0, "Belum Lunas"),
        ((today + timedelta(days=8)).strftime("%Y-%m-%d"), "Pendidikan", "Kursus Online Bulanan", 250000.0, "Belum Lunas"),
        ((today - timedelta(days=2)).strftime("%Y-%m-%d"), "Tagihan & Utilitas", "Iuran Air & Lingkungan", 180000.0, "Lunas"),
    ]
    for due, cat, desc, amt, status in sample_bills:
        bid = add_bill(user_id, due, cat, desc, amt)
        if status == "Lunas":
            toggle_bill_status(bid, user_id, "Lunas")

    return (user_id, "demo")


# -------------------- TRANSACTIONS --------------------


def add_transaction(user_id: int, tx_date, category: str, description: str, amount: float, subcategory: str = "Makan & Harian"):
    conn = create_connection()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO transactions (user_id, date, category, description, amount, subcategory)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, str(tx_date), category, description.strip(), float(amount), subcategory),
    )
    tx_id = c.lastrowid
    conn.commit()
    conn.close()
    return tx_id


def get_transactions(user_id: int):
    conn = create_connection()
    c = conn.cursor()
    c.execute(
        """
        SELECT
            id,
            user_id,
            date,
            category,
            description,
            amount,
            COALESCE(subcategory, 'Hiburan & Lainnya') AS subcategory
        FROM transactions
        WHERE user_id = ?
        ORDER BY date DESC, id DESC
        """,
        (user_id,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def delete_transaction(tx_id: int, user_id: int):
    conn = create_connection()
    c = conn.cursor()
    c.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id))
    conn.commit()
    conn.close()


# -------------------- BILLS --------------------


def add_bill(user_id: int, due_date, category: str, description: str, amount: float):
    conn = create_connection()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO bills (user_id, due_date, category, description, amount, status)
        VALUES (?, ?, ?, ?, ?, 'Belum Lunas')
        """,
        (user_id, str(due_date), category, description.strip(), float(amount)),
    )
    bill_id = c.lastrowid
    conn.commit()
    conn.close()
    return bill_id


def get_bills(user_id: int):
    conn = create_connection()
    c = conn.cursor()
    c.execute(
        """
        SELECT
            id,
            user_id,
            due_date,
            category,
            description,
            amount,
            COALESCE(status, 'Belum Lunas') AS status,
            paid_at
        FROM bills
        WHERE user_id = ?
        ORDER BY CASE WHEN COALESCE(status, 'Belum Lunas') = 'Belum Lunas' THEN 0 ELSE 1 END, due_date ASC, id DESC
        """,
        (user_id,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def toggle_bill_status(bill_id: int, user_id: int, new_status: str):
    conn = create_connection()
    c = conn.cursor()
    paid_at = date.today().strftime("%Y-%m-%d") if new_status == "Lunas" else None
    c.execute(
        "UPDATE bills SET status = ?, paid_at = ? WHERE id = ? AND user_id = ?",
        (new_status, paid_at, bill_id, user_id),
    )
    conn.commit()
    conn.close()


def delete_bill(bill_id: int, user_id: int):
    conn = create_connection()
    c = conn.cursor()
    c.execute("DELETE FROM bills WHERE id = ? AND user_id = ?", (bill_id, user_id))
    conn.commit()
    conn.close()


create_tables()
