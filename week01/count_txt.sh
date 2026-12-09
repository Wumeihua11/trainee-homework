#!/bin/bash

# 获取要统计的文件夹，默认统计当前目录
DIR="${1:-.}"

# 判断文件夹是否存在
if [ ! -d "$DIR" ]; then
    echo "错误：文件夹不存在！"
    exit 1
fi

# 统计文件夹中 .txt 文件的数量（不递归子目录）
COUNT=$(find "$DIR" -maxdepth 1 -type f -name "*.txt" | wc -l)

# 输出统计结果
echo "文件夹：$DIR"
echo "txt 文件数量：$COUNT"
