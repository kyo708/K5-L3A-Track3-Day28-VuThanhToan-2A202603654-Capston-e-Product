"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date

TRUSTED_SOURCE = "policy_db"


def _as_date(value) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def is_valid_on(policy: dict, day: date) -> bool:
    """Có hiệu lực cần HAI mốc, tính cả hai đầu: valid_from ≤ day ≤ valid_to (valid_to None = chưa hết)."""
    start, end = _as_date(policy.get("valid_from")), policy.get("valid_to")
    if start is None or day < start:
        return False
    if end is None:
        return True
    end_d = _as_date(end)
    return end_d is not None and day <= end_d


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    d = _as_date(day)
    if d is None:
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không đúng dạng ISO"}
    valid = [p for p in policies if p.get("source") == TRUSTED_SOURCE and is_valid_on(p, d)]
    if not valid:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    # Không phụ thuộc thứ tự danh sách: nếu có chồng lấn, lấy điều khoản bắt đầu muộn nhất.
    best = max(valid, key=lambda p: p["valid_from"])
    return {**best, "abstain": False}
