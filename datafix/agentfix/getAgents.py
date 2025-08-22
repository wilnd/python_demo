import pandas as pd

# Step 1: 定义文件路径
file_path = "/Users/chenhao/Documents/excel/flow.txt"

# Step 2: 读取文件
try:
    df = pd.read_csv(file_path, encoding='utf-8')  # 根据需要调整 encoding
except Exception as e:
    print(f"读取文件失败: {e}")
    exit()

# Step 3: 打印原始列名以调试
print("原始列名：", df.columns)

# Step 4: 清理列名，确保可以正确引用
df.columns = df.columns.map(str).str.strip()  # 将列名转换为字符串并去除空格
print("清理后的列名：", df.columns)

# Step 5: 检查是否包含 'table_name' 列
if "table_name" not in df.columns:
    print("错误：'table_name' 列不存在，请检查文件内容！")
    exit()

# Step 6: 按 table_name 分组，生成 SQL 查询
grouped = df.groupby("table_name")
sub_queries = []

for table_name, group in grouped:
    # 获取每个表的 UUID 列表
    uuids = group["uuid"].tolist()
    uuid_conditions = ", ".join([f"'{uuid}'" for uuid in uuids])

    # 构造每个表的子查询
    sub_query = f"""
    SELECT t1.uuid, 
           t1.agents, 
           t1.sales
    FROM {table_name} t1
    LEFT JOIN {table_name} t2
    ON t1.uuid = t2.uuid AND t1.create_time < t2.create_time
    WHERE t2.uuid IS NULL
      AND t1.operation_mode_id != 100105
      AND t1.uuid IN ({uuid_conditions})
    """
    sub_queries.append(sub_query.strip())

# Step 7: 将子查询分组，每组包含 20 个表
queries_per_group = 80
grouped_queries = [sub_queries[i:i + queries_per_group] for i in range(0, len(sub_queries), queries_per_group)]

# 保存每组查询
for idx, query_group in enumerate(grouped_queries):
    # 聚合每组的子查询
    final_query = " UNION ALL ".join(f"{sub_query}" for sub_query in query_group)

    # 输出分组查询
    output_path = f"/Users/chenhao/Documents/excel/filtered_query_group.sql"
    try:
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(final_query)
        print(f"分组查询 {idx + 1} 已保存到文件：{output_path}")
    except Exception as e:
        print(f"保存 SQL 文件失败: {e}")
