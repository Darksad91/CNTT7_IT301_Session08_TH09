"""Chương trình menu dòng lệnh báo cáo ca trụ bơm Petrolimex. Chạy: python main.py"""
from nhat_ky_bom import FUELS, make_log, liters_text, parse_liters, record, report_fast, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== PETROLIMEX - BÁO CÁO CA TRỤ BƠM =====")
    print("1. Xem nhật ký bơm")
    print("2. Ghi lần bơm")
    print("3. Báo cáo ca")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    log = make_log()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            current = log.head
            if current is None:
                print("Nhật ký trống.")
            else:
                while current is not None:
                    code, fuel, dl = current.value
                    print(f"{code} | {fuel} | {liters_text(dl)} lít")
                    current = current.next
        elif choice == "2":
            fuel_text = input(f"Nhiên liệu ({', '.join(FUELS)}): ")
            liters_input = input("Số lít: ")
            try:
                code, fuel, dl = record(log, fuel_text, liters_input)
                print(f"Đã ghi {code}: {fuel} {liters_text(dl)} lít.")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            threshold_input = input("Ngưỡng (lít): ")
            try:
                threshold = parse_liters(threshold_input)
                totals, largest, over = report_fast(log, threshold)
                print(
                    f"RON95: {liters_text(totals[0])} lít | "
                    f"E5: {liters_text(totals[1])} lít | "
                    f"DO: {liters_text(totals[2])} lít"
                )
                print(f"Lần bơm nhiều nhất: {largest if largest is not None else 'Không có'}")
                over_text = ", ".join(over) if over else "Không có"
                print(f"Từ {liters_text(threshold)} lít trở lên: {over_text}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            rows = benchmark(SIZES)
            print("n | bản cũ (ms) | bản mới (ms)")
            for n, ms_old, ms_new in rows:
                print(f"{n} | {ms_old:.2f} | {ms_new:.2f}")
        elif choice == "5":
            print("Đã chốt ca. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
