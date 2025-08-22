import pandas as pd

def generate_sql(df):
    sql_statements = []
    for index, row in df.iterrows():
        flow_id = row['flow_id']
        table_name = row['table']
        statement = f"select sync from {table_name} where id = '{flow_id}';"
        sql_statements.append(statement)
    # 将所有查询语句以换行符分隔
    final_sql = '\n'.join(sql_statements)
    return final_sql

def main():
    # 读取Excel文件，替换为实际Excel文件路径
    df = pd.read_excel('/Users/chenhao/Documents/data_fix/extra/flow_table.xlsx')  # 请替换为您的实际Excel文件路径
    # 生成SQL查询
    sql_query = generate_sql(df)
    # 输出SQL查询
    print(sql_query)
    # 如果需要将SQL查询写入到文件，取消以下注释
    # with open('output_sql_query.sql', 'w', encoding='utf-8') as file:
    #     file.write(sql_query)

if __name__ == '__main__':
    main()
