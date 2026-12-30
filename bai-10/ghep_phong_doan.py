"""Ghép hai phòng vừa đúng ngân sách cho đoàn trên iVIVU: xếp theo giá rồi dùng hai con trỏ."""


def by_price(room):
    """Có sẵn. Khóa sắp xếp: (giá, mã phòng)."""
    return room[1], room[0]


def sort_rooms(rooms):
    """Trả list mới gồm các phòng xếp tăng dần theo giá, cùng giá thì theo mã phòng; không đổi list rooms.

    Ý tưởng: sorted tạo list MỚI (rooms giữ nguyên thứ tự tầng) với khóa có sẵn by_price = (giá, mã).
    Độ phức tạp: thời gian O(n log n), bộ nhớ phụ O(n).
    """
    return sorted(rooms, key=by_price)


def find_pair(sorted_rooms, budget):
    """Hai con trỏ trên list đã xếp theo giá: trả ((lo, hi), số bước) với lo < hi và tổng hai giá bằng budget, hoặc (None, số bước).

    Ý tưởng: lo ở phòng rẻ nhất còn lại, hi ở phòng đắt nhất còn lại. Mỗi bước tính tổng hai giá (một bước):
    bằng ngân sách thì xong; nhỏ hơn thì loại phòng rẻ nhất; lớn hơn thì loại phòng đắt nhất. Mỗi bước loại
    đúng một phòng nên n phòng cần nhiều nhất n - 1 bước. Chỉ đúng khi sorted_rooms đã xếp tăng dần theo giá.
    Độ phức tạp: thời gian O(n), bộ nhớ phụ O(1).
    """
    lo = 0
    hi = len(sorted_rooms) - 1
    steps = 0
    while lo < hi:
        steps += 1
        total = sorted_rooms[lo][1] + sorted_rooms[hi][1]
        if total == budget:
            return (lo, hi), steps
        if total < budget:
            # tổng còn thiếu ngay cả khi ghép với phòng đắt nhất còn lại: phòng rẻ nhất lo không thuộc cặp nào, bỏ nó
            lo += 1
        else:
            # tổng đã vượt ngay cả khi ghép với phòng rẻ nhất còn lại: phòng đắt nhất hi không thuộc cặp nào, bỏ nó
            hi -= 1
    return None, steps


def describe_pair(sorted_rooms, budget):
    """Hàm phụ: dòng kết quả cho một ngân sách trên list ĐÃ xếp (không xếp lại)."""
    pair, steps = find_pair(sorted_rooms, budget)
    if pair is None:
        return f"Ngân sách {budget}: không ghép được, {steps} bước"
    cheap_code, cheap_price = sorted_rooms[pair[0]]
    dear_code, dear_price = sorted_rooms[pair[1]]
    return f"Ngân sách {budget}: {cheap_code} ({cheap_price}) + {dear_code} ({dear_price}), {steps} bước"


def pair_rooms(rooms, budget):
    """Dòng kết quả cho một ngân sách: "Ngân sách 1310: P204 (610) + P101 (700), 6 bước" hoặc "Ngân sách 1040: không ghép được, 6 bước".

    Ý tưởng: xếp bản sao theo giá (sort_rooms) rồi tìm cặp bằng hai con trỏ; phòng rẻ đứng trước trong dòng kết quả.
    Độ phức tạp: O(n log n) cho một yêu cầu (xếp chi phối).
    """
    return describe_pair(sort_rooms(rooms), budget)


def pair_many(rooms, budgets):
    """List dòng kết quả cho nhiều ngân sách; chỉ xếp danh sách phòng một lần.

    Ý tưởng: gọi sort_rooms đúng một lần ngoài vòng lặp, rồi mỗi ngân sách chỉ chạy hai con trỏ trên bản đã xếp.
    Độ phức tạp: thời gian O(n log n + q n) cho n phòng và q ngân sách, bộ nhớ phụ O(n) cho bản xếp
    (cộng O(q) cho các dòng kết quả).
    """
    ordered = sort_rooms(rooms)
    return [describe_pair(ordered, budget) for budget in budgets]


if __name__ == "__main__":
    rooms = [("P101", 700), ("P102", 450), ("P203", 950), ("P204", 610), ("P305", 520), ("P306", 890), ("P407", 780)]
    for line in pair_many(rooms, [1310, 1400, 1040, 2000]):
        print(line)
    print(pair_rooms([("P501", 700), ("P502", 700)], 1400))
    print(pair_rooms([("P501", 700)], 1400))
    print(rooms[0])
