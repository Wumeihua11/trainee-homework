#第四周结业项目：待办清单服务

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DB_FILE = "todos.db"

#浏览器打开的网页：输入框可以直接添加、查询，勾选切换完成，点删除删掉
PAGE_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>待办清单</title>
<style>
  * { box-sizing: border-box; }
  body {
    max-width: 640px; margin: 40px auto; padding: 0 16px;
    background: #f5f6f8; color: #222;
    font-family: -apple-system, "Microsoft YaHei", sans-serif;
  }
  h1 { text-align: center; }
  .card {
    background: #fff; border-radius: 10px; padding: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08); margin-bottom: 16px;
  }
  .row { display: flex; gap: 8px; }
  input[type="text"] {
    flex: 1; padding: 8px 10px; font-size: 15px;
    border: 1px solid #ccc; border-radius: 6px;
  }
  button {
    padding: 8px 14px; font-size: 15px; color: #fff; cursor: pointer;
    border: none; border-radius: 6px; background: #3b7ddd;
  }
  button:hover { background: #2f66b8; }
  #message { min-height: 20px; margin-top: 10px; color: #888; font-size: 14px; }
  ul { list-style: none; padding: 0; margin: 0; }
  li.todo {
    display: flex; align-items: center; gap: 10px;
    padding: 10px 4px; border-bottom: 1px solid #eee;
  }
  li.todo .title { flex: 1; }
  li.todo.done .title { color: #999; text-decoration: line-through; }
  li.todo button.delete { padding: 4px 10px; font-size: 13px; background: #e05b5b; }
</style>
</head>
<body>
<h1>待办清单</h1>

<div class="card">
  <div class="row">
    <input type="text" id="new-title" placeholder="输入新的待办事项">
    <button onclick="addTodo()">添加</button>
  </div>
</div>

<div class="card">
  <div class="row">
    <input type="text" id="keyword" placeholder="输入关键词查询">
    <button onclick="loadTodos()">查询</button>
  </div>
  <div id="message"></div>
  <ul id="list"></ul>
</div>

<script>
// 在页面上显示一句提示
function showMessage(text) {
  document.getElementById("message").textContent = text;
}

// 读取待办并画到页面上；有关键词就调用查询接口
async function loadTodos() {
  var keyword = document.getElementById("keyword").value.trim();
  var url = keyword ? "/todos?q=" + encodeURIComponent(keyword) : "/todos";
  var resp = await fetch(url);
  var list = document.getElementById("list");
  list.innerHTML = "";
  if (resp.status === 404) {
    showMessage("没有匹配的待办");
    return;
  }
  var todos = await resp.json();
  var doneCount = 0;
  for (var i = 0; i < todos.length; i++) {
    if (todos[i].done) doneCount++;
    list.appendChild(renderTodo(todos[i]));
  }
  showMessage("共 " + todos.length + " 条，已完成 " + doneCount + " 条");
}

// 把一条待办变成一行：复选框 + 标题 + 删除按钮
function renderTodo(todo) {
  var li = document.createElement("li");
  li.className = todo.done ? "todo done" : "todo";

  var checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.checked = todo.done;
  checkbox.onchange = function () { toggleTodo(todo.id); };

  var title = document.createElement("span");
  title.className = "title";
  title.textContent = todo.title;

  var del = document.createElement("button");
  del.className = "delete";
  del.textContent = "删除";
  del.onclick = function () { deleteTodo(todo.id); };

  li.appendChild(checkbox);
  li.appendChild(title);
  li.appendChild(del);
  return li;
}

// 添加待办
async function addTodo() {
  var input = document.getElementById("new-title");
  var title = input.value.trim();
  if (!title) {
    showMessage("请先输入待办内容");
    return;
  }
  var resp = await fetch("/todos", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: title })
  });
  var data = await resp.json();
  if (!resp.ok) {
    showMessage(data.error || "添加失败");
    return;
  }
  input.value = "";
  loadTodos();
}

// 切换一条待办的完成状态
async function toggleTodo(id) {
  await fetch("/todos/" + id + "/toggle", { method: "POST" });
  loadTodos();
}

// 删除一条待办
async function deleteTodo(id) {
  await fetch("/todos/" + id + "/delete", { method: "POST" });
  loadTodos();
}

// 按回车也能添加 / 查询
document.getElementById("new-title").addEventListener("keydown", function (e) {
  if (e.key === "Enter") addTodo();
});
document.getElementById("keyword").addEventListener("keydown", function (e) {
  if (e.key === "Enter") loadTodos();
});

// 打开页面先加载一次
loadTodos();
</script>
</body>
</html>
"""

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

    #查询待办事项
    def do_GET(self):
        #解析URL
        parsed = urlparse(self.path)
        # 浏览器打开首页时，返回网页版待办清单
        if parsed.path == "/":
            self.send_html(200, PAGE_HTML)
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

        # 网页里切换完成、删除待办，路径形如 /todos/3/toggle、/todos/3/delete
        parts = parsed.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "todos" and parts[1].isdigit():
            todo_id = int(parts[1])
            if parts[2] == "toggle":
                self.toggle_todo(todo_id)
                return
            if parts[2] == "delete":
                self.delete_todo(todo_id)
                return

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

    #切换一条待办的完成状态（没完成变完成，完成变没完成）
    def toggle_todo(self, todo_id):
        conn = connect_db()
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if row is None:
            conn.close()
            self.send_json(404, {"error": "没有这条待办"})
            return
        with conn:
            conn.execute(
                "UPDATE todos SET done = ? WHERE id = ?",
                (0 if row["done"] else 1, todo_id),
            )
            row = conn.execute(
                "SELECT * FROM todos WHERE id = ?", (todo_id,)
            ).fetchone()
        conn.close()
        self.send_json(200, row_to_dict(row))

    #删除一条待办
    def delete_todo(self, todo_id):
        conn = connect_db()
        with conn:
            cur = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.close()
        if cur.rowcount == 0:
            self.send_json(404, {"error": "没有这条待办"})
            return
        self.send_json(200, {"deleted": True, "id": todo_id})

#启动HTTP服务
def main():
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", 8000), TodoHandler)
    print("服务已启动：http://127.0.0.1:8000")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
        server.server_close()

if __name__ == "__main__":
    main()
