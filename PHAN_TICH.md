# Phân tích và thiết kế: báo cáo ca Petrolimex

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem nhật ký bơm | Chọn `1` (`str`) | In từng dòng `Bxxxxx \| <nhiên liệu> \| <lít> lít` | Nhật ký rỗng in `Nhật ký trống.` |
| 2. Ghi lần bơm | Chọn `2`, nhiên liệu (`str`), số lít (`str`, chấp nhận `.` hoặc `,`) | `Đã ghi Bxxxxx: <LOẠI> <lít> lít.` (tự cấp mã tăng dần) | Sai loại nhiên liệu: `Lỗi: Nhiên liệu phải là RON95, E5 hoặc DO`; sai số lít (`0`, `250`, `1.25`, `12.`, `.5`, chữ): `Lỗi: Số lít phải từ 0.1 đến 200, tối đa 1 chữ số thập phân` |
| 3. Báo cáo ca | Chọn `3`, ngưỡng lít (`str`) | 3 dòng: tổng lít 3 loại; `Lần bơm nhiều nhất: <mã>`; `Từ <ngưỡng> lít trở lên: <ds mã>` | Bằng nhau lấy lần đầu; tính cả lần đúng bằng ngưỡng; nhật ký rỗng trả `((0, 0, 0), None, [])`; ngưỡng sai báo lỗi như chức năng 2 |
| 4. Đo bản cũ và bản mới | Chọn `4` (`str`) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` cho `n = 500, 1000, 2000` | Không có dữ liệu nhập thêm |
| 5. Thoát | Chọn `5` (`str`) | `Đã chốt ca. Tạm biệt!` và dừng | Nhập ngoài `1..5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

**Luồng chương trình (`main.py`):**

```text
Khởi tạo log = make_log()
Lặp vô hạn:
    In menu 1..5, đọc choice
    Nếu "1": duyệt từ log.head đến hết, in từng lần bơm
    Nếu "2": đọc nhiên liệu và số lít -> gọi record(log, ...) -> in kết quả; bắt ValueError in "Lỗi: ..."
    Nếu "3": đọc ngưỡng -> parse_liters -> gọi report_fast(log, ngưỡng) -> in 3 dòng báo cáo; bắt ValueError in "Lỗi: ..."
    Nếu "4": gọi benchmark((500, 1000, 2000)) -> in bảng thời gian
    Nếu "5": in lời chào và thoát; ngược lại báo nhập 1..5
```

## 2. Phân tích report_slow

| Dòng lệnh | Số node đi qua hoặc phần tử bị chép mỗi lần | Tổng theo n | Lý do |
|---|---|---|---|
| `log.count()` | $n$ node | $n$ | Gọi 1 lần ở `range(log.count())`, duyệt từ `head` đến `None` |
| `log.get(i)` | $i$ bước nhảy (`0` đến `n-1`) | $\frac{n(n-1)}{2}$ | Mỗi vòng lặp lại đi lại từ `head` đến vị trí `i` |
| `totals = ...` | Chép 3 phần tử | $3n$ | `tuple` bất biến nên ghép `totals[:k] + ...` tạo tuple 3 phần tử mới mỗi vòng |
| `over = over + [code]` | Chép tối đa $k$ phần tử hiện có của `over` + 1 | Tối đa $\frac{n(n-1)}{2} + n$ | Phép `+` tạo list mới và chép toàn bộ danh sách `over` cũ thay vì thêm tại chỗ |

Big-O thời gian, bộ nhớ phụ:
- **Thời gian:** $O(n^2)$ (do vòng lặp gọi `log.get(i)` tốn $O(n^2)$ và `over = over + [code]` trong trường hợp xấu nhất cũng tốn $O(n^2)$).
- **Bộ nhớ phụ:** $O(n)$ cho danh sách kết quả `over` (ngoài ra sinh nhiều đối tượng tạm trên heap mỗi vòng lặp).

## 3. Thiết kế report_fast và số đo

- **Thiết kế:** Duyệt danh sách liên kết đúng một lượt từ `log.head` bằng con trỏ `current`:
  - Dùng 3 biến số nguyên cục bộ `total_ron95`, `total_e5`, `total_do` để cộng dồn (cuối hàm mới đóng gói thành tuple `(total_ron95, total_e5, total_do)`).
  - Cập nhật `largest` chỉ khi `dl > largest_dl` (dấu `>` nghiêm ngặt giúp giữ nguyên lần đầu tiên khi có hai lần bơm bằng nhau).
  - Thêm mã vào `over` bằng `over.append(code)` khi `dl >= threshold` ($O(1)$ khấu hao).
- **Độ phức tạp:** Thời gian $O(n)$ (mỗi node đi qua đúng 1 lần); bộ nhớ phụ $O(k) \le O(n)$ cho `over` (chỉ thêm $O(1)$ biến cục bộ).

Phiên bản Python, máy đo: Python 3.15.2 trên Windows 64-bit (trung bình 3 lần đo bằng `timeit`).

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 4.28 | 0.14 |
| 1.000 | 15.81 | 0.29 |
| 2.000 | 72.76 | 0.57 |

**Nhận xét tăng trưởng khi $n$ gấp đôi:**
- **Bản cũ (`report_slow`):** Thời gian tăng khoảng **4 lần** mỗi khi $n$ tăng gấp đôi ($4.28 \to 15.81 \to 72.76$ ms), khớp với $O(n^2)$.
- **Bản mới (`report_fast`):** Thời gian tăng khoảng **2 lần** mỗi khi $n$ tăng gấp đôi ($0.14 \to 0.29 \to 0.57$ ms), khớp với $O(n)$ (và chạy 200.000 lần bơm chỉ mất vài chục ms, dưới xa giới hạn 1 giây).

## Nghiên cứu mở rộng

Node thường lưu thuộc tính ở đâu:
Mỗi đối tượng của lớp Python thông thường mặc định có một từ điển riêng là `__dict__` (lưu cặp tên thuộc tính -> giá trị). Từ điển này linh hoạt nhưng tốn thêm bộ nhớ cấp phát cho bảng băm của mỗi node.

__slots__ thay đổi gì, đánh đổi:
- **Thay đổi:** Khai báo `__slots__ = ("value", "next")` báo cho Python không tạo `__dict__` cho từng instance, mà dành sẵn vị trí cố định (fixed-size slots) ngay trong cấu trúc bộ nhớ của đối tượng. Nhờ vậy giảm đáng kể RAM khi tạo hàng trăm nghìn node và truy cập thuộc tính nhanh hơn.
- **Đánh đổi:** Không thể gán thêm thuộc tính mới ngoài danh sách đã khai báo trong `__slots__` (sẽ báo `AttributeError`); không có `__dict__` để duyệt động; mặc định không hỗ trợ `weakref` trừ khi thêm `'__weakref__'` vào `__slots__`; lớp con kế thừa cũng phải khai báo `__slots__` nếu muốn giữ ưu điểm tiết kiệm bộ nhớ.

Kết quả nghien_cuu.py:
- `1 NormalNode`: đối tượng `48 B` + `__dict__` `296 B` -> tổng `344 B`.
- `1 SlotNode`: đối tượng `48 B` (không có `__dict__`).
- `Peak tracemalloc` cho `100.000 NormalNode`: `11,968,240 B` (`11.41 MB`).
- `Peak tracemalloc` cho `100.000 SlotNode`: `7,964,000 B` (`7.60 MB`) — tiết kiệm khoảng 33% bộ nhớ đỉnh (trên Python 3.11+ đối tượng thường đã tối ưu hóa không tạo ngay bảng băm nếu chưa gọi `__dict__`, nhưng `SlotNode` vẫn nhỏ gọn hơn rõ rệt).

Nguồn đã đọc:

1. Python Software Foundation — Data Model (`__slots__`): https://docs.python.org/3/reference/datamodel.html#slots
2. Python Software Foundation — `sys.getsizeof` và `tracemalloc`: https://docs.python.org/3/library/sys.html#sys.getsizeof , https://docs.python.org/3/library/tracemalloc.html
