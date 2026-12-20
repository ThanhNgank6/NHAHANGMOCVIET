class NghiepVuError(Exception):
    """Lỗi vi phạm quy tắc nghiệp vụ/ràng buộc (RBxx, BRxx). main.py đổi thành JSON {detail}."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class KhongTimThay(NghiepVuError):
    def __init__(self, message: str = "Không tìm thấy dữ liệu"):
        super().__init__(message, 404)


class TrungLap(NghiepVuError):
    def __init__(self, message: str):
        super().__init__(message, 409)
