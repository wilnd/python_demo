import pandas as pd

def main():
    # 配置：修改为你的文件名和 Sheet 名称
    excel_file = "/Users/chenhao/Documents/123.xlsx"
    sheet1 = "Sheet1"
    sheet2 = "Sheet2"

    # 读取两个 Sheet
    df1 = pd.read_excel(excel_file, sheet_name=sheet1)
    df2 = pd.read_excel(excel_file, sheet_name=sheet2)

    # 只保留两表共有的列，并按列名排序保证一致性
    common_cols = sorted(df1.columns.intersection(df2.columns))
    df1 = df1[common_cols]
    df2 = df2[common_cols]

    # 找出 df2 中未在 df1 出现的行
    merged = df2.merge(df1, how='left', indicator=True)
    diff = merged[merged['_merge'] == 'left_only'].drop(columns=['_merge'])

    # 在控制台输出结果
    if diff.empty:
        print("✅ 所有 Sheet2 的行都出现在 Sheet1 中。")
    else:
        print("❌ 以下行在 Sheet2 中存在，但未在 Sheet1 中出现：")
        # to_string 可确保打印所有列和值
        print(diff.to_string(index=False))

if __name__ == "__main__":
    main()
