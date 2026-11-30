# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | Số lượt k (chuỗi, đổi sang số nguyên dương) | k lượt mới nhất trước, mỗi dòng `<i>. <HH:MM> \| <mã thẻ>`, ví dụ `1. 13:30 \| VT4096` | k không phải số nguyên dương (0, -1, 2.5, chữ): `Lỗi: Số lượt phải là số nguyên dương`; k lớn hơn số lượt: in tất cả; nhật ký rỗng: `Chưa có lượt quẹt nào.` |
| 2 | Mã thẻ (chuỗi), giờ `HH:MM` (chuỗi) | `Đã ghi lượt VT5000 lúc 14:00. Tổng 9 lượt.` (mã được chuẩn hóa thành chữ hoa, ghi vào cuối) | Mã sai dạng: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`; giờ sai (`7:05`, `24:00`, `08:60`, `08-30`): `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`; giờ lùi: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (14:00)`; bằng giờ lượt cuối vẫn ghi được; mọi lỗi đều giữ nguyên nhật ký |
| 3 (2 tra cứu) | `1`: mã thẻ (chuỗi, không phân biệt hoa thường); `2`: không có | `1`: `Thẻ VT1024 quẹt 3 lượt.`; `2`: `Giờ đông nhất: 08:00-08:59 với 3 lượt.` | Bằng nhau lấy giờ sớm hơn; mã thẻ sai dạng: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`; thẻ chưa quẹt: 0 lượt; nhật ký rỗng (giờ đông nhất): `Chưa có lượt quẹt nào.`; tra cứu sai: `Lựa chọn không hợp lệ.` |
| 4 | Không có | Bảng `n \| đếm lượt một thẻ (ms) \| giờ đông nhất (ms)` cho n = 20000, 40000, 80000, kèm tỉ lệ so với n trước, ví dụ `(x2.0)` | Không có dữ liệu nhập nên không có bẫy |
| Menu chính, menu phụ | Chuỗi người dùng gõ | `5`: `Đã lưu nhật ký. Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hỏi lại; menu phụ sai: `Lựa chọn không hợp lệ.` |

Dữ liệu lớn (bẫy 4): 200.000 lượt đếm và tìm giờ đông nhất đều là một lượt duyệt O(n), chạy trong chừng một phần mười giây, dưới giới hạn 3 giây.

Các hàm nghiệp vụ trong `quet_the.py` không gọi `input()`, `print()`: lỗi báo bằng `ValueError(thông báo)`, `main.py` bắt lỗi và in `Lỗi: <thông báo>`, nên chương trình không dừng vì dữ liệu sai.

## 2. Luồng chương trình

```
logs = make_logs()
lặp mãi:
    in menu chính, đọc lựa chọn
    "1": hỏi k; k không phải số nguyên dương -> "Lỗi: Số lượt phải là số nguyên dương"
         ngược lại in latest(logs, k) đánh số từ 1
    "2": hỏi mã thẻ, hỏi giờ -> add_swipe; lỗi ValueError thì in "Lỗi: ..."
    "3": hỏi tra cứu:
             "1" -> hỏi mã thẻ, kiểm tra dạng, in count_card
             "2" -> busiest_hour; rỗng thì báo, ngược lại in "HH:00-HH:59 với N lượt"
             khác -> "Lựa chọn không hợp lệ."
    "4": benchmark(SIZES), in bảng và tỉ lệ so với n trước
    "5": thoát vòng lặp
    khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
in "Đã lưu nhật ký. Tạm biệt!"
```

Mã giả `add_swipe`: kiểm tra mã thẻ, rồi `parse_time`, rồi so với giờ lượt cuối (nếu có); chỉ khi cả ba qua mới `append`, nên lỗi không làm đổi nhật ký.

Mã giả `busiest_hour`: `counters = [0]*24`; với mỗi lượt `counters[phút // 60] += 1`; duyệt giờ 0 đến 23, chỉ cập nhật khi đếm lớn hơn chặt giá trị tốt nhất, nên bằng nhau giữ giờ sớm hơn.

## 3. Big-O

n là số lượt trong nhật ký, k là số lượt cần xem.

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt gần nhất (`latest`) | O(k) | O(k) | Chỉ cắt k phần tử cuối rồi đảo, không duyệt cả nhật ký; kết quả là list mới k phần tử |
| Ghi lượt (`add_swipe`) | O(1) | O(1) | Kiểm tra mã, giờ và so với lượt cuối `logs[-1]`, rồi `append` vào cuối (O(1) khấu hao) |
| Đếm theo thẻ (`count_card`) | O(n) | O(1) | Phải xét từng lượt vì nhật ký không có chỉ mục theo thẻ; chỉ dùng một biến đếm |
| Giờ đông nhất (`busiest_hour`) | O(n + 24) = O(n) | O(1) | Một lượt duyệt n lượt cộng 24 bộ đếm cố định, kích thước không tăng theo n |

## 4. Số đo trên máy của bạn

Phiên bản Python: 3.13.18 (CPython). Máy đo: máy ảo đám mây (container Linux). Mỗi ô là một lần chạy chức năng 4 (`timeit`, `number=10`, lấy trung bình một lần gọi).

Một lần chạy điển hình:

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 1.01 | 0.77 |
| 40.000 | 2.03 (x2.0) | 1.56 (x2.0) |
| 80.000 | 3.93 (x1.9) | 3.18 (x2.0) |

Nhận xét:

- Khi n gấp đôi, thời gian tăng khoảng 2 lần (từ 1,9 đến 2,1 lần) ở cả hai thao tác. Điều này khớp với Big-O O(n): thời gian tỉ lệ thuận với n, nên nhật ký dài gấp đôi thì tra cứu chậm gần gấp đôi. Với 80.000 lượt, mỗi tra cứu vẫn chỉ vài mili giây, nên chưa có lý do nâng cấp máy chủ chỉ vì việc này; nếu muốn nhanh hơn thì nên đổi cấu trúc dữ liệu (ví dụ bộ đếm theo thẻ cập nhật khi ghi) thay vì mua phần cứng.
- Không kết luận từ một lần chạy vì thời gian đo bị nhiễu: hệ điều hành chuyển tiến trình, bộ nhớ đệm CPU chưa nóng, máy đang chạy việc khác. Trong các lần đo của mình có một lần ra x2.5 và x2.4 ở n = 40.000, khác hẳn các lần còn lại (x2.0) dù mã không đổi. Vì vậy phải lặp nhiều lần (tham số `number`), chạy lại nhiều lượt và xét xu hướng chung, không dựa vào một con số.
- Giờ đông nhất nhanh hơn đếm thẻ vì mỗi lượt chỉ tăng một bộ đếm theo chỉ số, còn đếm thẻ phải so sánh chuỗi (đổi chữ hoa) cho từng lượt; cả hai vẫn cùng bậc O(n).
