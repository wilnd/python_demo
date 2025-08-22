import pandas as pd

def generate_sql_from_excel(
        excel_path: str,
        sheet_name=0,
        uuid_column='uuid',
        appid='appc9bc69526fcd',
        batch_size=1000,
        output_file='select_api_wallet.sql'
):
    # 读取 Excel 文件
    df = pd.read_excel(excel_path, sheet_name=sheet_name)
    uuids = df[uuid_column].dropna().astype(str).str.strip().unique()

    # 构建 SQL 语句
    sql_list = []
    for i in range(0, len(uuids), batch_size):
        batch = uuids[i:i + batch_size]
        uuid_values = ', '.join([f"'{u}'" for u in batch])
        sql = f"""
SELECT *
FROM api_wallet
WHERE appid = '{appid}' AND uuid IN ({uuid_values});
""".strip()
        sql_list.append(sql)

    # 写入到输出文件
    with open(output_file, 'w') as f:
        for sql in sql_list:
            f.write(sql + '\n\n')

    print(f"✅ 已生成 {len(sql_list)} 条 SQL 语句，保存至: {output_file}")

def main():
    # === 修改这里为你的实际 Excel 文件路径和配置 ===
    excel_path = '/Users/chenhao/Downloads/23.xlsx'  # 替换为你的路径
    sheet_name = 0        # 或者你也可以用字符串：'Sheet1'
    uuid_column = 'uuid'  # Excel 中 uuid 列名
    appid = 'appc9bc69526fcd'
    batch_size = 1000     # 每批最大 UUID 数
    output_file = 'select_api_wallet.sql'

    generate_sql_from_excel(
        excel_path=excel_path,
        sheet_name=sheet_name,
        uuid_column=uuid_column,
        appid=appid,
        batch_size=batch_size,
        output_file=output_file
    )

if __name__ == '__main__':
    main()
