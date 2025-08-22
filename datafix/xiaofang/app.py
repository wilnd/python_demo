# app.py
import os
import re
import logging
import datetime
import unicodedata
from pathlib import Path
from logging.handlers import RotatingFileHandler
from flask import Flask, request, render_template_string, send_file, jsonify, url_for
from werkzeug.utils import secure_filename
from openpyxl import load_workbook

# ================= 日志配置 =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# 额外写入文件，页面可查看
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"
if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(file_handler)

# ================= 常量配置 =================
UPLOAD_DIR = Path("uploads")
RESULT_DIR = Path("results")
UPLOAD_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

COLS = ["早", "中", "晚"]
ACTUAL_COL = "实际使用/片"
GRANT_COL = "发放剂量/片"
RECOVER_COL = "实际回收/片"
HEADER_ROW = 2

# ================= 工具函数 =================
def normalize(name: str) -> str:
    if not name:
        return ""
    return str(name).replace("／", "/").replace("\\", "/").replace("\n", "").replace(" ", "").strip()

def parse_number(val):
    """鲁棒数字解析：
    - 直接支持数字类型
    - 统一全角到半角
    - 支持千分位、中文逗号
    - 支持中文句号
    - 支持括号负数 (123.4)
    - 在任意位置匹配第一个数字
    """
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)

    s = str(val).strip()
    s = unicodedata.normalize("NFKC", s)        # 全角 -> 半角
    neg = False
    if re.fullmatch(r"\(\s*[\d,．.\s]+\s*\)", s):
        neg = True
        s = s.strip("() ")

    s = s.replace(",", "").replace("，", "")     # 去千分位
    s = s.replace("．", ".")                     # 中文句号

    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    num = float(m.group(0))
    return -num if neg and num >= 0 else num

def find_col_indexes(ws, targets):
    col_map = {}
    norm_targets = [normalize(t) for t in targets]
    for col in range(1, ws.max_column + 1):
        val = ws.cell(HEADER_ROW, col).value
        if normalize(val) in norm_targets:
            col_map[normalize(val)] = col
    return col_map

def sum_column(ws, col_idx):
    if not col_idx:
        return 0.0
    total = 0.0
    for row in range(HEADER_ROW + 1, ws.max_row + 1):
        v = parse_number(ws.cell(row, col_idx).value)
        if v is not None:
            total += v
    return total

def process_excel(file_path: Path) -> Path:
    logger.info(f"开始处理文件: {file_path}")
    # 用 data_only=True 读取到公式缓存值（不改变原文件已有样式与颜色）
    wb = load_workbook(file_path, data_only=True)

    for ws in wb.worksheets:
        logger.info(f"处理 sheet: {ws.title}")

        col_idx = find_col_indexes(ws, [*COLS, ACTUAL_COL, GRANT_COL, RECOVER_COL])

        total_row = ws.max_row + 1
        ws.cell(total_row, 1).value = "合计"

        # 三列求和（早/中/晚）
        three_sums = {}
        for col in COLS:
            key = normalize(col)
            if key in col_idx:
                val = sum_column(ws, col_idx[key])
                ws.cell(total_row, col_idx[key]).value = val
                three_sums[col] = val
        sum_three_total = sum(three_sums.values())

        # 实际使用
        sum_actual = sum_column(ws, col_idx.get(normalize(ACTUAL_COL)))
        if col_idx.get(normalize(ACTUAL_COL)):
            ws.cell(total_row, col_idx[normalize(ACTUAL_COL)]).value = sum_actual

        # 发放剂量
        sum_grant = sum_column(ws, col_idx.get(normalize(GRANT_COL)))
        if col_idx.get(normalize(GRANT_COL)):
            ws.cell(total_row, col_idx[normalize(GRANT_COL)]).value = sum_grant

        # 实际回收
        sum_recover = sum_column(ws, col_idx.get(normalize(RECOVER_COL)))
        if col_idx.get(normalize(RECOVER_COL)):
            ws.cell(total_row, col_idx[normalize(RECOVER_COL)]).value = sum_recover

        # 校验 + 差值（追加在当前最大列之后，不影响原列的颜色/样式）
        start_check_col = ws.max_column + 1

        ws.cell(total_row - 1, start_check_col).value = "三列合计=实际使用?"
        ws.cell(total_row,     start_check_col).value = "是" if round(sum_three_total, 6) == round(sum_actual, 6) else "否"
        ws.cell(total_row - 1, start_check_col + 1).value = "差值(三列-实际使用)"
        ws.cell(total_row,     start_check_col + 1).value = round(sum_three_total - sum_actual, 6)

        ws.cell(total_row - 1, start_check_col + 2).value = "发放-使用=回收?"
        ws.cell(total_row,     start_check_col + 2).value = "是" if round(sum_grant - sum_actual, 6) == round(sum_recover, 6) else "否"
        ws.cell(total_row - 1, start_check_col + 3).value = "差值(发放-使用-回收)"
        ws.cell(total_row,     start_check_col + 3).value = round(sum_grant - sum_actual - sum_recover, 6)

        logger.info(
            f"[完成] {ws.title}: 三列合计={sum_three_total}, 使用={sum_actual}, 发放={sum_grant}, 回收={sum_recover}"
        )

    out_file = RESULT_DIR / f"{file_path.stem}_分析结果_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(out_file)
    logger.info(f"文件处理完成, 输出: {out_file}")
    return out_file

# ================= Flask 页面 =================
app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>Excel分析工具</title>
  <style>
    body { font-family: -apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial;
           margin: 24px; line-height: 1.5; }
    h2 { margin-bottom: 8px; }
    form, .card { border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; margin-bottom: 24px; }
    input[type="text"] { padding: 6px 10px; border: 1px solid #d1d5db; border-radius: 8px; }
    input[type="file"] { padding: 6px; }
    button, input[type="submit"] { padding: 8px 14px; border-radius: 10px; border: 1px solid #1f2937;
                                   background: #111827; color: #fff; cursor: pointer; }
    button:disabled, input[type="submit"]:disabled { opacity: .6; cursor: not-allowed; }
    .muted { color: #6b7280; font-size: 13px; }
    .list a { text-decoration: none; }
    .list li { margin: 6px 0; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
    .mono { font-family: ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; white-space: pre-wrap; }
    code { background: #f3f4f6; padding: 2px 6px; border-radius: 6px; }
  </style>
</head>
<body>
  <h2>Excel 分析工具</h2>

  <form method="post" enctype="multipart/form-data">
    <div class="grid">
      <div class="card">
        <h3>上传并分析</h3>
        <p class="muted">支持一次上传多个文件。结果会写入 <code>results/</code>，并在下面显示下载链接。</p>
        <p>
          <label>选择文件（可多选）：</label><br/>
          <input type="file" name="files" multiple required>
        </p>
        <p>
          <label>结果子目录（可选）：</label><br/>
          <input type="text" name="subdir" placeholder="例如：2025-08-22-早班">
          <span class="muted">不填则直接放到 <code>results/</code></span>
        </p>
        <input type="submit" value="上传并分析">
      </div>

      <div class="card">
        <h3>最近结果</h3>
        <ul class="list">
          {% for f in recent_files %}
            <li>
              <a href="{{ url_for('download', filename=f['name']) }}">{{ f['name'] }}</a>
              <span class="muted">（{{ f['mtime'] }}，{{ f['size_kb'] }} KB）</span>
            </li>
          {% else %}
            <li class="muted">暂无结果文件</li>
          {% endfor %}
        </ul>
      </div>
    </div>

    {% if download_urls %}
    <div class="card">
      <h3>本次分析完成</h3>
      <ul class="list">
        {% for u in download_urls %}
          <li><a href="{{ u }}">{{ u }}</a></li>
        {% endfor %}
      </ul>
    </div>
    {% endif %}
  </form>

  <div class="card">
    <h3>运行日志</h3>
    <p class="muted">展示最近 {{ log_lines }} 行。分析时可点“刷新日志”。</p>
    <p>
      <button type="button" onclick="reloadLogs()">刷新日志</button>
    </p>
    <div id="logs" class="mono"></div>
  </div>

<script>
async function reloadLogs() {
  const res = await fetch("/logs?lines=400");
  const data = await res.json();
  document.getElementById("logs").textContent = data.content || "(暂无日志)";
}
reloadLogs();
</script>
</body>
</html>
"""

def list_recent_results(limit=20):
    items = []
    if RESULT_DIR.exists():
        for p in sorted(RESULT_DIR.glob("**/*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True):
            st = p.stat()
            items.append({
                "name": str(p.relative_to(RESULT_DIR)),
                "mtime": datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                "size_kb": max(1, st.st_size // 1024),
            })
            if len(items) >= limit:
                break
    return items

@app.route("/", methods=["GET", "POST"])
def index():
    download_urls = []
    subdir = request.form.get("subdir", "").strip() if request.method == "POST" else ""
    target_dir = RESULT_DIR

    if subdir:
        safe = secure_filename(subdir)  # 防止非法路径
        if safe:
            target_dir = RESULT_DIR / safe
            target_dir.mkdir(parents=True, exist_ok=True)

    if request.method == "POST":
        files = request.files.getlist("files")
        if not files:
            return "未选择文件", 400

        for f in files:
            if not f or f.filename == "":
                continue
            save_path = UPLOAD_DIR / secure_filename(f.filename)
            f.save(save_path)
            logger.info(f"[上传] 文件已保存: {save_path}")

            result_file = process_excel(save_path)

            # 如果指定了子目录，则移动结果到子目录下
            if target_dir != RESULT_DIR:
                final_path = target_dir / result_file.name
                final_path.parent.mkdir(parents=True, exist_ok=True)
                result_file.replace(final_path)
                result_file = final_path

            rel_name = str(result_file.relative_to(RESULT_DIR))
            download_urls.append(f"/download/{rel_name}")
            logger.info(f"[完成] 下载链接: /download/{rel_name}")

    return render_template_string(
        HTML,
        download_urls=download_urls,
        recent_files=list_recent_results(),
        log_lines=400,
    )

@app.route("/download/<path:filename>")
def download(filename):
    file_path = RESULT_DIR / filename
    if not file_path.exists():
        return "文件不存在", 404
    return send_file(file_path, as_attachment=True)

@app.route("/logs")
def logs():
    try:
        n = int(request.args.get("lines", "400"))
    except ValueError:
        n = 400
    if not LOG_FILE.exists():
        return jsonify({"content": ""})
    with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as fp:
        lines = fp.readlines()
        tail = "".join(lines[-n:])
    return jsonify({"content": tail})

if __name__ == "__main__":
    # 监听所有地址，端口 9080
    app.run(host="0.0.0.0", port=9080)
