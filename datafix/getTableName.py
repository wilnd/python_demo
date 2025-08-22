# 要查找的 ID
target_id = 'CSN2025073102500898436690'
# SQL 查询模板
query_template = "SELECT *, 'api_flow_{i}' AS table_name FROM api_flow_{i} WHERE id = '{id}'"
# 生成从 api_flow_0 到 api_flow_79 的 UNION ALL SQL
union_queries = []

for i in range(80):
    union_queries.append(query_template.format(i=i, id=target_id))

# 将所有查询用 UNION ALL 连接
final_query = " UNION ALL\n".join(union_queries) + ";"

# 输出生成的 SQL
print(final_query)
