import pandas as pd

def generate_sql(id_list):
    sql_statements = []
    for id_value in id_list:
        statements_for_id = []
        for i in range(20):
            statement = f"select id, 'api_flow_{i}' as flowTable from api_flow_{i} where id = '{id_value}'"
            statements_for_id.append(statement)
        sql_for_id = ' UNION ALL '.join(statements_for_id)
        sql_statements.append(sql_for_id)
    final_sql = ' UNION ALL '.join(sql_statements)
    return final_sql

def main():
    # 读取Excel文件，替换为您的文件名
    df = pd.read_excel('/Users/chenhao/Documents/data_fix/extra/flow.xlsx')
    # 获取第一列的ID列表
    id_list = df.iloc[:, 0].astype(str).tolist()
    # 生成SQL查询
    sql_query = generate_sql(id_list)
    # 输出SQL查询
    print(sql_query)

if __name__ == '__main__':
    main()
