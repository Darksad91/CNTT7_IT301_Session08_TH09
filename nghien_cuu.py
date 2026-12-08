"""Nghiên cứu mở rộng: so sánh bộ nhớ Node thường và Node dùng __slots__."""
import sys
import tracemalloc


class NormalNode:
    """Node thông thường lưu thuộc tính trong __dict__."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class SlotNode:
    """Node dùng __slots__ để bỏ __dict__ và cấp phát khe cố định."""

    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def measure_peak(node_cls, count):
    """Tạo danh sách liên kết gồm count node và trả về (current_bytes, peak_bytes)."""
    tracemalloc.start()
    head = None
    for i in range(count):
        head = node_cls(i, head)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    # Giữ tham chiếu head đến sau khi đo rồi mới giải phóng
    del head
    return current, peak


def main():
    normal_node = NormalNode(1)
    slot_node = SlotNode(1)

    normal_total = sys.getsizeof(normal_node) + sys.getsizeof(normal_node.__dict__)
    slot_total = sys.getsizeof(slot_node)

    print(f"Phiên bản Python: {sys.version.split()[0]}")
    print(f"1 NormalNode: object={sys.getsizeof(normal_node)} B + __dict__={sys.getsizeof(normal_node.__dict__)} B -> tổng={normal_total} B")
    print(f"1 SlotNode  : object={slot_total} B (không có __dict__)")

    count = 100_000
    _, peak_normal = measure_peak(NormalNode, count)
    _, peak_slot = measure_peak(SlotNode, count)

    print(f"Peak tracemalloc ({count:,} NormalNode): {peak_normal:,} B ({peak_normal / (1024 * 1024):.2f} MB)")
    print(f"Peak tracemalloc ({count:,} SlotNode)  : {peak_slot:,} B ({peak_slot / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()
