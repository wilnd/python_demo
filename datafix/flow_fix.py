from datetime import datetime

import pandas as pd
import getShardingTable as st
import random

# 读取xlsx文件
df = pd.read_excel('/Users/chenhao/Documents/data_fix/fix.xlsx')

# 创建一个列表来存储所有生成的SQL语句
sql_statements = []
var_microtime=1649879110680;
# Get the current date and time
current_datetime = datetime.now()
# Format the datetime object as a string in the desired format
formatted_date_time = current_datetime.strftime('%Y%m%d%H%M%S%f')[:-3]

for index, row in df.iterrows():
    # 提取列中的值
    order_serial = row['订单号']
    customer_id = row['客户ID']
    transaction_type = row['类型']
    wallet_id = row['钱包ID']
    amount = amount = float(row['金额'].replace('USD', '').replace(',', '').strip())
    remark = row['备注']
    handling_plan = row['处理方案']
    business_confirmation = row['业务确认']
    handler = row['处理人']
    last_balance = float(row['最近一笔流水金额'])

    # 生成第一个SQL语句
    sql1 = f"UPDATE api_frozen_flow SET status=2 WHERE order_serial = '{order_serial}';"
    sql_statements.append(sql1)

    # 生成第二个SQL语句
    sql2 = f"""
    UPDATE api_wallet SET
      balance = balance - {amount},
      frozen_balance = frozen_balance - {amount}
    WHERE id = '{wallet_id}' AND uuid = '{customer_id}';
    """
    sql_statements.append(sql2.strip())

    st.CustomSharding.build_consistent_hash_ring()
    cust = st.CustomSharding()
    node = cust.do_sharding(sharding_value=customer_id)

    new_number= "SN" + formatted_date_time + str(random.randint(1000, 9999))
    # 生成第三个SQL语句
    sql3 = f"""
    INSERT INTO {node} (
      id, appid, uuid, operation_type, operation_mode, capital_flow, currency,
      original_balance, service_charge, balance_change, existing_balance,
      order_serial, remark, wallet_id, wallet_type, create_time, utype, is_deleted,
      sync, agents, sales, channel_code, audit_rate, usd_service_charge,
      usd_balance_change, micro_time, operator_role, operation_mode_id
    ) VALUES (
      '{new_number}', 'app972e7ff6917d', '{customer_id}',
      'withdrawal', 'bank_transfer', 'wallet_to_outside', 'USD', {last_balance}, 0,
      {amount}, ({last_balance}-{amount}), '{order_serial}', '#{order_serial}手动修复',
      '{wallet_id}', 'transaction', '2024-08-28 09:00:00', '{transaction_type}', 0,
      1, NULL, NULL, NULL, 1, 0,  {amount}, {var_microtime}, '{transaction_type}', 120102
    );
    """
    sql_statements.append(sql3.strip())
    sql_statements.append('\n')
    sql_statements.append('\n')

    var_microtime=var_microtime+1

    print(f"""select * from (select uuid,existing_balance from {node} where wallet_id = '{wallet_id}' order by micro_time desc limit 1) t{index}  union """)

    # print(
    #     f""" select * from (select balance = balance - {amount},
    #   frozen_balance = frozen_balance - {amount} from api_wallet where id = '{wallet_id}') t{index} union all """)

# 将生成的SQL语句写入文件
output_file = '/Users/chenhao/Documents/data_fix/output.sql'
with open(output_file, 'w') as file:
    file.write('\n\n'.join(sql_statements))

print(f"SQL statements have been written to {output_file}")
