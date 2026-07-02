from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from datetime import datetime
from typing import Any

app = FastAPI(title="Order Management API")

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"},
]


def unified_response(
    status_code: int, message: str, data: Any, error: Any, request: Request
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": request.url.path,
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return unified_response(
        status_code=exc.status_code,
        message=str(exc.detail),
        data=None,
        error="HTTP Error",
        request=request,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return unified_response(
        status_code=422,
        message="Dữ liệu đầu vào không hợp lệ.",
        data=None,
        error=exc.errors(),
        request=request,
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return unified_response(
        status_code=500,
        message="Hệ thống đang bảo trì hoặc gặp sự cố nội bộ.",
        data=None,
        error="Internal Server Error",
        request=request,
    )


@app.delete("/orders/{order_id}")
async def cancel_order(order_id: int, request: Request):
    order = next((o for o in orders_db if o["id"] == order_id), None)

    if not order:
        raise HTTPException(
            status_code=404, detail=f"Không tìm thấy đơn hàng với ID: {order_id}"
        )

    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code=400, detail="Đơn hàng đã được giao (DELIVERED). Không thể hủy."
        )

    if order_id == 999:
        trigger_crash = 1 / 0

    order["status"] = "CANCELLED"

    return unified_response(
        status_code=200,
        message="Hủy đơn hàng thành công.",
        data=order,
        error=None,
        request=request,
    )
