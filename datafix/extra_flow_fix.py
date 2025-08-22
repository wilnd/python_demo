from datetime import datetime
import pandas as pd

def printSelectSql():
    # 读取xlsx文件
    df = pd.read_excel('/Users/chenhao/Documents/data_fix/extra/flow_table.xlsx')

    for index, row in df.iterrows():
        # 提取列中的值
        flowId = row['flow_id']
        table = row['table']

        # 生成SQL语句
        sql = f"SELECT sync FROM {table} WHERE id = '{flowId}';"

        # 输出SQL语句
        print(sql)

def printUpdateSql():
    # 读取xlsx文件
    df = pd.read_excel('/Users/chenhao/Documents/data_fix/extra/flow_table.xlsx')

    for index, row in df.iterrows():
        # 提取列中的值
        flowId = row['flow_id']
        table = row['table']

        # 生成SQL语句
        sql = f"update {table} set sync = 1 WHERE id = '{flowId}';"

        # 输出SQL语句
        print(sql)


if __name__ == "__main__":
    printUpdateSql()
