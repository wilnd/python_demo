import pandas as pd

def generate_sql(df):
    sql_statements = []
    for index, row in df.iterrows():
        id_value = row[0]
        flow_table = row[1]
        statement = f"update {flow_table} set sync = 66 where id = '{id_value}';"
        sql_statements.append(statement)
    # 将所有查询语句以换行符分隔
    final_sql = '\n'.join(sql_statements)
    return final_sql

def main():
    # 读取Excel文件
    df = pd.read_excel('/Users/chenhao/Documents/data_fix/extra/flow_table.xlsx', header=None)  # 替换为实际Excel文件的路径
    # 生成SQL查询
    sql_query = generate_sql(df)
    # 输出SQL查询
    print(sql_query)
    # 如果需要将SQL查询写入到文件，取消以下注释
    # with open('output_sql_query.sql', 'w', encoding='utf-8') as file:
    #     file.write(sql_query)

if __name__ == '__main__':
    main()
