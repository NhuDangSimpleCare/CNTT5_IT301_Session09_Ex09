# Phân tích và thiết kế: công thức giá hậu tố

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Lỗi / trả về trong các bẫy |
|---|---|---|---|
| `evaluate(formula)` | `formula`: `str` — chuỗi công thức hậu tố gồm các số nguyên (có thể âm) và 4 phép tính `+`, `-`, `*`, `/` cách nhau bằng khoảng trắng. | `int` — giá trị số nguyên của công thức (phép `/` chia lấy phần nguyên, làm tròn xuống). | - **Bẫy 1 (Thứ tự hai số):** `10 3 -` trả về `7`, `10 3 /` trả về `3`, `3 10 -` trả về `-7`.<br>- **Bẫy 2 (Khoảng trắng thừa & số âm):** `"   7   -2   * "` trả về `-14`; `"-"` đứng riêng là phép trừ, `"-2"` là số âm.<br>- **Bẫy 3 (Thiếu số / Thừa số / Rỗng):** chuỗi rỗng hoặc toàn khoảng trắng → `ValueError("Công thức rỗng")`; gặp phép tính khi ngăn xếp `< 2` số → `ValueError("Thiếu số cho phép tính <op>")`; hết công thức mà ngăn xếp còn `> 1` số → `ValueError("Thừa số, công thức chưa hoàn chỉnh")`.<br>- **Bẫy 4 (Chia cho 0 & ký hiệu lạ):** chia với số chia bằng `0` → `ValueError("Chia cho 0")`; gặp token không phải toán tử hay số nguyên (`x`, `12a`, `1.5`, `^`, `+-`...) → `ValueError("Ký hiệu không hợp lệ: <token>")`.<br>- **Bẫy 5 (Công thức dài):** công thức 100.001 phần tử xử lý bằng vòng lặp + ngăn xếp, không đệ quy nên không tràn ngăn xếp lời gọi (`RecursionError`), vẫn trả về `int` đúng. |
| `price_message(formula)` | `formula`: `str` — chuỗi công thức hậu tố do bộ phận marketing nhập. | `str` — chuỗi dạng `"Giá: <số tiền định dạng>đ"`, dùng `money()` có sẵn (ví dụ `"Giá: 225.000đ"`, `"Giá: -3.000đ"`). | Bắt `ValueError` từ `evaluate(formula)` và trả về `str` dạng `"Lỗi công thức: <thông báo lỗi>"` cho mọi bẫy lỗi (ví dụ `"Lỗi công thức: Công thức rỗng"`, `"Lỗi công thức: Chia cho 0"`, `"Lỗi công thức: Thiếu số cho phép tính *"`...). |

## 2. Chạy tay `500000 500000 10 * 100 / -`

| Bước | Phần tử | Thao tác trên ngăn xếp | Ngăn xếp sau phần tử (đáy → đỉnh) |
|---|---|---|---|
| 1 | `500000` | Gặp số → `push(500000)` | `[500000]` |
| 2 | `500000` | Gặp số → `push(500000)` | `[500000, 500000]` |
| 3 | `10` | Gặp số → `push(10)` | `[500000, 500000, 10]` |
| 4 | `*` | `pop` `right = 10`, `left = 500000`; tính `500000 * 10 = 5000000` → `push(5000000)` | `[500000, 5000000]` |
| 5 | `100` | Gặp số → `push(100)` | `[500000, 5000000, 100]` |
| 6 | `/` | `pop` `right = 100`, `left = 5000000`; tính `5000000 // 100 = 50000` → `push(50000)` | `[500000, 50000]` |
| 7 | `-` | `pop` `right = 50000`, `left = 500000`; tính `500000 - 50000 = 450000` → `push(450000)` | `[450000]` |

Hết công thức, ngăn xếp còn đúng **1** phần tử là `450000` → `evaluate` trả về `450000`, `price_message` trả về `"Giá: 450.000đ"`.

## 3. Vị trí phát hiện từng loại lỗi

1. **Công thức rỗng (`Công thức rỗng`):**
   - **Vị trí:** Ngay đầu hàm `evaluate`, sau khi tách chuỗi `tokens = formula.split()`.
   - **Điều kiện:** `if not tokens:` (phủ cả `""` lẫn chuỗi toàn khoảng trắng `"   "`).
2. **Thiếu số (`Thiếu số cho phép tính <op>`):**
   - **Vị trí:** Bên trong vòng lặp duyệt từng `token`, ở nhánh xử lý toán tử (`token in ("+", "-", "*", "/")`), **trước khi gọi `pop()`**.
   - **Điều kiện:** `if len(stack) < 2:`.
3. **Chia cho 0 (`Chia cho 0`):**
   - **Vị trí:** Bên trong nhánh xử lý toán tử `/`, **ngay sau khi `pop` ra `right` và `left`**, trước khi thực hiện phép chia `left // right`.
   - **Điều kiện:** `if right == 0:`.
4. **Ký hiệu lạ (`Ký hiệu không hợp lệ: <token>`):**
   - **Vị trí:** Bên trong vòng lặp, ở nhánh không phải toán tử hợp lệ, khi kiểm tra và chuyển `token` sang số nguyên.
   - **Điều kiện:** `token` không phải là chuỗi chỉ gồm chữ số ASCII (hoặc dấu `-` đứng liền trước ít nhất một chữ số ASCII), ví dụ `x`, `12a`, `1.5`, `^`, `+-`, `--2`.
5. **Thừa số (`Thừa số, công thức chưa hoàn chỉnh`):**
   - **Vị trí:** **Sau khi vòng lặp kết thúc** (đã duyệt hết mọi token).
   - **Điều kiện:** `if len(stack) != 1:` (cụ thể là `len(stack) > 1`, vì trường hợp rỗng đã chặn ở đầu và mỗi phép tính thay 2 số bằng 1 số nên ngăn xếp không thể rỗng sau vòng lặp).

## 4. Thứ tự hai số

- **Vì sao số lấy ra trước là số bên phải?**
  Ngăn xếp tuân theo nguyên tắc **LIFO** (*Last In, First Out* — vào sau ra trước). Trong công thức hậu tố `a b op` (tương đương `a op b`), chương trình đọc từ trái sang phải nên toán hạng bên trái `a` được `push` vào trước (nằm dưới), toán hạng bên phải `b` được `push` vào sau (nằm trên đỉnh). Khi gặp toán tử `op`, lần `pop()` thứ nhất lấy phần tử ở đỉnh chính là **`b` (số bên phải)**, lần `pop()` thứ hai mới lấy **`a` (số bên trái)**.
- **Điều gì xảy ra nếu nhầm thứ tự với phép `-` và `/`?**
  Phép `+` và `*` có tính giao hoán nên đảo thứ tự vẫn ra cùng kết quả, nhưng `-` và `/` **không giao hoán**:
  - **Phép trừ (`-`):** kết quả bị **ngược dấu** (ví dụ `10 3 -` đáng ra là `10 - 3 = 7`, nếu nhầm thành `3 - 10 = -7`).
  - **Phép chia (`/`):** kết quả **sai hoàn toàn** (ví dụ `10 3 /` đáng ra là `10 // 3 = 3`, nếu nhầm thành `3 // 10 = 0`; nghiêm trọng hơn, `0 5 /` đáng ra bằng `0` lại bị báo lỗi `Chia cho 0`).
- **Chuyển `(120000 - 15000) * 2` sang dạng hậu tố:**
  - Công thức hậu tố: `120000 15000 - 2 *`
  - Chạy tay kiểm tra:
    1. `120000` → `[120000]`
    2. `15000` → `[120000, 15000]`
    3. `-` → `120000 - 15000 = 105000` → `[105000]`
    4. `2` → `[105000, 2]`
    5. `*` → `105000 * 2 = 210000` → `[210000]`
  - Kết quả mong đợi: `evaluate("120000 15000 - 2 *") == 210000` (`Giá: 210.000đ`). *(Kiểm tra lại trực tiếp bằng hàm sau khi hoàn thiện `cong_thuc_gia.py`.)*

## 5. Bộ dữ liệu thử

| STT | Bẫy kiểm tra | Công thức | Kết quả mong đợi (`price_message` / `evaluate`) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Chuẩn & giảm phần trăm | `500000 500000 10 * 100 / -` | `450000` / `Giá: 450.000đ` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 2 | Bẫy 1 — Thứ tự hai số (`-`, `/`) | `10 3 -` và `10 3 /` | `7` (`Giá: 7đ`) và `3` (`Giá: 3đ`) | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 3 | Bẫy 2 — Khoảng trắng thừa & số âm | `"   7   -2   * "` | `-14` / `Giá: -14đ` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 4 | Bẫy 3 — Thiếu số | `120000 * 2` | `Lỗi công thức: Thiếu số cho phép tính *` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 5 | Bẫy 3 — Thừa số | `120000 2 3 *` | `Lỗi công thức: Thừa số, công thức chưa hoàn chỉnh` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 6 | Bẫy 3 — Công thức rỗng | `"   "` | `Lỗi công thức: Công thức rỗng` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 7 | Bẫy 4 — Chia cho 0 | `100000 0 /` | `Lỗi công thức: Chia cho 0` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 8 | Bẫy 4 — Ký hiệu lạ | `120000 2 x` (và `1.5 2 *`) | `Lỗi công thức: Ký hiệu không hợp lệ: x` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |
| 9 | Bẫy 5 — Công thức dài (100.001 phần tử) | `"1 " + "1 + " * 50000` | `50001` / `Giá: 50.001đ` | *(Điền sau khi chạy `cong_thuc_gia.py`)* |

## 6. Độ phức tạp

Gọi $n$ là số phần tử (token) trong công thức (giả sử độ dài chữ số của mỗi số là hằng số nhỏ):

- **Độ phức tạp thời gian:** **$O(n)$**
  - `formula.split()` duyệt qua chuỗi đầu vào một lần để tách $n$ token.
  - Vòng lặp duyệt đúng $n$ phần tử; tại mỗi phần tử, các thao tác kiểm tra toán tử, chuyển số nguyên, `stack.append()` (thời gian trung bình $O(1)$), `stack.pop()` ($O(1)$) và thực hiện phép tính số học đều tốn $O(1)$.
  - Tổng thời gian tuyến tính theo $n$, xử lý 100.001 phần tử chỉ mất vài chục mili-giây và không dùng đệ quy.
- **Độ phức tạp bộ nhớ phụ:** **$O(n)$**
  - Danh sách `tokens` lưu $n$ phần tử tốn $O(n)$ bộ nhớ.
  - Ngăn xếp `stack` lưu các số nguyên trung gian tốn tối đa $O(n)$ bộ nhớ.
- **Trường hợp xấu nhất của độ cao ngăn xếp:**
  - **Với công thức hợp lệ** gồm $n = 2k + 1$ phần tử ($k + 1$ số và $k$ phép toán): độ cao tối đa đạt **$\frac{n + 1}{2} = k + 1$** khi toàn bộ $k + 1$ số đứng ở đầu, theo sau bởi $k$ phép toán liên tiếp (ví dụ `1 2 3 4 + + +` có $n = 7$, độ cao tối đa bằng $4$).
  - **Với công thức không hợp lệ** (chỉ gồm toàn số, không có phép toán nào): độ cao ngăn xếp đạt đúng **$n$** trước khi kết thúc vòng lặp và báo lỗi thừa số.
  - Trong cả hai trường hợp, độ cao xấu nhất của ngăn xếp đều là **$O(n)$**.
