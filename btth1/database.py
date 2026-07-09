from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Thay đổi các thông số root, password, localhost và tên db (catering_db) cho đúng với môi trường của bạn
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/catering_db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,  # Tự động kiểm tra trạng thái kết nối tránh mất kết nối ngầm
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency cung cấp DB Session cho FastAPI Routers
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()