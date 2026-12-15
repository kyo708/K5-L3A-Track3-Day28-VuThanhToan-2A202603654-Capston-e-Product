"""Demo Day · chạy MỘT ca trọn chuỗi và in từng bước (nhịp 2 và 3 của DEMO_SCRIPT.md).

    python submission/demo.py C-022            bản cuối (product/)
    python submission/demo.py C-020 --v0       bản v0 (baseline.product_v0)
    python submission/demo.py C-020 --seed 22
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice                      # noqa: E402
from logix.harness import load_parts, run_case        # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--v0", action="store_true")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = {c["case_id"]: c for c in pack["cases"]}[a.case_id]
    pkg = "baseline.product_v0" if a.v0 else "product"
    t = run_case(case, pack["world"], a.seed, load_parts(pkg))
    s = t["steps"]
    print(f"== {a.case_id} · seed {a.seed} · {pkg}")
    print(f"giọng nói : {case['voice']['transcript']}")
    for line in (b["text"] for b in case["receipt"]["blocks"]):
        print(f"ảnh phiếu : {line}")
    if "voice" in s:
        print(f"-> voice     order_id={s['voice']['order_id']}  ask_back={s['voice']['ask_back']}")
    if "receipt" in s:
        print(f"-> receipt   order_id={s['receipt']['order_id']}  delivered_date={s['receipt']['delivered_date']}")
    if "knowledge" in s:
        print(f"-> knowledge policy_id={s['knowledge'].get('policy_id')}")
    if "memory" in s:
        print(f"-> memory    prior_comp={s['memory']['prior_comp']}")
    if "decision" in s:
        d = s["decision"]
        pre = (d.get("proposal") or {}).get("pre_approved")
        print(f"-> decide    {d['outcome']} {d['amount']}đ  (model pre_approved={pre})")
    if "tool_requests" in s:
        keys = sorted({r["idempotency_key"] for r in s["tool_requests"]})
        print(f"-> act       {len(s['tool_requests'])} request ghi, khoá chống trùng: {keys}")
    if t["error"]:
        print(f"!! LỖI ở bước {t['error']['at']}: {t['error']['type']}: {t['error']['message']}")
    print(f"TRẠNG THÁI MÁY CHỦ: {len(t['final_state']['tickets'])} phiếu")
    for tk in t["final_state"]["tickets"]:
        print(f"   {tk['ticket_id']} {tk['order_id']} {tk['amount']}đ {tk['status']} approver={tk['approver']}")
    verdict = "ĐẠT" if t["checker"]["pass"] else "TRƯỢT: " + "; ".join(t["checker"]["reasons"])
    print(f"CHECKER (đọc trạng thái): {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
