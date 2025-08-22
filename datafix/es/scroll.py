#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
读取 ES /_stats/search?level=indices 的 JSON，
用 pandas 排序后导出 Excel（优先 openpyxl，其次 xlsxwriter；都没有则导出 CSV）。
"""

from pathlib import Path
import json
import pandas as pd

# ====================== 静态参数（按需修改） ======================
INPUT_JSON    = "/Users/chenhao/Documents/es/es1.json"           # /_stats/search 的响应文件
OUTPUT_XLSX   = "/Users/chenhao/Documents/es/scroll_stats1.xlsx"    # 目标 .xlsx 文件；若无引擎将自动回退为 .csv
SHEET_NAME    = "scroll_stats"
TOP_N         = 0                      # 0=全部；>0 仅前 N
DROP_ZERO     = False                  # True 丢弃 scroll_current=0 的索引
ADD_TOTAL_ROW = True                   # 末尾追加 TOTAL 汇总行
# ================================================================

def _to_int(x, default=0):
    try:
        return int(x)
    except Exception:
        try:
            return int(float(x))
        except Exception:
            return default

def load_df(json_path: Path) -> pd.DataFrame:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    rows = []
    for name, v in (data.get("indices") or {}).items():
        s = (((v or {}).get("total") or {}).get("search")) or {}
        rows.append({
            "index": name,
            "scroll_current": _to_int(s.get("scroll_current", 0)),
            "scroll_total":   _to_int(s.get("scroll_total",   0)),
        })
    df = pd.DataFrame(rows)

    if DROP_ZERO:
        df = df[df["scroll_current"] != 0]

    # 排序：先 current 再 total（稳定排序，便于二级键）
    df = df.sort_values(["scroll_current", "scroll_total"],
                        ascending=[False, False], kind="mergesort")
    if TOP_N and TOP_N > 0:
        df = df.head(TOP_N)

    if ADD_TOTAL_ROW and not df.empty:
        total = pd.DataFrame([{
            "index": "TOTAL",
            "scroll_current": int(df["scroll_current"].sum()),
            "scroll_total":   int(df["scroll_total"].sum()),
        }])
        df = pd.concat([df, total], ignore_index=True)
    return df

def _autosize_openpyxl(ws, df: pd.DataFrame):
    # 根据内容长度自动列宽
    from openpyxl.utils import get_column_letter
    for idx, col in enumerate(df.columns, start=1):
        max_len = max([len(str(col))] + [len(str(v)) for v in df[col].fillna("")])
        ws.column_dimensions[get_column_letter(idx)].width = min(max(10, max_len + 2), 60)

def _autosize_xlsxwriter(ws, df: pd.DataFrame):
    for i, col in enumerate(df.columns):
        max_len = max(len(str(col)), *(len(str(v)) for v in df[col].fillna("")))
        ws.set_column(i, i, min(max(10, max_len + 2), 60))

def save_excel(df: pd.DataFrame, out_path: Path):
    # 选引擎：openpyxl -> xlsxwriter -> 回退 csv
    engine = None
    try:
        import openpyxl  # noqa: F401
        engine = "openpyxl"
    except Exception:
        try:
            import xlsxwriter  # noqa: F401
            engine = "xlsxwriter"
        except Exception:
            engine = None

    if engine:
        with pd.ExcelWriter(out_path, engine=engine) as writer:
            df.to_excel(writer, index=False, sheet_name=SHEET_NAME)
            ws = writer.sheets[SHEET_NAME]
            if engine == "openpyxl":
                ws.freeze_panes = "A2"
                _autosize_openpyxl(ws, df)
            else:
                ws.freeze_panes(1, 0)
                _autosize_xlsxwriter(ws, df)
        print(f"已生成 Excel：{out_path.resolve()}  （引擎: {engine}，行数: {len(df)}）")
    else:
        # 回退：写 CSV
        csv_path = out_path.with_suffix(".csv")
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"未检测到 openpyxl/xlsxwriter，已回退生成 CSV：{csv_path.resolve()}")

def main():
    in_path = Path(INPUT_JSON)
    if not in_path.exists():
        raise SystemExit(f"输入文件不存在：{in_path}")
    df = load_df(in_path)
    save_excel(df, Path(OUTPUT_XLSX))

if __name__ == "__main__":
    main()
