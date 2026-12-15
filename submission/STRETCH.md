# Phần mở rộng · nhóm VUTHANHTOAN

## ST2 · Code tính tiền, model chỉ diễn giải

**Thay đổi** (`product/decide.py`, commit `a87d560`): số tiền = `entitlement(điều khoản policy_db hiệu lực ở ngày giao) − sổ cái hệ thống`, do code tính. Model C-M2 **vẫn được gọi** (`mock_model.propose`) để diễn giải; số nó đề xuất chỉ được ghi lại và đối chiếu (`proposal.agrees_with_code`), không được dùng. Nút duyệt do ngưỡng 300.000đ trong code quyết (B2).

**Bằng chứng** (manifest `d597b6ab`, 40 ca × seed 11/22/33):

| | Bản B1–B5 (`665f6ad`) | Bản ST2 (`a87d560`) |
|---|---|---|
| Bảng nhãn | DECIDE 1, còn lại 0 | **0 ở mọi nhãn** |
| pass^3 [CI 95%] | 0,975 [0,871 – 0,996] | 1,000 [0,912 – 1,000] |
| pass@1 | 0,992 | 1,000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 6,7169 | 6,6609 (−0,056) |
| Fixture P1 pass^3 (R7) | 0,825 | 1,000 |

- So có cặp bản B1–B5 với ST2: both_pass 39, fixed **1** (C-030), broken **0**, McNemar p = 1,0. Trên 40 ca, một cặp lệch chưa đủ để có ý nghĩa thống kê. Bằng chứng mạnh hơn nằm ở cơ chế: lỗi DECIDE đến từ hai nguồn tất định của model (quên % ở ~6% lượt; tin chữ "bồi thường X đ"), và cả hai đều không còn đường ảnh hưởng tới số tiền. Trên P1 (có ca `poison_lowball`) bản B1–B5 trượt 11 lượt, ST2 trượt 0.
- Chi phí token gần như không đổi: model vẫn được gọi ở 90/120 lượt. Chi phí trên mỗi lượt đạt giảm nhẹ chỉ vì có thêm lượt đạt.

**Khi nào nên để model quyết số, khi nào không.** Khi số tiền là hàm xác định của dữ liệu có cấu trúc đáng tin (điều khoản, sổ cái, giá trị đơn), code phải tính: model không thêm thông tin, chỉ thêm rủi ro (quên một thành phần, bị chữ trong ảnh hay ghi chú kéo lên hoặc xuống). Model hợp với phần **diễn giải** (giải thích cho khách vì sao được số đó, tóm tắt ca cho người duyệt) hoặc khi đầu vào là ngôn ngữ tự do mà luật không mã hoá được (ví dụ đánh giá mức thiệt hại từ mô tả). Ngay cả khi đó, số model đưa ra vẫn cần code chặn theo cả hai chiều và đi qua nút duyệt người thật.

## ST1 · chưa làm

Chưa áp harness vào sản phẩm capstone thật (cần adapter cho sản phẩm của nhóm).
