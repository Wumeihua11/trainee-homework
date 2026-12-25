# 第 4 周 · 阶段一结业项目

截止：2026-12-29 23:59（北京时间）

## 要交什么

待办清单服务，要求见[课程页](https://minrit.github.io/trainee-2027/)「阶段一验收」：

- 用 Python 写，数据存 SQLite
- `GET /todos`、`POST /todos`、`GET /todos?q=关键词`
- 这个文件夹里的 README 要写清楚从零开始怎么跑起来，并附 curl 调用示例
- 至少 5 次能看懂在改什么的提交

## 我的说明

（在这里写你做了什么、怎么运行、遇到了什么问题）

### python代码

用 Python 标准库 `http.server` + `sqlite3` 实现的待办清单服务，支持 `GET /todos`、`POST /todos`、`GET /todos?q=关键词`，数据保存在 `todos.db` 里。代码在todo_server.py文件

### curl 调用示例

先在终端运行 `.venv/bin/python todo_server.py` 启动服务，再另开一个终端

![img.png](images/img.png)

再另一个终端运行 curl --noproxy '*' -s http://127.0.0.1:8000/todos 查看代办

![img_1.png](images/img_1.png)

新增一条待办，成功返回 201

![img_2.png](images/img_2.png)

按关键词查询，有匹配返回 200，没有匹配返回 404

![img_4.png](images/img_4.png)

第一个终端成功匹配返回200

![img_5.png](images/img_5.png)

验证请求体不是合法 JSON，返回 400

![img_6.png](images/img_6.png)

路径不存在，返回 404

![img_7.png](images/img_7.png)

