"""
main.py
Team Task Manager API - Hệ thống API Quản lý công việc nhóm
Xây dựng theo Tài liệu đặc tả SRS (Team Task Management API).

Phân công code trong file này (theo bảng phân công nhiệm vụ):
  - Quốc Thịnh (Git Lead) : Base app, POST /tasks
  - Quốc Anh              : GET /tasks/{task_id}
  - Tấn Du                : PUT /tasks/{task_id}
  - Minh Anh              : DELETE /tasks/{task_id}
  - Cao Nguyên            : GET /tasks/search
  - Thanh Tùng            : Global Exception Handler (xem exceptions.py)
"""

import re
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query, status

from database import get_next_id, tasks_db
from exceptions import BusinessException, register_exception_handlers
from schemas import TaskCreateSchema, TaskPublicResponse, TaskSearchResponse, TaskStatus, TaskUpdateSchema
from utils import find_task_by_id, is_title_duplicated

app = FastAPI(
    title="Team Task Manager API",
    description="API quản lý công việc nhóm - xây dựng theo chuẩn RESTful với FastAPI.",
    version="1.0.0",
)

# Đăng ký Global Exception Handler (nhiệm vụ Thanh Tùng - mục 3.2 & 5 SRS)
register_exception_handlers(app)


def _success_envelope(status_code: int, message: str, data):
    """Đóng gói phản hồi thành công theo cấu trúc Unified Envelope (mục 5, 7.3 SRS)."""
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": None,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "path": None,  # được điền lại ở từng endpoint nếu cần
    }


# ---------------------------------------------------------------------------
# NHIỆM VỤ: QUỐC THỊNH (Backend / Git Lead)
# POST /tasks - Thêm mới công việc (mục 2.1 SRS)
# ---------------------------------------------------------------------------
@app.post("/tasks", status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(payload: TaskCreateSchema):
    # Bước 1: Kiểm tra trùng lặp title (ERR-TASK-01)
    if is_title_duplicated(payload.title):
        raise BusinessException(
            status_code=400,
            error_code="ERR-TASK-01",
            message="Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
            detail="Task conflict: Title field values duplicates an existing record "
                   "in the temporary database storage.",
        )

    # Bước 2: Tạo bản ghi mới, tự gán id / status / created_at
    new_task = {
        "id": get_next_id(),
        "title": payload.title,
        "description": payload.description,
        "assignee": payload.assignee,
        "priority": payload.priority,
        "status": TaskStatus.TODO.value,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "internal_notes": "",  # trường nội bộ, không lộ ra TaskPublicResponse
    }
    tasks_db.append(new_task)

    public_data = TaskPublicResponse(**new_task).model_dump()
    envelope = _success_envelope(201, "Tạo mới công việc nhóm thành công!", public_data)
    envelope["path"] = "/tasks"
    return envelope


# ---------------------------------------------------------------------------
# NHIỆM VỤ: CAO NGUYÊN
# GET /tasks/search - Tìm kiếm nâng cao (mục 2.5 SRS)
# LƯU Ý: Route này BẮT BUỘC khai báo TRƯỚC GET /tasks/{task_id}
# để tránh FastAPI hiểu nhầm "search" là một task_id.
# ---------------------------------------------------------------------------
@app.get("/tasks/search", tags=["Tasks"])
def search_tasks(
    keyword: str | None = Query(default=None, description="Từ khóa tìm theo title hoặc assignee"),
    status_filter: TaskStatus | None = Query(default=None, alias="status", description="Lọc theo trạng thái"),
):
    pattern = re.compile(re.escape(keyword), re.IGNORECASE) if keyword else None

    def matches(task: dict) -> bool:
        if pattern and not (pattern.search(task["title"]) or pattern.search(task["assignee"])):
            return False
        if status_filter and task["status"] != status_filter.value:
            return False
        return True

    filtered = [task for task in tasks_db if matches(task)]
    public_data = [TaskPublicResponse(**task).model_dump() for task in filtered]

    envelope = _success_envelope(
        200,
        "Tìm kiếm công việc thành công!" if public_data else "Không tìm thấy công việc phù hợp.",
        {"total": len(public_data), "data": public_data},
    )
    envelope["path"] = "/tasks/search"
    return envelope


# ---------------------------------------------------------------------------
# NHIỆM VỤ: QUỐC ANH
# GET /tasks/{task_id} - Truy vấn chi tiết công việc (mục 2.2 SRS)
# ---------------------------------------------------------------------------
@app.get("/tasks/{task_id}", tags=["Tasks"])
def get_task_detail(task_id: int):
    task = find_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy ID công việc yêu cầu trong hệ thống!")

    public_data = TaskPublicResponse(**task).model_dump()
    envelope = _success_envelope(200, "Lấy chi tiết công việc thành công!", public_data)
    envelope["path"] = f"/tasks/{task_id}"
    return envelope


# ---------------------------------------------------------------------------
# NHIỆM VỤ: TẤN DU
# PUT /tasks/{task_id} - Cập nhật công việc (mục 2.3 SRS)
# ---------------------------------------------------------------------------
@app.put("/tasks/{task_id}", tags=["Tasks"])
def update_task(task_id: int, payload: TaskUpdateSchema):
    task = find_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy ID công việc yêu cầu trong hệ thống!")

    # Không cho phép trùng title với công việc khác (trừ chính nó)
    if is_title_duplicated(payload.title, exclude_id=task_id):
        raise BusinessException(
            status_code=400,
            error_code="ERR-TASK-01",
            message="Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
            detail="Task conflict: Title field values duplicates an existing record "
                   "in the temporary database storage.",
        )

    # Giữ nguyên id và created_at gốc, ghi đè các trường còn lại
    task.update(
        {
            "title": payload.title,
            "description": payload.description,
            "assignee": payload.assignee,
            "priority": payload.priority,
            "status": payload.status.value,
        }
    )

    public_data = TaskPublicResponse(**task).model_dump()
    envelope = _success_envelope(200, "Cập nhật công việc thành công!", public_data)
    envelope["path"] = f"/tasks/{task_id}"
    return envelope


# ---------------------------------------------------------------------------
# NHIỆM VỤ: MINH ANH
# DELETE /tasks/{task_id} - Xóa công việc (mục 2.4 SRS)
# ---------------------------------------------------------------------------
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(task_id: int):
    for index, task in enumerate(tasks_db):
        if task["id"] == task_id:
            tasks_db.pop(index)
            return  # 204 No Content - không trả body

    raise HTTPException(status_code=404, detail="Không tìm thấy ID công việc yêu cầu trong hệ thống!")
