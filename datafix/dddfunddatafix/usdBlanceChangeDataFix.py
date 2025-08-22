import pandas as pd
import os
from datafix.getShardingTable import CustomSharding

def generate_sql_from_file(file_path):
    # 根据文件后缀判断是 Excel 还是 CSV
    file_ext = os.path.splitext(file_path)[1].lower()

    if file_ext == ".csv":
        df = pd.read_csv(file_path, usecols=["uuid", "serial"])
    elif file_ext in [".xls", ".xlsx"]:
        df = pd.read_excel(file_path, usecols=["uuid", "serial"])
    else:
        raise ValueError("Unsupported file format. Please provide a CSV or Excel file.")

    # 存储 SQL 语句
    sql_statements = []

    for _, row in df.iterrows():
        uuid = row["uuid"]
        serial = row["serial"]
        CustomSharding.build_consistent_hash_ring()
        cust = CustomSharding()
        table_name = cust.do_sharding(uuid)
        sql = f"SELECT * FROM {table_name} WHERE order_serial = '{serial}';"
        sql_statements.append(sql)

    return sql_statements

if __name__ == "__main__":
    file_path = "/Users/chenhao/Desktop/uat-order.csv"  # 确保文件存在
    sql_queries = generate_sql_from_file(file_path)

    # 打印 SQL 语句
    for query in sql_queries:
        print(query)
