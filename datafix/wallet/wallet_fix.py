import pandas as pd
import random
import string
from datetime import datetime

# === 配置项 ===
EXCEL_PATH = 'wallet_uuids.xlsx'  # Excel 文件路径
UUID_COLUMN = 'uuid'              # Excel 中列名，或用数字索引改成 0
appid = 'appc9bc69526fcd'
currency = 'USD'
balance = '0.0'

def now_time():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def generate_id(existing_ids):
    while True:
        part1 = ''.join(random.choices(string.ascii_letters + string.digits, k=4))
        part2 = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        new_id = f"{part1}-{part2}"
        if new_id not in existing_ids:
            return new_id

def generate_wallet_sql(user_uuid, existing_ids):
    wallet_id = generate_id(existing_ids)
    existing_ids.add(wallet_id)
    create_time = now_time()

#     sql = f"""INSERT INTO `api_wallet` (`id`,`appid`,`uuid`,`currency`,`balance`,`create_time`,`modify_time`,`is_default`,`utype`,`wallet_type`,`is_deleted`,`frozen_balance`,`available_balance`,`drawable_balance`,`digital`,`manual_frozen_balance`)
# VALUES ('{wallet_id}','{appid}','{user_uuid}','{currency}','{balance}','{create_time}',NULL,'1','ib','commission','0','{balance}','{balance}','{balance}','0','{balance}');"""
#     return sql

    sql = f"""INSERT INTO `api_wallet` (`id`,`appid`,`uuid`,`currency`,`balance`,`create_time`,`modify_time`,`is_default`,`utype`,`wallet_type`,`is_deleted`,`frozen_balance`,`available_balance`,`drawable_balance`,`digital`,`manual_frozen_balance`) 
VALUES ('{wallet_id}','{appid}','{user_uuid}','{currency}','{balance}','{create_time}',NULL,'1','client','transaction','0','{balance}','{balance}','{balance}','0','{balance}');"""
    return sql

def read_uuids_from_excel(path, column):
    df = pd.read_excel(path)
    if column not in df.columns:
        raise ValueError(f"列名 `{column}` 不存在于 Excel 文件中。可用列：{df.columns.tolist()}")
    return df[column].dropna().astype(str).tolist()

def main():
    try:
        uuid_list = read_uuids_from_excel('/Users/chenhao/Documents/123.xlsx', UUID_COLUMN)
    except Exception as e:
        print(f"❌ 读取 Excel 失败：{e}")
        return

    existing_ids = set(uuid_list)
    for user_uuid in uuid_list:
        sql = generate_wallet_sql(user_uuid, existing_ids)
        print(sql)

if __name__ == '__main__':
    main()
