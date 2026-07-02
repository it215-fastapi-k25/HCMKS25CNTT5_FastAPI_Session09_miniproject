"""
exceptions.py
Nhiệm vụ: Thanh Tùng (Tester / QA)
Mô tả: Cấu hình bộ bọc lỗi tập trung (Global Exception Handler) theo mục
3.2 và mục 5 SRS - đảm bảo KHÔNG bao giờ lộ Stack Trace thô ra client
(OWASP A05), mọi lỗi đều được đóng gói qua Unified Envelope 6 trường.
"""

from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class BusinessException(Exception):
    """
    Ngoại lệ nghiệp vụ tùy biến (ERR-TASK-01, ERR-TASK-03...).
    Cho phép Quốc Thịnh / Quốc Anh / Tấn Du raise lỗi nghiệp vụ có mã
    lỗi nội bộ rõ ràng, thay vì chỉ dùng HTTPException chung chung.
    """

    def __init__(self, status_code: int, error_code: str, message: str, detail: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.detail = detail


def _build_envelope(status_code: int, message: str, data, error: str | None, path: str) -> dict:
    """Đóng gói phản hồi lỗi theo cấu trúc Unified Envelope (mục 5 SRS)."""
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "path": path,
    }


def register_exception_handlers(app: FastAPI) -> None:
    """Đăng ký toàn bộ Exception Handler tập trung cho ứng dụng FastAPI."""

    @app.exception_handler(BusinessException)
    async def business_exception_handler(request: Request, exc: BusinessException):
        envelope = _build_envelope(
            status_code=exc.status_code,
            message=exc.message,
            data=None,
            error=f"{exc.error_code}: {exc.detail}",
            path=request.url.path,
        )
        return JSONResponse(status_code=exc.status_code, content=envelope)

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        # Bắt các HTTPException thường (vd: 404 Not Found) và bọc lại qua envelope
        envelope = _build_envelope(
            status_code=exc.status_code,
            message=str(exc.detail),
            data=None,
            error=f"ERR-TASK-04: {exc.detail}" if exc.status_code == 404 else str(exc.detail),
            path=request.url.path,
        )
        return JSONResponse(status_code=exc.status_code, content=envelope)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Bắt lỗi 422 từ tầng Gateway của FastAPI (mục 3.2, ERR-VAL-422)
        envelope = _build_envelope(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Lỗi: Dữ liệu đầu vào sai định dạng hoặc thiếu trường bắt buộc!",
            data=None,
            error=f"ERR-VAL-422: Gateway validation error: {exc.errors()}",
            path=request.url.path,
        )
        return JSONResponse(status_code=422, content=envelope)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        # An toàn thông tin OWASP A05: không bao giờ trả Stack Trace thô ra client
        envelope = _build_envelope(
            status_code=500,
            message="Lỗi hệ thống không xác định. Vui lòng thử lại sau!",
            data=None,
            error="ERR-SYS-500: Internal server error.",
            path=request.url.path,
        )
        return JSONResponse(status_code=500, content=envelope)
