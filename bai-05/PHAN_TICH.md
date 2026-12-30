# Phân tích lỗi: đối soát hai khoản đặt cọc

Mã hiện tại (lỗi nằm trong thân vòng lặp của `find_two_deposits`):

```python
seen = []                          # (L2) list: tra bằng `in` phải dò từng phần tử
steps = 0
for j in range(len(amounts)):
    steps += 1
    seen.append(amounts[j])        # (L1) GHI trước khi tra: seen đã chứa chính khoản đang xét
    need = transfer - amounts[j]
    if need in seen:               # (L2) `in` trên list là O(len(seen))
        return (seen.index(need), j), steps
return None, steps
```

Sổ `amounts = [900, 350, 1250, 600, 350, 800]` (vị trí 0 đến 5).

## 1. Chạy tay mã hiện tại (khoản chuyển 700)

| j | amounts[j] | seen lúc tra | need | Có trong seen? |
|---|---|---|---|---|
| 0 | 900 | `[900]` (đã `append(900)` ngay trước khi tra) | 700 - 900 = -200 | không |
| 1 | 350 | `[900, 350]` (đã `append(350)`) | 700 - 350 = 350 | **có** (chính phần tử vừa thêm) |

Ở `j = 1`, `need = 350` có trong `seen` vì dòng `seen.append(amounts[j])` đã nhét **chính khoản 350 đang xét** vào trước khi tra. `seen.index(350)` trả vị trí đầu tiên của 350 trong **seen** là `1` (vị trí trong `seen`, trùng vị trí trong sổ), nên hàm trả `((1, 1), 2)`: báo "đơn 1 và 1", xét 2 khoản, đúng như phản ánh, trong khi hai đơn 350 thật nằm ở vị trí 1 và 4.

## 2. Lỗi ghép một đơn với chính nó

Dòng gây lỗi: **`seen.append(amounts[j])`** đặt **trước** phép tra `need in seen`. Lỗi này trái với **bước B3 và B4 của giải thuật**: B3 tính số còn thiếu `need` và B4 tra `need` trong `seen` **trước**, B5 mới ghi khoản đang xét vào `seen`. Nguyên tắc "tra trước, ghi sau": lúc tra, `seen` chỉ được chứa các khoản **đứng trước** khoản đang xét (`i < j`); nếu khoản đang xét đã nằm sẵn trong `seen` thì khi `need = amounts[j]` (tức `transfer = 2 x amounts[j]`) phép tra sẽ tìm thấy chính nó.

**Vì sao khoản 1500 và 1600 không lộ lỗi?** Lỗi chỉ xảy ra khi `transfer = 2 x amounts[j]` ở một vòng mà hàm **chưa dừng**:
- Khoản 1500: hàm dừng ở `j = 3` (đơn 0 và 3, 900 + 600). Gấp đôi của `amounts[0..3]` là 1800, 700, 2500, 1200: không có số nào bằng 1500 nên không vòng nào tự ghép.
- Khoản 1600: hàm dừng ở `j = 2` (đơn 1 và 2, 350 + 1250). Gấp đôi của `amounts[0..2]` là 1800, 700, 2500: không số nào bằng 1600.
- Khoản 700 (= 2 x 350) và 1800 (= 2 x 900) đúng là hai khoản chuyển bằng **hai lần một đơn**, nên bị bắt.

Nói cách khác, hai khoản 1500 và 1600 vẫn ra đúng nên lỗi lọt khi kiểm thử; test tốt phải có khoản chuyển bằng **hai lần một đơn** (bẫy "khoản chuyển bằng hai lần một đơn duy nhất").

## 3. Vì sao một vòng lặp mà vẫn O(n²)

`need in seen` với `seen` là **list** là một vòng lặp **ẩn**: Python so `need` lần lượt với từng phần tử cho tới khi gặp hoặc hết list, tức O(len(seen)). Hàm chỉ có một vòng `for` hiện ra, nhưng mỗi vòng lại gọi một phép tra O(len(seen)); n vòng x tối đa n phần tử cho mỗi phép tra là O(n²). Một dòng trông như "một phép" chưa chắc tốn O(1): phải xét **chi phí của từng thao tác** trong vòng lặp.

Với sổ 60.000 đơn **không có cặp nào khớp** (ví dụ `list(range(1, 60001))`, khoản chuyển 10⁹): không bao giờ tìm thấy `need`, mỗi lần tra dò hết `seen`. Mã hiện tại ghi trước nên ở vòng `j` list có `j + 1` phần tử, tổng số phép so:

1 + 2 + ... + 60.000 = 60.000 x 60.001 / 2 = **1.800.030.000** (khoảng **1,8 tỷ** phép so, cỡ n²/2). (Nếu đã sửa thứ tự tra trước ghi sau nhưng vẫn dùng list thì là 0 + 1 + ... + 59.999 = 1.799.970.000, cũng khoảng 1,8 tỷ: bằng vét cạn mọi cặp.)

Đo thật mã hiện tại trên máy này (sổ `1..n`, không có cặp):

| n | Thời gian |
|---|---|
| 10.000 | 0,28 giây |
| 20.000 | 1,12 giây (gấp 4 lần khi n gấp đôi: đúng O(n²)) |
| 60.000 | **9,96 giây** (vượt xa giới hạn 2 giây) |

Sau khi sửa dùng từ điển (mục 4): cùng sổ 60.000 đơn chạy trong khoảng **0,008 giây**.

## 4. Ghi gì vào từ điển

Phải ghi **`seen[amounts[j]] = j`** (số tiền là khóa, vị trí là giá trị), không chỉ ghi số tiền:
- Hàm phải trả **vị trí** của đơn kia (`seen[need]`) vì kế toán cần đúng vị trí trong sổ (sổ chưa xếp) để đánh dấu đã thu. Nếu chỉ ghi số tiền (như một `set`) thì tra biết **có** đơn khớp nhưng không biết **ở vị trí nào**, muốn biết phải duyệt lại sổ (O(n)) và làm mất lợi ích của bảng băm.
- Khóa là **số tiền** vì phép tra cần hỏi "có khoản nào bằng `need` không", tức tra theo số tiền; giá trị là vị trí để trả về `(seen[need], j)`.

## 5. Chạy tay sau khi sửa (khoản chuyển 700)

Mã sau khi sửa: `seen = {}`; mỗi vòng **tính `need`, tra `need in seen`, rồi mới ghi `seen[amounts[j]] = j`**.

| j | amounts[j] | seen lúc tra | need | Có trong seen? | Sau vòng |
|---|---|---|---|---|---|
| 0 | 900 | `{}` | -200 | không | `seen = {900: 0}` |
| 1 | 350 | `{900: 0}` | 350 | không (seen chưa có 350) | `seen = {900: 0, 350: 1}` |
| 2 | 1250 | `{900: 0, 350: 1}` | -550 | không | thêm `1250: 2` |
| 3 | 600 | `{900: 0, 350: 1, 1250: 2}` | 100 | không | thêm `600: 3` |
| 4 | 350 | `{900: 0, 350: 1, 1250: 2, 600: 3}` | 350 | **có**, `seen[350] = 1` | trả `((1, 4), 5)` |

Hàm dừng ở **`j = 4`** và trả `((1, 4), 5)`: "đơn 1 và 4 (350 + 350), xét 5 khoản", đúng với kết quả đúng của đề.

## 6. Sổ có nhiều đơn cùng số tiền

**Khi `j = 4`, `seen[350]` là bao nhiêu?** `seen[350] = 1`. Đơn 350 ở vị trí 1 đã được ghi ở vòng `j = 1`; ở `j = 4` hàm **tra trước**, `need = 350` tìm thấy `seen[350] = 1`, nên trả `(1, 4)` và dừng **trước khi** ghi `seen[350] = 4` (nếu ghi trước thì `seen[350]` sẽ là 4 và kết quả sai thành `(4, 4)`).

**Nếu sổ có ba đơn 350 thì hàm trả cặp nào?** Khoản chuyển 700, sổ `[350, 350, 350]`: `j = 0` tra `{}` không có; ghi `350: 0`. `j = 1` tra `need = 350` thấy `seen[350] = 0` nên dừng, trả `((0, 1), 2)`: hàm trả cặp **hai đơn đầu tiên** (vị trí nhỏ nhất xuất hiện), vì hàm dừng ngay lần đầu tìm thấy cặp hợp lệ, trước khi đơn 350 thứ ba được xét. Đã chạy thử: `find_two_deposits([350, 350, 350], 700)` trả `((0, 1), 2)`.

Một chi tiết cần biết: khi một số tiền xuất hiện nhiều lần mà hàm **chưa dừng**, dòng `seen[amounts[j]] = j` ghi đè vị trí cũ bằng vị trí **mới nhất**. Ví dụ `[350, 350, 650]` với khoản chuyển 1000: `j = 0` ghi `350: 0`; `j = 1` tra `need = 650` không có, ghi đè `350: 1`; `j = 2` tra `need = 350` thấy `seen[350] = 1`, trả `((1, 2), 3)`. Cặp này **vẫn đúng** (350 + 650 = 1000, `1 < 2`) dù cặp `(0, 2)` cũng hợp lệ; đề chỉ yêu cầu một cặp hợp lệ `i < j`. (Muốn luôn trả đơn sớm nhất có thể thì chỉ ghi khi chưa có: `if amounts[j] not in seen`.)

## 7. Độ phức tạp, so với hai con trỏ

**Sau khi sửa:** duyệt `amounts` đúng một lượt; mỗi vòng có phép tra từ điển, phép ghi từ điển và vài phép số học, đều **O(1) trung bình**. Thời gian **O(n)**; bộ nhớ phụ **O(n)** (từ điển có tối đa n khoản). Đo: 60.000 đơn khoảng 0,008 giây.

**So với hai con trỏ:** hai con trỏ cần list đã xếp: xếp O(n log n), rồi hai con trỏ chạy O(n), tổng **O(n log n)**; bộ nhớ phụ O(1) nếu xếp tại chỗ. Ở bài này **không** xếp sổ rồi dùng hai con trỏ vì:
1. Kế toán cần **đúng vị trí trong sổ** (thứ tự ghi sổ) để đánh dấu đã thu; xếp lại sổ làm **mất vị trí gốc** (muốn giữ phải xếp cặp (số tiền, vị trí): thêm O(n) bộ nhớ và vẫn O(n log n)). Đề cũng cấm xếp lại `amounts`.
2. Bảng băm chỉ O(n), nhanh hơn O(n log n) của xếp, đổi lại tốn O(n) bộ nhớ phụ (đánh đổi bộ nhớ lấy thời gian).

## 8. Bộ dữ liệu thử

`SO` = `[900, 350, 1250, 600, 350, 800]`. Kết quả mong đợi đã tính tay.

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `[]` (sổ rỗng), khoản 1500 | `(None, 0)` | `(None, 0)` |
| `[900]` (một đơn), khoản 1800 | `(None, 1)` (một đơn không ghép được với chính nó) | `(None, 1)` |
| `[900, 900]` (hai đơn cùng số tiền), khoản 1800 | `((0, 1), 2)` | `((0, 1), 2)` |
| `[900, 350]`, khoản 1800 (bằng hai lần một đơn duy nhất) | `(None, 2)` (900 + 900 cần hai đơn 900) | `(None, 2)` |
| `[900, 350, 1250]`, khoản 100 (không có cặp) | `(None, 3)` | `(None, 3)` |
| `SO`, khoản 700 | `((1, 4), 5)` | `((1, 4), 5)` |
| `SO`, khoản 1800 | `(None, 6)` | `(None, 6)` |
| `[350, 350, 350]`, khoản 700 | `((0, 1), 2)` | `((0, 1), 2)` |
| `list(range(1, 60001))`, khoản 10⁹ | `(None, 60000)` trong 2 giây | `(None, 60000)` sau 0,008 giây |

Để so sánh, mã cũ trên các bộ này: `[900]` / 1800 trả `((0, 0), 1)` (sai: ghép một đơn với chính nó), `[900, 900]` / 1800 trả `((0, 0), 1)` (sai), `[900, 350]` / 1800 trả `((0, 0), 1)` (sai), `SO` / 700 trả `((1, 1), 2)` (sai), `SO` / 1800 trả `((0, 0), 1)` (sai), `[350, 350, 350]` / 700 trả `((0, 0), 1)` (sai); các bộ rỗng và không có cặp thì đúng. Sau khi sửa: `python doi_soat_dat_coc.py` in đúng 5 dòng "Kết quả đúng cần hiển thị" của đề, `pytest -q` xanh cả 5 test, và kết quả khớp vét cạn trên 5.000 sổ ngẫu nhiên.
