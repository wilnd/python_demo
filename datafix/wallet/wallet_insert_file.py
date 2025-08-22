import pandas as pd
import random
import string
from datetime import datetime
import os

# === 配置项 ===
EXCEL_PATH = '/Users/chenhao/Documents/fxbo/fxbo_bathc2_last.xlsx'  # Excel 文件路径
UUID_COLUMN = 'uuid'       # Excel 中 uuid 列名
UTYPE_COLUMN = 'utype'     # Excel 中 utype 列名
appid = 'appc9bc69526fcd'
currency = 'USD'
balance = '0.0'
MAX_FILE_SIZE = 100 * 1024 * 1024  # 每个文件最大10MB

def now_time():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def now_timestamp_str():
    return datetime.now().strftime('%Y%m%d_%H%M%S')

def generate_id(existing_ids):
    while True:
        part1 = ''.join(random.choices(string.ascii_letters + string.digits, k=4))
        part2 = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        new_id = f"{part1}-{part2}"
        if new_id not in existing_ids:
            return new_id

def generate_wallet_sql(user_uuid, utype, existing_ids):
    create_time = now_time()
    sql_list = []

    def build_sql(wallet_type, utype_override):
        wallet_id = generate_id(existing_ids)
        existing_ids.add(wallet_id)
        return f"""INSERT INTO `api_wallet` (`id`,`appid`,`uuid`,`currency`,`balance`,`create_time`,`modify_time`,`is_default`,`utype`,`wallet_type`,`is_deleted`,`frozen_balance`,`available_balance`,`drawable_balance`,`digital`,`manual_frozen_balance`) 
VALUES ('{wallet_id}','{appid}','{user_uuid}','{currency}','{balance}','{create_time}',NULL,'1','{utype_override}','{wallet_type}','0','{balance}','{balance}','{balance}','0','{balance}');"""

    if utype == 'client':
        sql_list.append(build_sql('transaction', 'client'))
    elif utype == 'ib':
        sql_list.append(build_sql('commission', 'ib'))
    else:
        raise ValueError(f"未知的 utype 值: {utype}")

    return sql_list

def read_data_from_excel(path):
    df = pd.read_excel(path)
    required_columns = [UUID_COLUMN, UTYPE_COLUMN]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"列名 `{col}` 不存在于 Excel 文件中。可用列：{df.columns.tolist()}")
    return df[[UUID_COLUMN, UTYPE_COLUMN]].dropna()

def write_sql_files(sql_list, base_filename):
    file_index = 1
    current_size = 0
    filename = f"{base_filename}_{file_index}.sql"
    f = open(filename, 'w', encoding='utf-8')
    print(f"📁 开始写入文件：{filename}")

    for sql in sql_list:
        sql_line = sql + '\n'
        encoded = sql_line.encode('utf-8')
        if current_size + len(encoded) > MAX_FILE_SIZE:
            f.close()
            file_index += 1
            filename = f"{base_filename}_{file_index}.sql"
            f = open(filename, 'w', encoding='utf-8')
            current_size = 0
            print(f"📁 切换写入文件：{filename}")
        f.write(sql_line)
        current_size += len(encoded)

    f.close()
    print(f"✅ 所有 SQL 已保存，共 {file_index} 个文件。")

def main():
    try:
        df = read_data_from_excel(EXCEL_PATH)
    except Exception as e:
        print(f"❌ 读取 Excel 失败：{e}")
        return

    existing_ids = set()
    all_sqls = []

    count_ib = 0
    count_client = 0

    for _, row in df.iterrows():
        user_uuid = str(row[UUID_COLUMN]).strip()
        utype = str(row[UTYPE_COLUMN]).strip().lower()

        if utype == 'ib':
            count_ib += 1
        elif utype == 'client':
            count_client += 1

        try:
            sql_list = generate_wallet_sql(user_uuid, utype, existing_ids)
            all_sqls.extend(sql_list)
        except Exception as e:
            print(f"❌ 生成 SQL 失败：UUID={user_uuid}, utype={utype}, 错误: {e}")

    if all_sqls:
        base_filename = f"wallet_sql_{now_timestamp_str()}"
        write_sql_files(all_sqls, base_filename)
        print(f"📊 数据统计：ib = {count_ib} 行，client = {count_client} 行，SQL 总数 = {len(all_sqls)}")
    else:
        print("⚠️ 未生成任何 SQL 语句。")

if __name__ == '__main__':
    main()
