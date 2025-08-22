import random
import datetime
import hashlib

# 设置文件路径
output_file = '/Users/chenhao/Documents/sql/api_orders_flow_inserts.sql'

# 生成插入语句的函数
def generate_insert_statements(num_records=1000000):
    statements = []
    for i in range(1, num_records + 1):
        # 生成唯一数据
        appid = f"app{random.randint(1, 100)}"
        uuid = f"uuid{random.randint(1, 10000)}"
        serial = f"order_{i}"  # 使用 i 来确保唯一性
        fund_serial = f"fund_{i}"
        account = f"account_{random.randint(1, 500)}"
        transaction_id = f"txn_{i}"  # 使用 i 来确保唯一性
        company = f"company_{random.randint(1, 10)}"
        deposit_voucher = f"voucher_{random.randint(1, 100)}"
        operation_type = random.choice(['transfer', 'deposit', 'withdrawal'])
        operation_mode = random.choice([
            'online_payment', 'telegraphic_deposit', 'bank_transfer', 'internal_transfer',
            'internal_out', 'withdrawal_recall', 'system_deposit', 'system_withdrawal',
            'digital_deposit', 'digital_withdrawal', 'telegraphic_withdrawal',
            'diff_name_transfer_in', 'remittance_deposit', 'social_transfer',
            'diff_name_transfer_out', 'share_profit_into', 'third_withdrawal',
            'tx_digital_deposit', 'third_deposit'
        ])
        capital_flow = random.choice([
            'wallet_to_mt4', 'mt4_to_wallet', 'wallet_to_outside', 'system_to_wallet',
            'wallet_to_wallet', 'outside_to_wallet', 'mt4_to_mt4', 'outside_to_security',
            'security_to_outside', 'wallet_to_security', 'security_to_wallet'
        ])
        rate = round(random.uniform(1, 2), 15)
        original_currency = 'USD'
        target_currency = 'CNY'
        original_balance = round(random.uniform(1000, 5000), 8)
        balance_change = round(random.uniform(100, 500), 8)
        request_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        pay_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        payed = random.randint(0, 1)
        status = random.choice([
            'wait', 'reject', 'pass', 'withdrawal_recall', 'cancel', 'success', 'fail',
            'wait_remittance', 'wait_appeal', 'recall_review', 'again_remittance', 'invalid'
        ])
        arrival_amount = round(random.uniform(100, 500), 8)

        # 使用哈希生成唯一的 tx_hash
        tx_hash = hashlib.sha256(f"{serial}_{transaction_id}".encode()).hexdigest()

        # 构造 SQL 插入语句
        insert_statement = (
            f"INSERT INTO api_orders_flow (appid, uuid, serial, fund_serial, account, transaction_id, company, "
            f"deposit_voucher, operation_type, operation_mode, capital_flow, rate, original_currency, "
            f"target_currency, original_balance, balance_change, request_time, pay_time, payed, status, "
            f"arrival_amount, tx_hash) VALUES ('{appid}', '{uuid}', '{serial}', '{fund_serial}', '{account}', '{transaction_id}', "
            f"'{company}', '{deposit_voucher}', '{operation_type}', '{operation_mode}', '{capital_flow}', {rate}, "
            f"'{original_currency}', '{target_currency}', {original_balance}, {balance_change}, '{request_time}', "
            f"'{pay_time}', {payed}, '{status}', {arrival_amount}, '{tx_hash}');"
        )

        # 添加到语句列表
        statements.append(insert_statement)

    return statements

# 生成SQL语句并写入.sql文件
statements = generate_insert_statements()

with open(output_file, 'w') as f:
    for statement in statements:
        f.write(statement + '\n')

print(f"SQL statements exported to {output_file}")
