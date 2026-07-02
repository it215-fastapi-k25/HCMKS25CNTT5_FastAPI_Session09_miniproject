"""
utils.py
Nhiệm vụ: Quốc Thịnh (Backend / Git Lead)
Mô tả: Các hàm hỗ trợ dùng chung cho toàn bộ hệ thống, giúp Quốc Anh
và Tấn Du tái sử dụng khi viết API của họ (find_task_by_id dùng cho
GET/PUT/DELETE, is_title_duplicated dùng cho POST/PUT).
"""

from database import tasks_db


def find_task_by_id(task_id: int) -> dict | None:
    """
    Tìm công việc theo ID trong tasks_db.
    Trả về None nếu không tìm thấy (dùng cho ERR-TASK-04 / 404).
    """
    return next((task for task in tasks_db if task["id"] == task_id), None)


def is_title_duplicated(title: str, exclude_id: int | None = None) -> bool:
    """
    Kiểm tra trùng lặp tiêu đề công việc (dùng cho ERR-TASK-01).
    exclude_id: dùng khi cập nhật (PUT) để không tự so trùng với chính nó.
    """
    for task in tasks_db:
        if exclude_id is not None and task["id"] == exclude_id:
            continue
        if task["title"].strip().lower() == title.strip().lower():
            return True
    return False
