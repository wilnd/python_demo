import pandas as pd

# === 配置项 ===
EXCEL_PATH = 'icp.xlsx'  # Excel 文件路径
UUID_COLUMN = 'order_no'              # Excel 中列名
TABLE_NAME = 'api_orders_flow'         # 查询的表名

def read_uuids_from_excel(path, column):
    df = pd.read_excel(path)
    if column not in df.columns:
        raise ValueError(f"Excel 中未找到列名 `{column}`，实际列有：{df.columns.tolist()}")
    uuids = df[column].dropna().astype(str).unique().tolist()
    return uuids

def generate_select_sql(uuids, table_name):
    # 生成 IN (...) 语句（加单引号）
    formatted_uuids = ', '.join(f"'{u}'" for u in uuids)
    sql = f"SELECT * FROM {table_name} WHERE transaction_id IN ({formatted_uuids});"
    return sql

def main():
    try:
        uuids = read_uuids_from_excel('/Users/chenhao/Documents/fxbo/icp.xlsx', UUID_COLUMN)
    except Exception as e:
        print(f"❌ 读取 Excel 失败：{e}")
        return

    if not uuids:
        print("⚠️ Excel 中没有有效 UUID")
        return

    sql = generate_select_sql(uuids, TABLE_NAME)
    print(sql)

if __name__ == '__main__':
    main()
