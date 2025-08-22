def generate_delete_statements():
    base_sql = "DELETE FROM api_flow_{} WHERE create_time < '2025-01-01 00:00:00';"
    statements = []

    for i in range(1, 81):
        table_number = i
        sql = base_sql.format(table_number)
        statements.append(sql)

    return statements

if __name__ == "__main__":
    sql_statements = generate_delete_statements()

    # 打印到控制台
    for sql in sql_statements:
        print(sql)
