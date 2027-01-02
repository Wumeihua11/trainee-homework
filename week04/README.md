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

在终端运行 `.venv/bin/python todo_server.py` 启动服务

### 网页版

启动服务后，用浏览器打开 http://127.0.0.1:8000 就能直接在页面上操作：输入内容点「添加」新增待办，输入关键词点「查询」筛选，勾选复选框切换完成状态，点「删除」删掉某条待办。页面调用的还是同一套 /todos 接口。

<img width="938" height="141" alt="6127cf4d4c0d03e68da1a5a7a9dbd8ae" src="https://github.com/user-attachments/assets/4a594f9d-7237-4936-bda7-71eedfbcfe0b" />

### curl 调用示例

打开另一个终端运行 curl --noproxy '*' -s http://127.0.0.1:8000/todos 查看代办

<img width="941" height="112" alt="a8e47c32e3f00fdf3b11731920768868" src="https://github.com/user-attachments/assets/8a15b1e7-944f-4817-8773-502aa0e655b0" />


新增一条待办，成功返回 201

<img width="925" height="262" alt="557f424bfd6376ac9c35db0e62f8e20e" src="https://github.com/user-attachments/assets/41bbf8d4-3f44-41bc-8493-8de3bfb8ebc9" />


按关键词查询，有匹配返回 200，没有匹配返回 404

<img width="933" height="110" alt="ba47fc7fd8254f637f64c5fec3a0f459" src="https://github.com/user-attachments/assets/d029d1c3-6c99-4402-b39a-217a746f1a47" />


第一个终端成功匹配返回200

<img width="945" height="195" alt="c9129d43ae6472e1f1754a290f26ea27" src="https://github.com/user-attachments/assets/59deccb1-ad44-46cb-8f18-0a14e5dea823" />


验证请求体不是合法 JSON，返回 400

<img width="926" height="252" alt="c67669370c0b16de90e4868fec1e3155" src="https://github.com/user-attachments/assets/dc6c1b09-d409-4a8a-9271-d5135b3c7350" />


路径不存在，返回 404

<img width="932" height="227" alt="59a751a71d826738fa44b8d331d54538" src="https://github.com/user-attachments/assets/549cf28c-35d8-4f2c-b20c-4327cd78e15e" />

