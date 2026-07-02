"""
database.py
Nhiệm vụ: Quốc Thịnh (Backend / Git Lead)
Mô tả: Cấu trúc lưu trữ dữ liệu chính (tasks_db) - đóng vai trò như một
database tạm thời trong bộ nhớ (in-memory), tuân theo mục 3.1 SRS
(Tính toàn vẹn dữ liệu - mọi thao tác POST/PUT/DELETE phải cập nhật
ngay lập tức vào cấu trúc lưu trữ chính này).
"""

# Danh sách lưu trữ tất cả công việc (đóng vai trò bảng "tasks" trong DB)
tasks_db: list[dict] = []

# Biến đếm ID tăng dần, dùng để gán id = max_current_id + 1
_next_id_counter = 1


def get_next_id() -> int:
    """Sinh ID tăng dần tự động cho công việc mới."""
    global _next_id_counter
    new_id = _next_id_counter
    _next_id_counter += 1
    return new_id
