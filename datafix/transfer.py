import opencc

# 创建转换器实例 (简体到繁体)
converter = opencc.OpenCC('s2t')  # s2t: Simplified to Traditional

while True:
    # 动态输入：从用户获取简体中文字符串
    simplified_chinese = input("请输入需要转换的简体中文文本（输入 'exit' 退出）：\n")

    # 检查用户是否输入 'exit'，如果是则退出循环
    if simplified_chinese.lower() == 'exit':
        print("程序已退出。")
        break

    # 执行转换
    traditional_chinese = converter.convert(simplified_chinese)

    # 输出结果
    print(f"简体中文: {simplified_chinese}")
    print(f"繁体中文: {traditional_chinese}\n")
