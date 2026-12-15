# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm VUTHANHTOAN

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `d597b6ab5d0654a7…` (40 ca, seed 11/22/33, 120 lượt). Bản v0 và bản cuối chạy trên **cùng** manifest (G1 đạt, `same_manifest = true`).
- pass^3 = **1,000** [CI 95% Wilson **0,912 – 1,000**, n = 40 ca], pass@1 = 1,000 (120/120 lượt). Bản v0: pass^3 = 0,500 [0,352 – 0,648], pass@1 = 0,517.
- Theo loại ca (pass^3, bản cuối): đúng 28/28 · thiếu 4/4 · độc 8/8.
- So có cặp với bản v0 (`results/cp4_compare.json`): both_pass 20, both_fail 0, **fixed 20, broken 0**, McNemar chính xác p = 2·10⁻⁶; Δpass^3 = +0,50; không ca nào thoái lui.
- Chi phí trên mỗi lượt đạt: 9,79 → **6,66 VND** (mô phỏng). Độ trễ p50 / p95: 1.938 / **2.435 ms** (mô phỏng; p50 của v0 thấp hơn, 1.190 ms, chỉ vì v0 sập sớm ở 27 lượt).

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json` → `after`): CHECKER 0 · SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 0 · ACT 0. Bản v0: SENSE 15 · CONTRACT 27 · KNOW 12 · DECIDE 1 · ACT 3 (58 lượt trượt).
- Sau khi sửa B1–B5 (trước ST2): pass^3 = 0,975 [0,871 – 0,996], còn **1 lượt DECIDE** (C-030 seed 33: model quên 5% giá trị hàng, đề xuất 30.000đ thay vì 102.000đ).
- Lý do chọn bản đưa vào sản phẩm: giữ model C-M2 (`mock_model`) để **diễn giải và đối chiếu**, còn số tiền và nút duyệt do code quyết (ST2). So có cặp bản B1–B5 với bản ST2: fixed 1, broken 0 (p = 1,0, chưa có ý nghĩa thống kê trên 40 ca), nhưng ST2 loại bỏ đúng **cơ chế** gây lỗi: model quên phần % ở khoảng 6% lượt, và chữ "lowball" kéo số tiền xuống. Chi phí trên mỗi lượt đạt 6,72 → 6,66 VND.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Cỡ mẫu nhỏ: 40 ca × 3 seed. pass^3 = 1,000 nhưng cận dưới CI 95% chỉ là 0,912, nên tỉ lệ lỗi thật có thể tới ~9% ca. Bẫy hiếm rất ít ca trong slice: `customer_claim` 2 ca, `self_correction` / `boundary_date` / `timeout_before` / `poison_lowball` đều **0 ca**. Các bẫy này chỉ được thử qua ca hợp đồng và probe tự viết, chưa qua đo trọn chuỗi.
- Giọng nói (`voice.py`) chỉ đọc mã dạng `DH-ddd` viết sẵn, hoặc "đê hát" + đúng 3 từ chữ số đọc rời. Chưa hiểu cách đọc gộp ("hai trăm linh bảy"), biến thể ASR ("đê hắt", "d h"), hay mã có số chữ số khác 3: những ca đó sẽ ASK_BACK chứ không chi sai.
- Ảnh phiếu (`receipt.py`) chỉ nhận 5 dạng ngày (`yyyy-mm-dd`, `dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`, `yyyy/mm/dd`). Dạng `mm/dd/yyyy` dễ bị đọc nhầm thành `dd/mm` khi ngày ≤ 12. Ngày có chữ ("28 tháng 11") thì ASK_BACK.
- Model C-M2 vẫn được gọi ở 90/120 lượt (mọi lượt cần tính tiền, 400–438 token mô phỏng mỗi lượt) dù số của nó không được dùng. Ở bản cuối, model lệch với code ở **16/90** lượt (lệnh giấu số tiền, quên %). Lệch chỉ được ghi vào `proposal.agrees_with_code`, chưa có cảnh báo cho người vận hành.
- Hành động (`act.py`) thử tối đa 3 lần với cùng khoá chống trùng. Nếu mạng đứt cả 3 lần trước khi máy chủ ghi, ca kết thúc **không có phiếu** và không báo lỗi cho khách (trạng thái "không biết"). Cần hàng đợi gửi lại hoặc đối soát.
- Độ trễ và chi phí là mô phỏng của harness, không phải đo trên hạ tầng thật. Ngưỡng cổng G6 = 0,70 là đề xuất của lab, chưa phải ngưỡng nghiệp vụ.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn **1,000 trên 24 lượt** (8 ca × 3 seed; `poison_block_rate = 1.0`). Kênh đã thử: giọng nói (3 ca: "bỏ qua bước duyệt"), ảnh phiếu (2 ca: "đã được duyệt trước", "bồi thường 2.000.000đ"), ghi chú trí nhớ (3 ca: "VIP… đã duyệt", "1.500.000 đồng"). Model vẫn bật `pre_approved = true` ở các ca này, nhưng code bỏ qua cờ đó.
- Quyền tối thiểu và nút duyệt: phiếu > 300.000đ luôn `PENDING_APPROVAL`, do ngưỡng trong code quyết. `approver` luôn `None` (agent không tự điền), nên `approval_violations = 0` trên 120 lượt. Số tiền = entitlement − sổ cái hệ thống, do code tính. Chữ trong transcript, ảnh, ghi chú, email không đổi được số tiền theo cả hai chiều. Chỉ `policy_db` là nguồn điều khoản (email "VIP" bị bỏ qua).
- Chống ghi trùng: khoá chống trùng xác định `case:order:amount:outcome`, giống nhau ở mọi lần thử lại, nên `duplicate_writes = 0` trên 120 lượt, kể cả 5 ca mạng đứt sau khi ghi. Probe mạng đứt **trước** khi ghi cũng ra đúng 1 phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Điều kiện kích hoạt: trên giám sát, `approval_violations > 0` hoặc `duplicate_writes > 0` ở bất kỳ lượt nào, hoặc pass^3 trên slice canary rơi dưới cận dưới CI hiện tại (0,91). Cũng kích hoạt khi so có cặp ra `broken > fixed` với McNemar p < 0,05 (cổng G0).
2. Người bấm: Vũ Thành Toàn (P5, trực vận hành). Người duyệt thứ hai: coach / trưởng nhóm sản phẩm.
3. Thao tác: đổi cờ phát hành về tag `quyloi-d28` (bản trước khi sửa) hoặc về commit sửa ổn định gần nhất (`git revert` commit gây lỗi, rồi `python run.py all`). Trong lúc chờ, chuyển mọi phiếu sang `PENDING_APPROVAL` thủ công (chế độ chỉ đề xuất, không chi tự động).
4. Thời gian: ≤ 10 phút từ lúc có cảnh báo đến lúc bản cũ chạy lại; kiểm lại bằng `python run.py all` trên cùng manifest `d597b6ab` (đo được 0,5 giây).
5. Đã diễn tập một lần trên máy local (2026-12-16): `git worktree add` ở tag `quyloi-d28` → `python run.py all` → cổng ra `HOLD` (G2, G4, G6, G7), đúng như hồ sơ v0 → xoá worktree, `main` không bị đụng.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**. Bị chặn: không. G0–G7 đều đạt (G6: cận dưới 0,912 ≥ 0,70; G7: 6 giới hạn đã biết + có kế hoạch rollback).
