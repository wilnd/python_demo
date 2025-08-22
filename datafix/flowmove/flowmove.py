from datetime import datetime, timedelta

def generate_sql_by_hour(start_time_str, end_time_str,end_update_str):
    """
    按小时生成 INSERT INTO ... SELECT ... 的SQL语句
    """
    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
    end_time = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M:%S')
    end_update_time = datetime.strptime(end_update_str, '%Y-%m-%d %H:%M:%S')

    sql_list = []
    current_time = start_time

    while current_time < end_time:
        next_time = current_time + timedelta(hours=1)

        sql = f"""
INSERT INTO api_frozen_flow_file SELECT * FROM api_frozen_flow WHERE create_time >= '{current_time.strftime('%Y-%m-%d %H:%M:%S')}' AND create_time < '{next_time.strftime('%Y-%m-%d %H:%M:%S')}'  AND status = 2 and update_time < '{end_update_time.strftime('%Y-%m-%d %H:%M:%S')}';
""".strip()

        sql_list.append(sql)
        current_time = next_time

    return sql_list

def main():
    # 这里定义开始时间和结束时间
    start_time_str = '2025-03-29 00:00:00'
    end_time_str = '2025-05-01 00:00:00'
    end_update_str = '2025-05-08 7:00:00'

    # 调用生成函数
    sql_list = generate_sql_by_hour(start_time_str, end_time_str,end_update_str)

    # 输出所有SQL
    for sql in sql_list:
        print(sql)

if __name__ == "__main__":
    main()
