import pandas as pd

def generate_sql_from_csv(csv_path):
    # 读取 CSV 文件
    df = pd.read_csv(csv_path)

    # 打印所有列名，帮你确认哪些列是哪个
    print("列名如下：", df.columns)

    # 遍历每一行生成 SQL 语句
    for index, row in df.iterrows():
        id1 = row['id']
        id2 = row['idB']
        sql1 = f"UPDATE api_event_sub_file SET status = 'pass' WHERE id = '{id1}';"
        sql2 = f"UPDATE api_event_main_file SET status = 'no_handle' WHERE id = '{id2}';"
        print(sql1)
        print(sql2)

def main():
    csv_path = '/Users/chenhao/Downloads/handle_data.csv'  # 替换为你的 CSV 文件路径
    generate_sql_from_csv(csv_path)

if __name__ == '__main__':
    main()
