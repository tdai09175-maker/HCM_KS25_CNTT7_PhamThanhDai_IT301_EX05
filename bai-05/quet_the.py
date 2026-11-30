"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def is_valid_card(card):
    """Mã thẻ đúng dạng VT + 4 chữ số (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    card = card.strip().upper()
    return len(card) == 6 and card.startswith("VT") and card[2:].isascii() and card[2:].isdigit()


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    message = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    text = text.strip()
    # đúng 5 ký tự, dấu ":" ở giữa, hai bên là chữ số ASCII
    if len(text) != 5 or text[2] != ":":
        raise ValueError(message)
    hour_text, minute_text = text[:2], text[3:]
    for part in (hour_text, minute_text):
        if not (part.isascii() and part.isdigit()):
            raise ValueError(message)
    hour, minute = int(hour_text), int(minute_text)
    if hour > 23 or minute > 59:
        raise ValueError(message)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []
    start = max(0, len(logs) - k)  # chỉ cắt k phần tử cuối, không duyệt cả nhật ký
    return logs[start:][::-1]  # đảo để mới nhất đứng trước; logs gốc không đổi


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    if not is_valid_card(card):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    minute = parse_time(time_text)
    # nhật ký xếp theo thời gian: không cho ghi giờ sớm hơn lượt cuối (bằng giờ vẫn được)
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    swipe = [card.strip().upper(), minute]
    logs.append(swipe)
    return swipe


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    wanted = card.strip().upper()
    count = 0
    for log in logs:  # một lượt duyệt
        if log[0].upper() == wanted:
            count += 1
    return count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    counters = [0] * 24  # 24 bộ đếm cố định, không phụ thuộc số lượt
    for log in logs:
        counters[log[1] // 60] += 1
    best_hour, best_count = None, 0
    for hour in range(24):
        if counters[hour] > best_count:  # so sánh chặt: bằng nhau giữ giờ sớm hơn
            best_hour, best_count = hour, counters[hour]
    return best_hour, best_count


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    rows = []
    for n in sizes:
        logs = make_big_logs(n)  # tạo dữ liệu ngoài phần được đo
        count_ms = timeit.timeit(lambda: count_card(logs, "VT1000"), number=number) / number * 1000
        busiest_ms = timeit.timeit(lambda: busiest_hour(logs), number=number) / number * 1000
        rows.append((n, count_ms, busiest_ms))
    return rows
