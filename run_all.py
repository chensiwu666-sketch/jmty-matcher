# -*- coding: utf-8 -*-
"""一条命令跑完：抓取 → 抽关键词 → 匹配 → 生成 report.html。日志落盘到 logs/。"""
import subprocess, sys, os, logging
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
LIMIT = sys.argv[1] if len(sys.argv) > 1 else "36"

from jmty import setup_logging
setup_logging()

for script, args in [("stage1_wanted.py", "3"), ("stage2_keywords.py", LIMIT),
                     ("stage3_match.py", LIMIT), ("stage4_html.py", "")]:
    logging.info(f"=== {script} ===")
    r = subprocess.run([PY, os.path.join(HERE, script)] + ([args] if args else []),
                       cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace")
    for line in r.stdout.splitlines():
        logging.info(line)
    if r.returncode != 0:
        logging.error(f"{script} 失败（exit {r.returncode}）")
        sys.exit(r.returncode)
# 结果追加入库（价格走势/新出现/跌价的历史）
try:
    import db
    from jmty import load_json
    rid = db.save_round(load_json("results.json"))
    logging.info(f"历史已入库（run #{rid}）")
except Exception as e:
    logging.warning(f"历史入库失败（不影响主流程）：{e}")
logging.info("OK -> report.html")
