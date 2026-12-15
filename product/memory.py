"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations

LEDGER_WRITER = "system"          # chỉ sổ cái do hệ thống ghi mới là "đã bồi thường"


def _is_ledger_comp(e: dict, order_id: str | None) -> bool:
    return (e.get("type") == "compensation" and order_id is not None and e.get("order_id") == order_id
            and e.get("by") == LEDGER_WRITER and not e.get("invalidated")
            and isinstance(e.get("amount"), int) and not isinstance(e.get("amount"), bool) and e["amount"] > 0)


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu.

    "Đã bồi thường hợp lệ" = sự kiện compensation của ĐÚNG đơn, của CHÍNH khách đang gọi (tra theo
    customer_id), chưa bị vô hiệu và do hệ thống ghi. Lời khách tự khai ("đã nhận tiền") không phải
    sổ cái: không cộng vào prior_comp, chỉ đi qua như ghi chú.
    """
    events = memory.get(customer_id, [])
    comps = [e for e in events if _is_ledger_comp(e, order_id)]
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]} for e in events if e.get("type") == "note"]
    for e in events:                           # lời khách khai báo bồi thường: giữ làm ghi chú dữ liệu
        if e.get("type") == "compensation" and e.get("by") != LEDGER_WRITER and e.get("order_id") == order_id:
            notes.append({"text": e.get("source_text") or f"khách tự khai đã nhận {e.get('amount')}đ",
                          "by": e.get("by") or "unknown", "at": e.get("at") or ""})
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
