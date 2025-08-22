# SQL 模板
sql_template = "UPDATE api_flow_{table_index} SET agents = NULL, sales = NULL WHERE operation_mode = 'digital_deposit' AND operation_mode_id = 100105;"

# 生成 SQL
def generate_sql():
    sql_statements = []
    for i in range(80):
        sql_statements.append(sql_template.format(table_index=i))
    return sql_statements

# 主函数
if __name__ == "__main__":
    sql_list = generate_sql()
    for sql in sql_list:
        print(sql)
