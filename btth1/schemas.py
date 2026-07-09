from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
import enum

class StatusEnum(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    OUT_OF_STOCK = "OUT_OF_STOCK"

# Schema cơ sở chứa ràng buộc dữ liệu đầu vào
class MenuItemBaseSchema(BaseModel):
    dish_code: str = Field(..., min_length=1, max_length=50, description="Mã món ăn duy nhất")
    dish_name: str = Field(..., min_length=1, max_length=100, description="Tên món ăn không được rỗng")
    calorie_count: int = Field(..., gt=0, description="Hàm lượng calo phải lớn hơn 0")
    price: float = Field(..., gt=0.0, description="Đơn giá phải lớn hơn 0")
    status: StatusEnum = Field(default=StatusEnum.AVAILABLE, description="Trạng thái món ăn")

class MenuItemCreate(MenuItemBaseSchema):
    pass

class MenuItemUpdate(MenuItemBaseSchema):
    pass

# Schema định dạng dữ liệu thực thể lấy ra từ DB
class MenuItemResponseData(BaseModel):
    id: int
    dish_code: str
    dish_name: str
    calorie_count: int
    price: float
    status: str

    class Config:
        from_attributes = True

# Schema mẫu phản hồi 6 trường bắt buộc của toàn bộ hệ thống API
class StandardResponse(BaseModel):
    statusCode: int
    message: str
    error: Optional[str] = None
    data: Optional[Any] = None
    path: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")