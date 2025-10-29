from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./Student_Scholarship.db"

engine = create_engine(DATABASE_URL)
new_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)  # Транзакция (сессия) с данными БД


# Получение сессии из БД
def get_session():
    with new_session() as session:
        yield session


Base = declarative_base()  # Основа для последующих моделей
