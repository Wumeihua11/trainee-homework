#第四周结业项目：待办清单服务

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from html import escape

DB_FILE = "todos.db"

#打开数据库，建立 Python 和 SQLite 之间的连接，并返回连接对象
def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

#启动时建表，已存在就不重建，这样重启的时候数据还在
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

#把数据库数据转化成字典
def row_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"])
    }

#创建HTTP请求处理类，每个HTTP请求都会交给这个类里的GET和POST方法处理
class TodoHandler(BaseHTTPRequestHandler):

    #把 Python 数据转换为 JSON，然后通过 HTTP 返回给客户端
    def send_json(self, status_code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # 返回 HTML 页面
    def send_html(self, status_code, page):
        body = page.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # 把数据库里的待办拼成一张 HTML 表格
    def render_table(self):
        conn = connect_db()
        rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
        conn.close()
        todos = [row_to_dict(row) for row in rows]
        rows_html = ""
        for t in todos:
            done = "是" if t["done"] else "否"
            rows_html += (
                f"<tr><td>{t['id']}</td>"
                f"<td>{escape(t['title'])}</td>"
                f"<td>{done}</td></tr>"
            )
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>待办清单</title>
<style>
  table {{ border-collapse: collapse; }}
  th, td {{ border: 1px solid #999; padding: 6px 12px; }}
</style>
</head>
<body>
<h1>待办清单</h1>
<table>
<tr><th>ID</th><th>标题</th><th>完成</th></tr>
{rows_html}
</table>
</body>
</html>"""

    #查询待办事项
    def do_GET(self):
        #解析URL
        parsed = urlparse(self.path)
        # 浏览器打开首页时，返回 HTML 表格页面
        if parsed.path == "/":
            self.send_html(200, self.render_table())
            return
        #检查接口路径
        if parsed.path != "/todos":
            self.send_json(404, {"error": "没有这个接口"})
            return
        #获取查询参数
        params = parse_qs(parsed.query)
        #获取关键词
        keyword = params.get("q", [None])[0]
        #连接数据库
        conn = connect_db()
        #判断是否带有搜索关键词
        if keyword is None:
            rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
        else:
            rows = conn.execute("SELECT * FROM todos WHERE title LIKE ? order by id",(f"%{keyword}%",),).fetchall()
        conn.close()
        #转换数据
        todos = [row_to_dict(row) for row in rows]
        #判断有没有搜索结果
        if keyword is not None and not todos:
            self.send_json(404, {"error": "没有匹配的待办"})
            return
        #返回查询结果
        self.send_json(200, todos)

    #新增待办事项
    def do_POST(self):

        parsed = urlparse(self.path)

        if parsed.path != "/todos":
            self.send_json(404, {"error": "没有这个接口"})
            return
        #读取请求体
        length = int(self.headers.get("content-length", 0))
        raw = self.rfile.read(length)
        #解析JSON
        try:
            data = json.loads(raw)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "请求不是合法的JSON"})
            return
        #检查用户提交的数据
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("title"), str)
            or not data["title"].strip()
        ):
            self.send_json(400, {"error": "需要 {\"title\": \"待办内容\"} 这样的 JSON"})
            return

        conn = connect_db()
        #把数据写入数据库
        with conn:
            cur = conn.execute(
                "INSERT INTO todos (title) VALUES (?)", (data["title"].strip(),)
            )
            row = conn.execute(
                "SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)
            ).fetchone()

        conn.close()

        self.send_json(201, row_to_dict(row))

#启动HTTP服务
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