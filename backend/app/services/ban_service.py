"""TẦNG NGHIỆP VỤ – chứa quy tắc RBxx. ĐÂY LÀ FILE MẪU: các service khác viết theo cấu trúc này."""
from sqlalchemy.orm import Session

from app.constants import BanTT
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import Ban
from app.repositories import ban_repo
from app.schemas.ban import BanIn


def danh_sach(db: Session) -> list[Ban]:
    return ban_repo.list_all(db)


def them_ban(db: Session, data: BanIn) -> Ban:
    # RB3: TenBan + ViTri không trùng
    if ban_repo.find_by_ten_vi_tri(db, data.TenBan, data.ViTri):
        raise TrungLap("Bàn đã tồn tại (trùng tên bàn và vị trí)")
    return ban_repo.add(db, Ban(**data.model_dump()))


def sua_ban(db: Session, ma_ban: int, data: BanIn) -> Ban:
    ban = ban_repo.get(db, ma_ban)
    if not ban:
        raise KhongTimThay("Không tìm thấy bàn")
    trung = ban_repo.find_by_ten_vi_tri(db, data.TenBan, data.ViTri)
    if trung and trung.MaBan != ma_ban:
        raise TrungLap("Bàn đã tồn tại (trùng tên bàn và vị trí)")
    for k, v in data.model_dump().items():
        setattr(ban, k, v)
    return ban_repo.save(db, ban)


def doi_trang_thai(db: Session, ma_ban: int, trang_thai: str) -> Ban:
    ban = ban_repo.get(db, ma_ban)
    if not ban:
        raise KhongTimThay("Không tìm thấy bàn")
    if trang_thai not in BanTT.ALL:  # RB1
        raise NghiepVuError(f"Trạng thái bàn phải thuộc {BanTT.ALL}")
    # RB7: bàn đang phục vụ không được nhận thêm lượt nhận bàn khác
    if ban.TrangThai == BanTT.DANG_PHUC_VU and trang_thai == BanTT.DANG_PHUC_VU:
        raise NghiepVuError("Bàn đang phục vụ, không thể nhận thêm lượt khác")
    ban.TrangThai = trang_thai
    return ban_repo.save(db, ban)
