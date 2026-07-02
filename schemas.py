"""
schemas.py
Nhiệm vụ liên quan:
  - Quốc Thịnh (Git Lead): TaskCreateSchema
  - Quốc Anh: TaskPublicResponse (bảo mật dữ liệu công khai)
  - Tấn Du: TaskUpdateSchema (dùng cho PUT /tasks/{task_id})
Mô tả: Định nghĩa toàn bộ Schema Request/Response theo mục 4 SRS.
"""

from enum import Enum
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Trạng thái tiến độ công việc (mục 2.3 SRS)."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskCreateSchema(BaseModel):
    """Schema tiếp nhận dữ liệu thêm mới công việc (mục 4.2 SRS)."""
    title: str = Field(..., min_length=3, max_length=150, description="Tiêu đề công việc")
    description: str = Field(..., description="Mô tả nội dung công việc")
    assignee: str = Field(..., min_length=2, description="Người thực hiện công việc")
    priority: int = Field(..., ge=1, le=5, description="Độ ưu tiên (1-5)")


class TaskUpdateSchema(BaseModel):
    """
    Schema tiếp nhận dữ liệu cập nhật công việc (mục 2.3 SRS).
    Cho phép cập nhật cả nội dung lẫn trạng thái công việc.
    """
    title: str = Field(..., min_length=3, max_length=150)
    description: str
    assignee: str = Field(..., min_length=2)
    priority: int = Field(..., ge=1, le=5)
    status: TaskStatus


class TaskPublicResponse(BaseModel):
    """
    Schema phản hồi dữ liệu công khai (mục 4.3 SRS).
    Lưu ý: KHÔNG chứa trường internal_notes để đảm bảo bảo mật (mục 3.1 SRS).
    """
    id: int
    title: str
    description: str
    assignee: str
    priority: int
    status: TaskStatus
    created_at: str


class TaskSearchResponse(BaseModel):
    """Schema phản hồi cho endpoint tìm kiếm nâng cao (mục 2.5 SRS)."""
    total: int
    data: list[TaskPublicResponse]
