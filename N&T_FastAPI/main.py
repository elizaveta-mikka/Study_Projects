from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from base import engine
import models
from CRUD_entities.CRUD_basic_scholarship import router as basic_scholarship_router
from CRUD_entities.CRUD_university_coefficient import router as university_coefficient_router
from CRUD_entities.CRUD_university_group import router as university_group_router
from CRUD_entities.CRUD_student import router as student_router
from CRUD_entities.CRUD_scholarship_history import router as scholarship_history_router
from CRUD_entities.CRUD_user import router as user_router

models.Base.metadata.create_all(bind=engine)  # Создание БД

app = FastAPI()

origins = [
    "http://localhost:5173",  # порт для фронта
    "http://127.0.0.1:5173",  # порт для фронта
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(basic_scholarship_router)
app.include_router(university_coefficient_router)
app.include_router(university_group_router)
app.include_router(student_router)
app.include_router(scholarship_history_router)
app.include_router(user_router)




