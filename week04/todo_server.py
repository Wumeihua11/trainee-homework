import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

DB_FILE = "todos.db"

def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect_db()
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
            )
            """
        )
    conn.close()

def row_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"])
    }

class TodoHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path != "/todos":
            self.send_json(404, {"error": "没有这个接口"})
            return

        params = parse_qs(parsed.query)
        keyword = params.get("q", [None])[0]

        conn = connect_db()

        if keyword is None:
            rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
        else:
            rows = conn.execute("SELECT * FROM todos WHERE title LIKE ? order by id",(f"%{keyword}%",),).fetchall()
        conn.close()

        todos = [row_to_dict(row) for row in rows]

        if keyword is not None and not todos:
            self.send_json(404, {"error": "没有匹配的待办"})
            return
        self.send_json(200, todos)

    def do_POST(self):
            parsed = urlparse(self.path)

            if parsed.path != "/todos":
                self.send_json(404, {"error": "没有这个接口"})
                return

            length = int(self.headers.get("content-length", 0))
            raw = self.rfile.read(length)

            try:
                data = json.loads(raw)
            except (json.JSONDecodeError, UnicodeDecodeError):
                self.send_json(400, {"error": "请求不是合法的JSON"})
                return

            if (
                not isinstance(data, dict)
                or not isinstance(data.get("title"), str)
                or not data["title"].strip()
            ):
                self.send_json(400, {"error": "需要 {\"title\": \"待办内容\"} 这样的 JSON"})
                return

            conn = connect_db()

            with conn:
                cur = conn.execute(
                    "INSERT INTO todos (title) VALUES (?)", (data["title"].strip(),)
                )
                row = conn.execute(
                    "SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)
                ).fetchone()

            conn.close()

            self.send_json(201, row_to_dict(row))

def main():
    init_db()
    server = HTTPServer(("127.0.0.1", 8000), TodoHandler)
    print("服务已启动：http://127.0.0.1:8000")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
        server.server_close()

if __name__ == "__main__":
    main()