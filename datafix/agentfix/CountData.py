def generate_sql_with_sum():
    # 初始化存储所有 SQL 语句的列表
    sql_statements = []
    total_count_sql = []  # 用于存储每个表的 COUNT 结果

    # 遍历 0 到 79 的表
    for i in range(80):
        table_name = f"api_flow_{i}"
        # 生成单个表的 SQL 语句
        sql = f"SELECT CAST(id AS CHAR) AS id, uuid ,balance_change,agents,sales,operation_mode_id, '{table_name}' AS table_name FROM {table_name} WHERE operation_mode = 'digital_deposit' AND operation_mode_id = 100105 and create_time <= '2024-11-15 00:00:00' "
        sql_statements.append(sql)
        # 为累加总和准备 COUNT 表达式
        total_count_sql.append(f"COUNT(*) FROM {table_name} WHERE agents IS NULL")

    # 将所有 SQL 语句用 UNION ALL 连接
    union_sql = " UNION ALL\n".join(sql_statements)

    # 在最后生成累加总和的 SQL
    sum_sql = "SELECT * FROM (\n" + union_sql + "\n) a order by a.id limit 0,5000"

    # 返回完整的 SQL
    final_sql = union_sql + ";\n\n" + sum_sql + ";"
    return final_sql

def generate_sql_with_sum():
    # 初始化存储所有 SQL 语句的列表
    sql_statements = []
    total_count_sql = []  # 用于存储每个表的 COUNT 结果

    # 遍历 0 到 79 的表
    for i in range(80):
        table_name = f"api_flow_{i}"
        # 生成单个表的 SQL 语句
        sql = f"# SELECT CAST(id AS CHAR) AS id, uuid ,balance_change,agents,sales,operation_mode_id, '{table_name}' AS table_name FROM {table_name} WHERE operation_mode = 'digital_deposit' AND operation_mode_id = 100105 and create_time <= '2024-11-15 00:00:00' "
        sql = f"SELECT CAST(id AS CHAR) AS id, uuid ,balance_change,agents,sales,operation_mode_id, '{table_name}' AS table_name FROM {table_name} WHERE operation_mode = 'digital_deposit' AND operation_mode_id = 100105 and create_time> '2024-11-15 00:00:00' and create_time <= '2024-11-19 07:00:00' "
        sql_statements.append(sql)
        # 为累加总和准备 COUNT 表达式
        total_count_sql.append(f"COUNT(*) FROM {table_name} WHERE agents IS NULL")

    # 将所有 SQL 语句用 UNION ALL 连接
    union_sql = " UNION ALL\n".join(sql_statements)

    # 在最后生成累加总和的 SQL
    sum_sql = "SELECT * FROM (\n" + union_sql + "\n) a order by a.id limit 0,5000"

    # 返回完整的 SQL
    final_sql = union_sql + ";\n\n" + sum_sql + ";"
    return final_sql


if __name__ == "__main__":
    # 生成 SQL 并打印
    sql = generate_sql_with_sum()
    print(sql)

if __name__ == "__main__":
    # 生成 SQL 并打印
    sql = generate_sql_with_sum()
    print(sql)
