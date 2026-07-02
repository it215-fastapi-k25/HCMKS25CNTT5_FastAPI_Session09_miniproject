# Team Task Manager API

Hệ thống API Quản lý công việc nhóm, xây dựng bằng **Python + FastAPI**, theo chuẩn RESTful. Cho phép nhóm thêm mới, tra cứu, cập nhật, xóa và tìm kiếm công việc theo tiêu đề/người thực hiện/trạng thái.

## Thành viên & Phân công

| Thành viên | Nhiệm vụ |
|---|---|
| Quốc Thịnh (Git Lead) | Base code, `POST /tasks`, quản lý repo |
| Quốc Anh | `GET /tasks/{task_id}`, `TaskPublicResponse` |
| Tấn Du | `PUT /tasks/{task_id}` |
| Minh Anh | `DELETE /tasks/{task_id}`, Flowchart |
| Cao Nguyên | `GET /tasks/search`, Cheatsheet |
| Thanh Tùng | Global Exception Handler, kiểm thử Edge Cases |
| Văn Thông | Slide thuyết trình, mini-game Frontend |

## Cài đặt

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
uvicorn main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Chạy test

```bash
python -m pytest test_main.py -v
```

## Danh sách Endpoint

| Method | Endpoint | Mô tả |
|---|---|---|
| POST | `/tasks` | Thêm mới công việc |
| GET | `/tasks/search` | Tìm kiếm & lọc công việc nâng cao |
| GET | `/tasks/{task_id}` | Xem chi tiết công việc |
| PUT | `/tasks/{task_id}` | Cập nhật công việc |
| DELETE | `/tasks/{task_id}` | Xóa công việc |

## Cấu trúc thư mục

```
team_task_manager_api/
├── main.py          # FastAPI app + toàn bộ endpoint
├── models.py / database.py  # Lưu trữ dữ liệu in-memory
├── schemas.py       # Pydantic Schema (Request/Response)
├── utils.py         # Helper functions dùng chung
├── exceptions.py    # Global Exception Handler + Unified Envelope
├── test_main.py     # Test suite (TestClient)
├── requirements.txt
└── README.md
```

## Git Workflow cho team

```bash
git clone <repo-url>
git checkout -b feature/<ten-nhanh-cua-ban>
# ... code ...
git add .
git commit -m "feat: <mo ta ngan gon>"
git push origin feature/<ten-nhanh-cua-ban>
# Sau đó tạo Pull Request vào nhánh main trên GitHub
```
