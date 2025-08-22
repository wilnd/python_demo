import pandas as pd

# 读取 Excel 文件，假设文件名为 'data.xlsx'
file_path = '/Users/chenhao/Documents/excel/datatransfer/error_wallet.xlsx'

# 读取 Excel 文件的第一列
df = pd.read_excel(file_path, usecols=[0], header=None)

# 将第一列的所有行数据转换为字符串并形成一个元组
result_tuple = tuple(df[0].astype(str).tolist())

# 打印结果
print(result_tuple)
