from fastapi import FastAPI, Depends, Request, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from typing import Any

# Import các thành phần từ 3 file cấu trúc bên trên
from database import Base, engine, get_db
from models import MenuItem
from schemas import MenuItemCreate, MenuItemUpdate, MenuItemResponseData, StandardResponse

# Tạo bảng tự động trong MySQL nếu chưa tồn tại
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Catering Menu Management System API")

# Hàm đóng gói phản hồi chuẩn cấu trúc 6 trường
def make_response(status_code: int, message: str, path: str, data: Any = None, error: str = None) -> dict:
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

# --- 1. POST: THÊM MỚI MÓN ĂN ---
@app.post("/menu-items", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_menu_item(request: Request, item_in: MenuItemCreate, db: Session = Depends(get_db)):
    db_item = MenuItem(**item_in.model_dump())
    try:
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        
        data_res = MenuItemResponseData.model_validate(db_item)
        return make_response(201, "Thêm món ăn mới thành công", request.url.path, data=data_res)
        
    except IntegrityError:
        db.rollback()
        return make_response(400, "Mã món ăn (dish_code) đã tồn tại trên hệ thống", request.url.path, error="Bad Request")
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi thêm món ăn", request.url.path, error=str(e))


# --- 2. GET: LẤY DANH SÁCH TOÀN BỘ MÓN ĂN ---
@app.get("/menu-items", response_model=StandardResponse)
def get_all_menu_items(request: Request, db: Session = Depends(get_db)):
    items = db.query(MenuItem).all()
    data_res = [MenuItemResponseData.model_validate(item) for item in items]
    return make_response(200, "Lấy danh sách món ăn thành công", request.url.path, data=data_res)


# --- 3. GET: LẤY THÔNG TIN CHI TIẾT MỘT MÓN ĂN ---
@app.get("/menu-items/{item_id}", response_model=StandardResponse)
def get_menu_item_by_id(item_id: int, request: Request, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        return make_response(404, "Menu item not found", request.url.path, error="Not Found")
        
    data_res = MenuItemResponseData.model_validate(db_item)
    return make_response(200, "Lấy chi tiết món ăn thành công", request.url.path, data=data_res)


# --- 4. PUT: CẬP NHẬT THÔNG TIN MÓN ĂN (GHI ĐÈ THUỘC TÍNH) ---
@app.put("/menu-items/{item_id}", response_model=StandardResponse)
def update_menu_item(item_id: int, request: Request, item_in: MenuItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        return make_response(404, "Menu item not found", request.url.path, error="Not Found")
    
    try:
        # Sử dụng model_dump(exclude_unset=True) để lấy dữ liệu truyền lên
        update_data = item_in.model_dump(exclude_unset=True)
        
        # Tiến hành ghi đè thuộc tính trực tiếp vào đối tượng SQLAlchemy Model, giữ nguyên khóa chính id
        for key, value in update_data.items():
            setattr(db_item, key, value)
            
        db.commit()
        db.refresh(db_item)
        
        data_res = MenuItemResponseData.model_validate(db_item)
        return make_response(200, "Cập nhật món ăn thành công", request.url.path, data=data_res)
        
    except IntegrityError:
        db.rollback()
        return make_response(400, "Mã món ăn cập nhật bị trùng lặp với món ăn khác", request.url.path, error="Bad Request")
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi cập nhật món ăn", request.url.path, error=str(e))


# --- 5. DELETE: XÓA MÓN ĂN KHỎI HỆ THỐNG ---
@app.delete("/menu-items/{item_id}", response_model=StandardResponse)
def delete_menu_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        return make_response(404, "Menu item not found", request.url.path, error="Not Found")
        
    try:
        db.delete(db_item)
        db.commit()
        return make_response(200, "Xóa món ăn thành công", request.url.path, data=None)
        
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi xóa món ăn", request.url.path, error=str(e))