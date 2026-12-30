# Phân tích và thiết kế: ghép hai phòng vừa đúng ngân sách cho đoàn

## 1. Input / Output

Quy ước: mỗi phòng là tuple `(mã phòng, giá)` (giá nghìn đồng mỗi đêm); `rooms` là list theo **thứ tự tầng** (chưa xếp theo giá, và **không được đổi thứ tự**); `budget` là số nguyên. Hàm nghiệp vụ không `input()`/`print()` và không sửa `rooms`.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `sort_rooms` | `rooms`: `list[tuple[str, int]]` | **list mới** xếp tăng dần theo giá, cùng giá theo mã phòng (khóa `by_price`). Ví dụ trên kịch bản: `[P102 450, P305 520, P204 610, P101 700, P407 780, P306 890, P203 950]` | Bẫy 2: `rooms` giữ nguyên thứ tự tầng (dùng `sorted`, không `rooms.sort()`). Bẫy 3: cùng giá thì mã nhỏ trước (`[("B", 500), ("A", 500)]` -> `[A, B]`). `[]` -> `[]` |
| `find_pair` | `sorted_rooms`: list **đã xếp** tăng dần theo giá; `budget`: `int` | `((lo, hi), số bước)` với `lo < hi` và tổng giá hai phòng bằng `budget`; số bước là số lần tính tổng hai giá, kể cả lần tìm thấy. Trên kịch bản đã xếp, ngân sách 1310 -> `((2, 3), 6)` | Không có cặp: `(None, số bước)`, số bước nhiều nhất `n - 1` (bẫy 4). Bẫy 3: một phòng không ghép với chính nó, `([("P501", 700)], 1400)` -> `(None, 0)`; hai phòng khác mã cùng giá 700 -> ghép được. Bẫy 4: list rỗng -> `(None, 0)` |
| `pair_rooms` | `rooms` (chưa xếp), `budget` | `str`: `Ngân sách 1310: P204 (610) + P101 (700), 6 bước` (phòng **rẻ đứng trước**) | Không ghép được: `Ngân sách 1040: không ghép được, 6 bước`. Bẫy 1: luôn xếp bản sao trước khi ghép, nên không bỏ sót cặp dù `rooms` theo thứ tự tầng. Bẫy 3: `[("P502", 700), ("P501", 700)]`, 1400 -> `Ngân sách 1400: P501 (700) + P502 (700), 1 bước` (mã nhỏ trước). Bẫy 4: khách sạn hết phòng -> `Ngân sách 1400: không ghép được, 0 bước` |
| `pair_many` | `rooms` (chưa xếp), `budgets`: `list[int]` | `list[str]` các dòng kết quả theo thứ tự ngân sách; gọi `sort_rooms` **đúng một lần** | Bẫy 5: 20.000 phòng, 100 ngân sách xong trong 2 giây (đo: khoảng 0,3 giây). Bẫy 2: `rooms` không đổi sau khi gọi. `budgets` rỗng -> `[]` |

Hàm phụ `describe_pair(sorted_rooms, budget)`: tạo dòng kết quả trên list **đã xếp**, không xếp lại; `pair_rooms` = xếp một lần rồi gọi nó; `pair_many` xếp một lần rồi gọi nó cho từng ngân sách.

## 2. Giải thuật find_pair và lưu đồ

- B1: `lo = 0` (phòng rẻ nhất), `hi = len(sorted_rooms) - 1` (phòng đắt nhất), `steps = 0`.
- B2: Trong khi `lo < hi` (còn ít nhất hai phòng): tăng `steps` lên 1 và tính `total = giá[lo] + giá[hi]`.
- B3: Nếu `total == budget`: trả `((lo, hi), steps)`.
- B4: Nếu `total < budget`: loại phòng rẻ nhất còn lại, `lo = lo + 1`. Ngược lại (`total > budget`): loại phòng đắt nhất còn lại, `hi = hi - 1`. Quay lại B2.
- B5: Khi `lo >= hi` mà chưa tìm thấy: trả `(None, steps)`.

```mermaid
flowchart TD
    S([Bắt đầu]) --> I[lo = 0; hi = n - 1; steps = 0]
    I --> C{lo < hi?}
    C -- không --> N([Trả None, steps])
    C -- có --> T[steps = steps + 1; total = giá lo + giá hi]
    T --> E{total == budget?}
    E -- có --> F([Trả lo, hi và steps])
    E -- không --> L{total < budget?}
    L -- có --> A[lo = lo + 1: bỏ phòng rẻ nhất] --> C
    L -- không --> B[hi = hi - 1: bỏ phòng đắt nhất] --> C
```

Chỉ có một vòng `while`, không dùng `dict`, `set` hay vòng lặp lồng nhau; mỗi vòng loại đúng một phòng nên n phòng cần nhiều nhất n - 1 bước.

## 3. Chạy tay ngân sách 1310

List sau khi xếp (vị trí 0 đến 6): `P102 450, P305 520, P204 610, P101 700, P407 780, P306 890, P203 950`.

| Bước | lo | hi | Tổng | So với ngân sách | Dịch |
|---|---|---|---|---|---|
| 1 | 0 | 6 | 450 + 950 = 1400 | 1400 > 1310 | `hi = 5` (bỏ P203 950) |
| 2 | 0 | 5 | 450 + 890 = 1340 | 1340 > 1310 | `hi = 4` (bỏ P306 890) |
| 3 | 0 | 4 | 450 + 780 = 1230 | 1230 < 1310 | `lo = 1` (bỏ P102 450) |
| 4 | 1 | 4 | 520 + 780 = 1300 | 1300 < 1310 | `lo = 2` (bỏ P305 520) |
| 5 | 2 | 4 | 610 + 780 = 1390 | 1390 > 1310 | `hi = 3` (bỏ P407 780) |
| 6 | 2 | 3 | 610 + 700 = 1310 | 1310 = 1310 | tìm thấy: `((2, 3), 6)` |

Cặp tìm được: vị trí 2 và 3 là `P204 (610)` và `P101 (700)`, đúng dòng `Ngân sách 1310: P204 (610) + P101 (700), 6 bước`. Hai ngân sách khác trên kịch bản: 1400 tìm thấy ở bước 1 (450 + 950); 1040 không có cặp sau 6 bước (hi giảm từ 6 xuống 1 rồi `lo` tăng lên 1, hết hai con trỏ); 2000 không có cặp sau 6 bước (`lo` tăng từ 0 lên 6).

## 4. Vì sao bỏ được một đầu; ví dụ chưa xếp cho kết quả sai

**Lập luận bằng lời.** Giả sử `total = giá[lo] + giá[hi] > budget`. Phòng đắt nhất còn lại (ở `hi`) ghép với phòng **rẻ nhất còn lại** (ở `lo`) đã vượt ngân sách. Mọi phòng khác còn lại đều **không rẻ hơn** phòng `lo`, nên ghép phòng `hi` với bất kỳ phòng nào khác cũng cho tổng **không nhỏ hơn** tổng này, tức cũng vượt. Vậy phòng `hi` không thể thuộc cặp nào với các phòng còn lại, bỏ nó an toàn (`hi = hi - 1`). Tương tự, khi `total < budget`: phòng rẻ nhất (ở `lo`) ghép với phòng **đắt nhất còn lại** (ở `hi`) vẫn chưa đủ; mọi phòng khác còn lại đều **không đắt hơn** phòng `hi`, nên tổng chỉ nhỏ hơn hoặc bằng; vậy phòng `lo` không thuộc cặp nào, bỏ nó (`lo = lo + 1`).

**Câu cần dữ liệu đã xếp.** Hai câu then chốt: "phòng ở `lo` là phòng **rẻ nhất** còn lại" và "phòng ở `hi` là phòng **đắt nhất** còn lại". Chúng chỉ đúng khi list xếp tăng dần theo giá: khi đó vị trí `lo` nhỏ nhất và vị trí `hi` lớn nhất thật sự là giá thấp nhất và cao nhất của đoạn còn lại. Trên list theo thứ tự tầng, phòng ở đầu list có thể rất đắt, phòng ở cuối có thể rất rẻ, và lập luận "mọi phòng khác đều không rẻ hơn phòng `lo`" sụp đổ.

**Ví dụ ba phòng chưa xếp cho kết quả sai.** `rooms = [("A", 500), ("B", 100), ("C", 700)]` (thứ tự tầng), ngân sách 800. Cặp đúng: `B (100) + C (700) = 800`.
- Gọi hai con trỏ trực tiếp trên list **chưa xếp**: `lo = 0` (A 500), `hi = 2` (C 700): tổng 1200 > 800 nên bỏ `hi` (loại **C**, tưởng là phòng đắt nhất, thực ra không phải: B mới là phòng rẻ nhất nằm ở giữa). `lo = 0`, `hi = 1`: 500 + 100 = 600 < 800 nên bỏ `lo`. Hết cặp: trả `(None, 2)`, **sai** (bỏ sót cặp B + C) và **không báo lỗi gì**.
- Sau khi xếp (`[B 100, A 500, C 700]`): `lo = 0` (B 100), `hi = 2` (C 700): tổng 800 bằng ngân sách ngay bước 1: `((0, 2), 1)`, đúng (`B (100) + C (700)`).

## 5. Bộ dữ liệu thử

`ROOMS` = `[("P101", 700), ("P102", 450), ("P203", 950), ("P204", 610), ("P305", 520), ("P306", 890), ("P407", 780)]`. Kết quả mong đợi đã tính tay.

| Đầu vào | Bẫy | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| `pair_rooms(ROOMS, 1310)` | kịch bản | `Ngân sách 1310: P204 (610) + P101 (700), 6 bước` (bảng ở mục 3) | đúng như mong đợi |
| `pair_rooms(ROOMS, 1040)` | 4 | `Ngân sách 1040: không ghép được, 6 bước` (đúng n - 1 = 6 bước) | đúng như mong đợi |
| `pair_rooms([], 1400)` | 4 | `Ngân sách 1400: không ghép được, 0 bước` | đúng như mong đợi |
| `pair_rooms([("P501", 700)], 1400)` | 3 | `Ngân sách 1400: không ghép được, 0 bước` (một phòng không ghép với chính nó) | đúng như mong đợi |
| `pair_rooms([("P502", 700), ("P501", 700)], 1400)` | 3 | `Ngân sách 1400: P501 (700) + P502 (700), 1 bước` (mã nhỏ trước) | đúng như mong đợi |
| `pair_rooms([("A", 500), ("B", 100), ("C", 700)], 800)` | 1 | `Ngân sách 800: B (100) + C (700), 1 bước` (list chưa xếp vẫn ghép đúng nhờ xếp bản sao) | đúng như mong đợi |
| `pair_rooms([("A", 100), ("B", 200)], 1000)` | 4 | `Ngân sách 1000: không ghép được, 1 bước` (hai phòng, một lần tính tổng) | đúng như mong đợi |
| `pair_rooms([("P3", 700), ("P1", 700), ("P2", 700)], 1400)` | 3 | sau khi xếp `P1, P2, P3`: `lo = 0`, `hi = 2` cho `P1 (700) + P3 (700), 1 bước` | đúng như mong đợi |
| `pair_many(ROOMS, [1310, 1400])` rồi so `ROOMS` với bản chép trước đó | 2 | `ROOMS` không đổi (vẫn theo thứ tự tầng) | `True` (không đổi) |
| 20.000 phòng ngẫu nhiên (hạt giống 21), 100 ngân sách (99 ngân sách 10⁹ không có cặp và 1 ngân sách bằng tổng hai phòng) | 5 | dưới 2 giây; mỗi ngân sách không có cặp dùng đúng 19.999 bước | 0,30 giây; dòng đầu `... không ghép được, 19999 bước`, dòng cuối ghép được |

`python ghep_phong_doan.py` in đúng 7 dòng của kịch bản và `pytest -q` xanh cả 6 test. Mình cũng đã đối chiếu `find_pair` với vét cạn trên 3.000 bộ ngẫu nhiên: luôn khớp và số bước không vượt n - 1.

## 6. Độ phức tạp

Với n phòng và q ngân sách:
- **`pair_many`**: xếp một lần **O(n log n)**; mỗi ngân sách một lần hai con trỏ **O(n)** (nhiều nhất n - 1 bước); tổng thời gian **O(n log n + q·n)**. Bộ nhớ phụ **O(n)** cho bản sao đã xếp (cộng O(q) cho các dòng kết quả), không cần từ điển cho từng yêu cầu.
- **So với xếp lại trong từng yêu cầu** (gọi `pair_rooms` q lần): mỗi yêu cầu tốn O(n log n) nên tổng **O(q·n log n)**; xếp phòng không thay đổi giữa các yêu cầu nên mỗi lần xếp lại là lãng phí. Với n = 20.000, q = 100: khoảng 100 x 286.000 + 2 triệu, cỡ 30 triệu thao tác so với khoảng 2,3 triệu của `pair_many`. Đo thật: xếp lại mỗi yêu cầu mất khoảng **1,07 giây**, `pair_many` chỉ **0,30 giây** (nhanh hơn khoảng 3,6 lần; riêng một lần xếp 20.000 phòng mất khoảng 11,5 ms).
- **So với vét cạn** (thử mọi cặp phòng cho mỗi ngân sách): mỗi ngân sách n(n - 1) / 2 cặp, tổng **O(q·n²)**. Với n = 20.000: mỗi ngân sách khoảng 200 triệu cặp, 100 ngân sách khoảng 2 x 10¹⁰ phép tính (hàng chục phút đến hàng giờ trong Python), so với khoảng 2,3 triệu của hai con trỏ.
