# 第 1 周 · 命令行与 Git

截止：2026-12-09 23:59（北京时间）

## 要交什么

一个 shell 脚本：统计某个文件夹里有多少个 `.txt` 文件。

- 脚本文件放在这里，比如 `count_txt.sh`
- 在下面写清楚怎么运行、运行结果是什么

## 我的说明

（在这里写你做了什么、怎么运行、遇到了什么问题）

WSL2 + Ubuntu 环境搭建及 Shell 脚本实践记录

一、本次主要完成了 Windows 下 Linux 开发学习环境的搭建，并学习了基础 Shell 脚本的编写方法。

1. 搭建 WSL2 + Ubuntu 环境
在 Windows 系统中安装 WSL（Windows Subsystem for Linux）。
<img width="503" height="72" alt="image" src="https://github.com/user-attachments/assets/8a924aa9-3129-445d-afb5-6232a75b01d0" />

2. 检查 Linux 环境
通过执行以下命令检查环境：
<img width="607" height="142" alt="image" src="https://github.com/user-attachments/assets/e900592d-2011-42f3-90ed-ca681db17084" />

查看 Ubuntu 发行版信息。
<img width="1461" height="75" alt="image" src="https://github.com/user-attachments/assets/277925fe-85cc-47ac-9298-86eeb41b1d6f" />

查看 Linux 内核信息，确认当前运行在 WSL2 环境中。
<img width="1469" height="1213" alt="e2d112bb-60a7-44c1-9991-1cca5ac12891" src="https://github.com/user-attachments/assets/b09a3384-f53c-4b21-8f7a-211a25170d42" />

3. 设计 Shell 脚本实践
学习并编写了一个用于统计指定文件夹中 `.txt` 文件数量的 Shell 脚本，文件名为：
`count_txt.sh`

脚本主要实现以下功能：
- 接收用户指定的文件夹路径。
- 判断文件夹是否存在。
- 使用 `find` 查找 `.txt` 文件。
- 使用 `wc -l` 统计文件数量。
- 输出文件夹路径和统计结果。

脚本核心代码：

```bash
#!/bin/bash

# 获取要统计的文件夹，默认统计当前目录
DIR="${1:-.}"

# 判断文件夹是否存在
if [ ! -d "$DIR" ]; then
    echo "错误：文件夹不存在！"
    exit 1
fi

# 统计当前文件夹中的 txt 文件数量
COUNT=$(find "$DIR" -maxdepth 1 -type f -name "*.txt" | wc -l)

# 输出统计结果
echo "文件夹：$DIR"
echo "txt 文件数量：$COUNT"
```

二、具体操作及运行方法

1. 创建实验目录

在 Ubuntu 终端中执行：

<img width="615" height="72" alt="image" src="https://github.com/user-attachments/assets/6c51ff06-55d1-4fac-a3fe-57f6665f5d57" />

2. 创建测试文件
<img width="911" height="23" alt="image" src="https://github.com/user-attachments/assets/2881b1a9-0c75-424b-ae17-5b61e04b4324" />

创建了 5 个测试文件，其中包含 3 个 `.txt` 文件。

3. 创建 Shell 脚本
<img width="697" height="27" alt="image" src="https://github.com/user-attachments/assets/b9356bb0-1e4a-4b63-a4fc-e32cbe47c615" />

进入 Vim 编辑器后：输入 Shell 脚本代码。
4. 添加执行权限
<img width="772" height="25" alt="image" src="https://github.com/user-attachments/assets/f73df88a-5b40-4900-8a4d-08bdd55ad54c" />

5. 运行脚本
<img width="775" height="75" alt="image" src="https://github.com/user-attachments/assets/951af81b-873c-4607-a357-71b22809b3cf" />

三、遇到的问题及解决方法

Ubuntu 下载超时
执行安装命令时出现：
```text
未能从 https://raw.githubusercontent.com/
microsoft/WSL/master/distributions/DistributionInfo.json
提取分发列表。
错误代码：Wsl/InstallDistro/WININET_E_TIMEOUT
```
原因：
Windows 访问 GitHub 获取 Ubuntu 发行版列表时发生网络连接超时。

解决方法：
改用 Microsoft Store 安装 Ubuntu，绕开原来的发行版列表下载流程。
最终通过应用商店成功安装并启动 Ubuntu。


echo "" >> README.md
echo "第 1 周：统计 txt 文件的脚本" >> README.md
