import csv

# 文件路径
file1_path = '/Users/chenhao/Documents/excel/flow.txt'
file2_path = '/Users/chenhao/Documents/excel/flow-agent.csv'
output_path = '/Users/chenhao/Documents/excel/update_statements-1121.sql'

# 读取第一个文件，提取每条记录
file1_data = []
with open(file1_path, 'r') as file1:
    reader = csv.DictReader(file1)
    for row in reader:
        file1_data.append({
            'id': row['id'],
            'uuid': row['uuid'],
            'table_name': row['table_name']
        })

# 读取第二个文件，提取 uuid, sales, agents
file2_data = {}
with open(file2_path, 'r') as file2:
    reader = csv.DictReader(file2)
    for row in reader:
        file2_data[row['uuid']] = {
            'sales': row['sales'],
            'agents': row['agents']
        }

# 生成 SQL 更新语句并计数
update_statements = []
matched_count = 0
unmatched_count = 0
sql = None
for record in file1_data:
    uuid = record['uuid']
    if uuid in file2_data:
        # 匹配成功
        matched_count += 1
        data2 = file2_data[uuid]
        sql = f"UPDATE {record['table_name']} SET sales = '{data2['sales']}', agents = '{data2['agents']}' WHERE id = '{record['id']}';"
    else:
        unmatched_count += 1
        # 如果需要处理未匹配情况，可以定义默认行为

    if sql:  # 仅当 sql 有效时添加
        update_statements.append(sql)

# 输出更新语句
with open(output_path, 'w') as output_file:
    output_file.write('\n'.join(update_statements))

# 打印匹配统计信息
print(f"更新语句已生成，总计 {len(update_statements)} 条，保存在 '{output_path}' 文件中。")
print(f"匹配成功的记录数量：{matched_count}")
print(f"未匹配成功的记录数量：{unmatched_count}")
