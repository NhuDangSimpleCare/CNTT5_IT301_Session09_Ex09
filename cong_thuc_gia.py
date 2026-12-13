"""Tính giá khuyến mãi theo công thức hậu tố của bộ phận marketing Tiki."""


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 225000 thành "225.000"."""
    sign = "-" if amount < 0 else ""
    return sign + f"{abs(amount):,}".replace(",", ".")


OPS = "+-*/"

def _parse_int(token):
    digits = token[1:] if token.startswith("-") else token
    if digits and digits.isascii() and digits.isdigit():
        return int(token)
    raise ValueError(f"Ký hiệu không hợp lệ: {token}")


def evaluate(formula):
    """Giá trị số nguyên của công thức hậu tố; công thức sai báo ValueError với thông báo đúng đặc tả."""
    tokens = formula.split()
    if not tokens:
        raise ValueError("Công thức rỗng")

    stack = []

    for token in tokens:
        if len(token) == 1 and token in OPS:
            if len(stack) < 2:
                raise ValueError(f"Thiếu số cho phép tính {token}") 


            right = stack.pop()
            left = stack.pop()

            if token == "+":
                stack.append(left + right)
            elif token == "-":
                stack.append(left - right)
            elif token == "*":
                stack.append(left * right)
            else:  # token == "/"
                if right == 0:
                    raise ValueError("Chia cho 0")
                stack.append(left // right)
        else:
            stack.append(_parse_int(token))


def price_message(formula):
    """Dòng hiển thị cho người duyệt khuyến mãi."""
    try:
        amout = evaluate(formula)
    except ValueError as err:
        return f"Lỗi công thức: {err}"
    return f"Giá: {money(amout)} đ"

if __name__ == "__main__":
    for formula in ("120000 2 * 15000 -", "500000 500000 10 * 100 / -", "  99000   ",
                    "120000 * 2", "120000 2 3 *", "100000 0 /", "120000 2 x", "", "5000 8000 -"):
        print(f"{formula!r:32} -> {price_message(formula)}")
