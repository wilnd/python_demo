import pandas as pd

# 文件路径
file_path = "/path/to/your/excel/file.xlsx"

# 读取 Excel 数据
data = pd.read_excel(file_path)

# 去除重复的 table_name 和 uuid 的组合
unique_data = data[['table_name', 'uuid']].drop_duplicates()

# 获取所有 table_name 的唯一值
table_names = unique_data['table_name'].unique()

# 生成 UNION ALL 部分的子查询
union_queries = []
for table_name in table_names:
    union_queries.append(
        f"SELECT '{table_name}' AS table_name, uuid, sales, agents, id FROM {table_name}"
    )

union_query = "\n    UNION ALL\n".join(union_queries)

# 生成完整的 SQL 查询
final_sql = f"""
SELECT
    t1.table_name,
    t1.uuid,
    t1.sales,
    t1.agents
FROM (
    {union_query}
) t1
WHERE t1.id = (
    SELECT MIN(t2.id)
    FROM (
        {union_query}
    ) t2
    WHERE t2.uuid = t1.uuid AND t2.table_name = t1.table_name
);
"""

# 输出 SQL 查询到文件
output_file = "/path/to/output/single_sql_query.sql"
with open(output_file, "w") as f:
    f.write(final_sql)

print(f"生成的 SQL 查询已保存到文件：{output_file}")
