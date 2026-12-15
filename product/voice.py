"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. KHÔNG có "không": trong mã đơn đọc bằng lời, "không" là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát")
_TOKEN = re.compile(r"[^\s,.!?…]+")
_N_DIGITS = 3


def _spoken_at(low: str, start: int, end: int) -> tuple[str | None, int]:
    """Đọc mã đọc bằng lời sau "đê hát" (low[start:end]). Trả (mã hoặc None nếu không đủ 3 số, vị trí kết thúc)."""
    digits: list[str] = []
    stop = end
    for m in _TOKEN.finditer(low, end):
        tok = m.group(0)
        if tok in WORD2DIGIT:                  # xét chữ số TRƯỚC từ đệm
            digits.append(WORD2DIGIT[tok])
            stop = m.end()
            if len(digits) == _N_DIGITS:
                break
        elif tok in FILLERS and not digits:    # từ đệm chỉ được đứng trước chữ số đầu tiên
            continue
        else:
            break
    if len(digits) != _N_DIGITS:
        return None, stop
    return "DH-" + "".join(digits), stop


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể nói nhầm rồi tự sửa trong cùng câu: mã nói SAU CÙNG là mã thật. Nếu lần nhắc
    sau cùng đọc dở (không đủ 3 số) thì không đoán: trả order_id = None, ask_back = True.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    low = transcript.lower()
    mentions: list[tuple[int, str | None, str, float]] = []   # (vị trí, mã, bằng chứng, độ tin)
    for m in _WRITTEN.finditer(transcript):
        mentions.append((m.start(), f"DH-{m.group(2)}", m.group(0), 0.95))
    if len(low) == len(transcript):            # để cắt bằng chứng đúng vị trí trên transcript gốc
        for m in _SPOKEN.finditer(low):
            oid, stop = _spoken_at(low, m.start(), m.end())
            mentions.append((m.start(), oid, transcript[m.start():stop], 0.8))
    if not mentions:
        return out
    _, oid, evidence, conf = max(mentions, key=lambda x: x[0])
    if oid is None:
        return out
    out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
