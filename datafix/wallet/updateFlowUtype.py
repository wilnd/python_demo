import pandas as pd
from datafix.getShardingTable import CustomSharding

# === 配置项 ===
EXCEL_PATH = '/Users/chenhao/Documents/fxbo/utype_fix.xlsx'  # Excel 文件路径
UUID_COLUMN = 'uuid'                 # Excel 中 uuid 的列名
APP_ID = 'appc9bc69526fcd'           # 固定 appid
NEW_UTYPE = 'ib'                     # 要更新的 utype 值

def main():
    # 1. 读取 Excel 文件
    try:
        df = pd.read_excel(EXCEL_PATH)
    except Exception as e:
        print(f"读取 Excel 出错: {e}")
        return

    # 2. 校验 uuid 列存在
    if UUID_COLUMN not in df.columns:
        print(f"Excel 中未找到列: {UUID_COLUMN}")
        return

    # 3. 遍历每个 uuid 生成 SQL
    uuid_list = df[UUID_COLUMN].dropna().unique()
    uuid_list = [str(u).lower() for u in uuid_list]  # 👈 统一转小写
    for uuid in df[UUID_COLUMN].dropna().unique():
        try:
            table_name = CustomSharding.do_sharding(uuid)
            sql = f"update {table_name} set utype = '{NEW_UTYPE}' where uuid = '{uuid}' and appid = '{APP_ID}' and utype = 'client';"
            print(sql)
        except Exception as e:
            print(f"处理 uuid {uuid} 出错: {e}")

if __name__ == "__main__":
    main()
