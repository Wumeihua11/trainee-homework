import json

# 1. 读取 JSON 通讯录文件
with open("contacts.json", "r", encoding="utf-8") as file:
    contacts = json.load(file)

# 2. 创建字典，用于统计部门人数
department_count = {}

# 3. 遍历通讯录，统计每个部门的人数
for person in contacts:
    department = person["department"]

    if department in department_count:
        department_count[department] += 1
    else:
        department_count[department] = 1

# 4. 打印最终统计结果
print("各部门人数统计：")
for department, count in department_count.items():
    print(f"{department}：{count} 人")
