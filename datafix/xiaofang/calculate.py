#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
逐个 Sheet：
1) 统计 早/中/晚 各自合计 + “三列合计”；
2) 统计 发放剂量/片、实际使用/片、实际回收/片 合计；
   - 含括号或文字时仅取数字；支持全角数字、千分位、公式（读取计算值）；
3) 在数据最后一行写入所有合计；在该行上方一行写入：
   - 三列合计
   - 三列合计=实际使用?
   - 发放-使用=回收?
4) 两项校验写入“是 / 否(差X)”；
5) 自动切分覆盖到合计行的合并单元格，避免 MergedCell 只读错误；
6) 导出文件名自动带时间戳（或可配置覆盖原文件）。
"""

import re
from pathlib import Path
from datetime import datetime
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

# ========= 常量配置（按需修改） =========
EXCEL_FILE = "/Users/chenhao/code/finpoint/python_demo/excel/THDB0225L03-site15-药物监查表-20240807.xlsx"  # Excel 路径
HEADER_ROW = 2                                                     # 表头行号（如表头在第2行就填 2）

COLS_3 = ["早", "中", "晚"]                                        # 三列合计的三列名
ACTUAL_COL  = "实际使用/片"                                        # 实际使用列（两项校验都用）
GRANT_COL   = "发放剂量/片"                                        # 发放列
RECYCLE_COL = "实际回收/片"                                        # 回收列

OVERWRITE_INPUT = False                                            # True=覆盖原文件；False=生成时间戳文件
# =====================================


def normalize(name: str) -> str:
    """列名归一化：去空白/换行，斜杠统一为 /。"""
    if not name:
        return ""
    return (
        str(name)
        .replace("／", "/").replace("\\", "/")
        .replace("\n", "").replace(" ", "").strip()
    )

# 全角转半角映射；包含数字、逗号、小数点、正负号
_FULL2HALF = str.maketrans("０１２３４５６７８９，．＋－", "0123456789,.+-")

# 任意位置的数字（支持 1,200 / ８００ / 50.5）
_NUM_ANY = re.compile(r"(?P<num>[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)")

TOTAL_KEYWORDS = ("合计", "总计", "小计")


def parse_number_anywhere(val):
    """
    在任意位置找第一个数字；支持全角/千位/括号说明等。
    例：'１,２００（说明）' -> 1200.0；'约 50 片' -> 50.0；'8（备用药）' -> 8.0
    """
    if val is None:
        return None
    s = str(val).strip().translate(_FULL2HALF)
    m = _NUM_ANY.search(s)
    if not m:
        return None
    try:
        return float(m.group("num").replace(",", ""))
    except Exception:
        return None


def parse_number_loose(val):
    """宽松解析纯数字字符串/数值（用于 早/中/晚 的普通求和）。"""
    if val is None:
        return None
    s = str(val).strip().translate(_FULL2HALF)
    try:
        return float(s)
    except Exception:
        return None


def find_col_indexes(ws, targets):
    """在 HEADER_ROW 找列，返回 {目标名: 列索引}（可能缺失）。"""
    col_map = {}
    for c in range(1, ws.max_column + 1):
        v = ws.cell(HEADER_ROW, c).value
        if normalize(v) == "":
            continue
        for t in targets:
            if normalize(t) == normalize(v):
                col_map[t] = c
    return col_map


def is_total_row(ws, row: int) -> bool:
    """判断这一行是否为合计/总计/小计行（任一单元格含关键词即视为是）。"""
    for c in range(1, ws.max_column + 1):
        v = ws.cell(row, c).value
        if isinstance(v, str) and any(k in v for k in TOTAL_KEYWORDS):
            return True
    return False


def last_data_row_by_targets(ws, target_cols, parser):
    """
    自底向上找“最后一个含数字”的行作为数据尾（不被中途小计/合计影响）。
    target_cols: 用于探测的列索引列表。
    """
    start = HEADER_ROW + 1
    for r in range(ws.max_row, start - 1, -1):
        for c in target_cols:
            if not c:
                continue
            v = ws.cell(r, c).value
            if parser(v) is not None:
                return r
    return HEADER_ROW  # 无数据则返回表头行


def sum_column(ws, col_idx, parser, end_row):
    """
    在 [HEADER_ROW+1, end_row] 范围按 parser 求和；
    跳过“合计/总计/小计”行，避免把旧合计计入。
    """
    if not col_idx:
        return None
    total = 0.0
    start = HEADER_ROW + 1
    if end_row < start:
        return 0.0
    for r in range(start, end_row + 1):
        if is_total_row(ws, r):
            continue
        v = parser(ws.cell(r, col_idx).value)
        if v is not None:
            total += v
    return total


# ===== 合并单元格安全写入 =====
def _split_merge_on_row(ws, row: int, col: int):
    """
    若 (row, col) 位于某个合并区域内，则将该合并区域在该行“切开”，
    让 row 这一行不再被合并。仅处理纵向合并（常见场景）。
    """
    target = None
    for mr in list(ws.merged_cells.ranges):
        if mr.min_row <= row <= mr.max_row and mr.min_col <= col <= mr.max_col:
            target = mr
            break
    if not target:
        return

    # 解除原合并
    ws.unmerge_cells(str(target))

    # 重新合并“上半段”
    if target.min_row <= row - 1:
        ws.merge_cells(
            start_row=target.min_row, start_column=target.min_col,
            end_row=row - 1, end_column=target.max_col
        )
    # 重新合并“下半段”
    if row + 1 <= target.max_row:
        ws.merge_cells(
            start_row=row + 1, start_column=target.min_col,
            end_row=target.max_row, end_column=target.max_col
        )


def set_cell_value_safely(ws, row: int, col: int, value):
    """写值前若处于合并区，先把该行从合并区切开，再写值。"""
    _split_merge_on_row(ws, row, col)
    ws.cell(row, col).value = value


def main():
    input_path = Path(EXCEL_FILE)
    if not input_path.exists():
        raise SystemExit(f"找不到文件：{input_path}")

    # data_only=True 读取公式计算后的值
    wb = load_workbook(str(input_path), data_only=True)
    problem_sheets = []

    for ws in wb.worksheets:
        # 找列索引
        targets = list(COLS_3) + [ACTUAL_COL, GRANT_COL, RECYCLE_COL]
        col_idx = find_col_indexes(ws, targets)

        # 用尽量多的列做“数据尾行探测”
        probe_cols = [col_idx.get(x) for x in (GRANT_COL, ACTUAL_COL, RECYCLE_COL) if x in col_idx] + \
                     [col_idx.get(x) for x in COLS_3 if x in col_idx]
        end_row = last_data_row_by_targets(ws, probe_cols, parser=parse_number_anywhere)

        # ===== 早/中/晚（宽松口径）=====
        sums_three = []
        for name in COLS_3:
            if name in col_idx:
                s = sum_column(ws, col_idx[name], parser=parse_number_loose, end_row=end_row)
                sums_three.append((name, s))
        sum_three_total = sum(v for _, v in sums_three) if sums_three else None

        # ===== 发放/使用/回收（统一“任意位置数字口径”）=====
        sum_grant = sum_column(ws, col_idx.get(GRANT_COL),  parser=parse_number_anywhere, end_row=end_row) if GRANT_COL  in col_idx else None
        sum_use   = sum_column(ws, col_idx.get(ACTUAL_COL), parser=parse_number_anywhere, end_row=end_row) if ACTUAL_COL in col_idx else None
        sum_recy  = sum_column(ws, col_idx.get(RECYCLE_COL),parser=parse_number_anywhere, end_row=end_row) if RECYCLE_COL in col_idx else None

        # 校验1使用的“实际使用合计”与发放/回收同口径
        sum_actual_for_eq1 = sum_use

        # ===== 写合计行（紧跟数据尾行）=====
        total_row = end_row + 1
        set_cell_value_safely(ws, total_row, 1, "合计")

        # 早/中/晚合计写回
        for name, val in sums_three:
            set_cell_value_safely(ws, total_row, col_idx[name], val)

        # 发放/使用/回收合计写回
        if sum_grant is not None:
            set_cell_value_safely(ws, total_row, col_idx[GRANT_COL], sum_grant)
        if sum_use is not None:
            set_cell_value_safely(ws, total_row, col_idx[ACTUAL_COL], sum_use)
        if sum_recy is not None:
            set_cell_value_safely(ws, total_row, col_idx[RECYCLE_COL], sum_recy)

        # 扩展列（放在当前最右侧之后）
        initial_max_col = ws.max_column
        sum3_col = initial_max_col + 1
        eq1_col  = initial_max_col + 2
        eq2_col  = initial_max_col + 3

        # 在合计行上一行写标题，在合计行写数据/结果
        set_cell_value_safely(ws, total_row - 1, sum3_col, "三列合计")
        set_cell_value_safely(ws, total_row,     sum3_col, sum_three_total)

        set_cell_value_safely(ws, total_row - 1, eq1_col, "三列合计=实际使用?")
        if (sum_three_total is not None) and (sum_actual_for_eq1 is not None):
            diff1 = round(sum_three_total - sum_actual_for_eq1, 6)
            set_cell_value_safely(ws, total_row, eq1_col, "是" if diff1 == 0 else f"否(差{diff1})")
            eq1_pass = (diff1 == 0)
        else:
            set_cell_value_safely(ws, total_row, eq1_col, "数据缺失")
            eq1_pass = False

        set_cell_value_safely(ws, total_row - 1, eq2_col, "发放-使用=回收?")
        if (sum_grant is not None) and (sum_use is not None) and (sum_recy is not None):
            diff2 = round(sum_grant - sum_use - sum_recy, 6)
            set_cell_value_safely(ws, total_row, eq2_col, "是" if diff2 == 0 else f"否(差{diff2})")
            eq2_pass = (diff2 == 0)
        else:
            set_cell_value_safely(ws, total_row, eq2_col, "数据缺失")
            eq2_pass = False

        if not (eq1_pass and eq2_pass):
            problem_sheets.append(ws.title)

        print(f"[完成] 《{ws.title}》: "
              f"三列合计={sum_three_total}, 发放={sum_grant}, 使用={sum_use}, 回收={sum_recy}, "
              f"校验1={'通过' if eq1_pass else '未过'}, 校验2={'通过' if eq2_pass else '未过'}")

    # ===== 保存（时间戳文件名）=====
    if OVERWRITE_INPUT:
        out_path = input_path
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = input_path.with_name(f"{input_path.stem}_{ts}{input_path.suffix}")

    wb.save(str(out_path))

    if problem_sheets:
        print("\n以下工作表存在未通过的校验：")
        for s in problem_sheets:
            print(f" - {s}")
    else:
        print("\n所有工作表两项校验均通过。")

    print(f"\n已保存：{out_path}")


if __name__ == "__main__":
    main()
