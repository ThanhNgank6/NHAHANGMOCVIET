from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import models  # noqa: F401  (nạp model để tạo bảng)
from app.database import Base, engine
from app.errors import NghiepVuError
from app.routers import auth, ban, bao_cao, bep, dat_ban, don_hang, hoa_don, mon_an, nhan_vien, thanh_toan

app = FastAPI(title="Hệ thống quản lý nhà hàng Mộc Việt", version="0.1.0",
              description="Đặt bàn – Gọi món – Thanh toán. Tiểu luận PTTK HĐT.")

app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])

Base.metadata.create_all(bind=engine)


@app.exception_handler(NghiepVuError)
async def nghiep_vu_handler(_: Request, exc: NghiepVuError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(NotImplementedError)
async def todo_handler(_: Request, exc: NotImplementedError):
    return JSONResponse(status_code=501, content={"detail": f"Chưa cài đặt: {exc}"})


@app.get("/api/health", tags=["Hệ thống"])
def health():
    return {"status": "ok"}


for r in (auth, nhan_vien, ban, dat_ban, mon_an, don_hang, bep, hoa_don, thanh_toan, bao_cao):
    app.include_router(r.router)
