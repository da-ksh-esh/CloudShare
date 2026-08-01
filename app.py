import uuid
import random
import string
from flask import Flask, render_template, request, redirect, send_from_directory, url_for, session
import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "cloudshare_secret_key_change_me"

UPLOAD_FOLDER = "uploads"
DATABASE = "database.db"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_file_icon(filename):
    if not filename:
        return '📄'
    ext = os.path.splitext(filename)[1].lower()
    icons = {
        '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️', '.webp': '🖼️',
        '.mp4': '🎥', '.mov': '🎥', '.avi': '🎥', '.mkv': '🎥',
        '.mp3': '🎵', '.wav': '🎵', '.flac': '🎵',
        '.pdf': '📕',
        '.zip': '📦', '.rar': '📦', '.7z': '📦',
        '.txt': '📄', '.md': '📄', '.doc': '📄', '.docx': '📄'
    }
    return icons.get(ext, '📄')

def cleanup_expired_files():
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("SELECT id, filename FROM files WHERE expires_at IS NOT NULL AND expires_at < ?", (now,))
        expired = cursor.fetchall()
        for fid, filename in expired:
            if filename:
                filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                try:
                    if os.path.exists(filepath):
                        os.remove(filepath)
                except Exception as e:
                    print(f"Error removing expired file {filepath}: {e}")
            try:
                cursor.execute("DELETE FROM files WHERE id = ?", (fid,))
            except Exception as e:
                print(f"Error deleting expired file record {fid}: {e}")
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error in cleanup_expired_files: {e}")

def generate_pin():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def get_current_devices(conn):
    if "device_id" not in session:
        session["device_id"] = generate_pin()
    my_pin = session["device_id"]
    cursor = conn.cursor()
    cursor.execute("""
        SELECT device_b FROM sync_links WHERE device_a = ?
        UNION
        SELECT device_a FROM sync_links WHERE device_b = ?
    """, (my_pin, my_pin))
    linked = [row[0] for row in cursor.fetchall()]
    return [my_pin] + linked

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            size INTEGER,
            upload_time TEXT,
            share_id TEXT,
            device_id TEXT,
            expires_at TEXT
        )""")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sync_links (
            device_a TEXT,
            device_b TEXT,
            UNIQUE(device_a, device_b)
        )""")
    cursor.execute("PRAGMA table_info(files)")
    columns = [col[1] for col in cursor.fetchall()]
    if "share_id" not in columns:
        cursor.execute("ALTER TABLE files ADD COLUMN share_id TEXT")
        cursor.execute("SELECT id FROM files WHERE share_id IS NULL")
        rows = cursor.fetchall()
        for row in rows:
            cursor.execute("UPDATE files SET share_id = ? WHERE id = ?", (uuid.uuid4().hex[:12], row[0]))
    if "device_id" not in columns:
        cursor.execute("ALTER TABLE files ADD COLUMN device_id TEXT")
    if "expires_at" not in columns:
        cursor.execute("ALTER TABLE files ADD COLUMN expires_at TEXT")
        future = (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("UPDATE files SET expires_at = ? WHERE expires_at IS NULL", (future,))
    cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_files_share_id ON files(share_id)")
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET"])
def home():
    cleanup_expired_files()
    conn = sqlite3.connect(DATABASE)
    devices = get_current_devices(conn)
    search_query = request.args.get("search", "")
    cursor = conn.cursor()
    query = "SELECT id, filename, size, upload_time, share_id, device_id FROM files WHERE (device_id IN ({seq}))".format(
        seq=','.join(['?'] * len(devices))
    )
    params = list(devices)
    if search_query:
        query += " AND filename LIKE ?"
        params.append('%' + search_query + '%')
    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    files = []
    for row in rows:
        file_list = list(row)
        file_list.append(get_file_icon(row[1])) 
        files.append(file_list)
    my_pin = session["device_id"]
    cursor.execute("""
        SELECT device_b FROM sync_links WHERE device_a = ?
        UNION
        SELECT device_a FROM sync_links WHERE device_b = ?
    """, (my_pin, my_pin))
    linked_devices = [row[0] for row in cursor.fetchall()]
    conn.close()
    return render_template(
        "index.html",
        files=files,
        search_query=search_query,
        device_id=my_pin,
        linked_devices=linked_devices
    )

@app.route("/sync", methods=["POST"])
def sync_device():
    target_pin = request.form.get("pin", "").upper().strip()
    if "device_id" not in session:
        session["device_id"] = generate_pin()
    my_pin = session["device_id"]
    if target_pin and target_pin != my_pin:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 1 FROM sync_links 
            WHERE (device_a = ? AND device_b = ?) 
               OR (device_a = ? AND device_b = ?)
        """, (my_pin, target_pin, target_pin, my_pin))
        if not cursor.fetchone():
            try:
                cursor.execute("INSERT INTO sync_links (device_a, device_b) VALUES (?, ?)", (my_pin, target_pin))
                conn.commit()
            except sqlite3.IntegrityError:
                pass
        conn.close()
    return redirect(url_for("home"))

@app.route("/unsync/<pin>")
def unsync_device(pin):
    my_pin = session.get("device_id")
    if my_pin:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM sync_links 
            WHERE (device_a = ? AND device_b = ?) 
            OR (device_a = ? AND device_b = ?)
        """, (my_pin, pin, pin, my_pin))
        conn.commit()
        conn.close()
    return redirect(url_for("home"))

@app.route("/download/<share_id>")
def download_file(share_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, filename, expires_at FROM files WHERE share_id=?", (share_id,))
    result = cursor.fetchone()
    if result:
        fid, filename, expires_at = result
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if expires_at and expires_at < now:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception:
                pass
            cursor.execute("DELETE FROM files WHERE id=?", (fid,))
            conn.commit()
            conn.close()
            return "File has expired", 410

        conn.close()
        return send_from_directory(
            app.config["UPLOAD_FOLDER"],
            filename,
            as_attachment=True
        )
    conn.close()
    return "File not found", 404

@app.route("/delete/<int:file_id>")
def delete_file(file_id):
    conn = sqlite3.connect(DATABASE)
    devices = get_current_devices(conn)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT filename FROM files WHERE id=? AND device_id IN ({seq})".format(
            seq=','.join(['?'] * len(devices))
        ),
        [file_id] + list(devices)
    )
    result = cursor.fetchone()
    if result:
        filename = result[0]
        if filename:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception as e:
                print(f"Error removing file {filepath}: {e}")
        cursor.execute("DELETE FROM files WHERE id=?", (file_id,))
        conn.commit()
    conn.close()
    return redirect(url_for("home"))

@app.route("/upload", methods=["GET", "POST"])
def upload():
    conn = sqlite3.connect(DATABASE)
    devices = get_current_devices(conn)
    conn.close()
    if request.method == "POST":
        file = request.files.get("file")
        if file and file.filename:
            raw_filename = file.filename
            sec_filename = secure_filename(raw_filename)
            orig_base, orig_ext = os.path.splitext(raw_filename)
            sec_base, sec_ext = os.path.splitext(sec_filename)

            ext = orig_ext if orig_ext else sec_ext
            if sec_filename == orig_ext.lstrip(".") or not sec_base or sec_base.startswith("."):
                base = f"file_{uuid.uuid4().hex[:8]}"
            else:
                base = sec_base

            counter = 1
            new_filename = f"{base}{ext}"
            while os.path.exists(os.path.join(app.config["UPLOAD_FOLDER"], new_filename)):
                new_filename = f"{base}_{counter}{ext}"
                counter += 1
            filename = new_filename
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)
            size = os.path.getsize(filepath)
            share_id = uuid.uuid4().hex[:12]
            expires_at = (datetime.now() + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO files(filename, size, upload_time, share_id, device_id, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                filename,
                size,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                share_id,
                session["device_id"],
                expires_at
            ))
            conn.commit()
            conn.close()
            return redirect(url_for("home"))
    return render_template("upload.html")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
