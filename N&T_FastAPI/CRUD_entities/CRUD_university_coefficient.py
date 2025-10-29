from typing import Optional, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from base import get_session
from CRUD_entities.CRUD_user import get_current_user
from models import UniversityCoefficient as UniversityCoefficientModel
from models import BasicScholarship as BasicScholarshipModel
from models import User as UserModel
from schema import UniversityCoefficientBase  # для обновления
from schema import UniversityCoefficientCreateBase  # для создания

router = APIRouter()


# СУЩНОСТЬ - КОЭФФИЦИЕНТЫ ПО ВУЗАМ
# Получение (чтение) списка сущности
@router.get("/university_coefficient/")
def get_university_coefficient_all(session: Session = Depends(get_session),
    # Фильтрация
    filter_name_university: Optional[str] = Query(None, description="Значение поля name_university для фильтрации"),
    filter_coefficient: Optional[float] = Query(None, description="Значение поля coefficient для фильтрации"),
    filter_basic_scholarship: Optional[int] = Query(None, description="Значение поля basic_scholarship для фильтрации"),
    # Сортировка
    sort_by: Literal['name_university', 'coefficient', 'basic_scholarship'] = Query(None,
    description="Поле для сортировки: 'name_university', 'coefficient', 'basic_scholarship'"),
    sort_order: Literal['asc', 'desc'] = Query("asc",
                                                description="Сортировка: asc - по возрастанию, desc - по убыванию'"),
    # Пагинация
    num_page: int = Query(1, ge=1, description="Номер страницы"),
    n_records: int = Query(None, ge=1, le=100, description="Количество записей на странице")):
    try:
        query = select(UniversityCoefficientModel)

        # Фильтрация
        filters = {
            "name_university": filter_name_university,
            "coefficient": filter_coefficient,
            "basic_scholarship_id": filter_basic_scholarship
        }
        for field, value in filters.items():
            if value:
                query = query.filter(getattr(UniversityCoefficientModel, field) == value)

        # Сортировка
        sort_fields = {
            "name_university": UniversityCoefficientModel.name_university,
            "coefficient": UniversityCoefficientModel.coefficient,
            "basic_scholarship": UniversityCoefficientModel.basic_scholarship_id
        }
        if sort_by in sort_fields:
            order_by = sort_fields[sort_by]
            query = query.order_by(order_by.desc() if sort_order == "desc" else order_by.asc())

        # Пагинация
        if n_records:
            query = query.offset((num_page - 1) * n_records).limit(n_records)

        records = session.execute(query).scalars().all()
        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Получение (чтение) записи сущности
@router.get("/university_coefficient/{record_id}")
def get_university_coefficient_one(record_id: int, session: Session = Depends(get_session)):
    try:
        query = select(UniversityCoefficientModel).filter(UniversityCoefficientModel.id == record_id)
        record = session.execute(query).scalars().first()
        if record is None:
            raise HTTPException(status_code=404, detail=f"Selected record not found")
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Создание новой записи
@router.post("/university_coefficient/")
def create_university_coefficient(base: UniversityCoefficientCreateBase = Depends(),
                                  session: Session = Depends(get_session),
                                  current_user: UserModel = Depends(get_current_user)):
    try:
        # Валидация вторичного ключа (если ли запись с таким ключом)
        query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == base.basic_scholarship_id)
        basic_scholarship = session.execute(query).scalars().first()
        if not basic_scholarship:
            raise HTTPException(status_code=422, detail="Invalid foreign key (entity - basic scholarship)")
        new_record = UniversityCoefficientModel(**base.dict())
        session.add(new_record)
        session.commit()
        session.refresh(new_record)
        return new_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Редактирование существующей записи
@router.patch("/university_coefficient/{record_id}")
def update_university_coefficient(record_id: int, base: UniversityCoefficientBase = Depends(),
                                  session: Session = Depends(get_session),
                                  current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(UniversityCoefficientModel).filter(UniversityCoefficientModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")

        if base.basic_scholarship_id is not None:
            query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == base.basic_scholarship_id)
            basic_scholarship = session.execute(query).scalars().first()
            if not basic_scholarship:
                raise HTTPException(status_code=422, detail="Invalid foreign key (entity - basic scholarship)")

        for attr, value in base.dict().items():
            if value is not None:
                setattr(selected_record, attr, value)

        session.commit()
        session.refresh(selected_record)
        return selected_record
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Удаление существующей записи
@router.delete("/university_coefficient/{record_id}")
def delete_university_coefficient(record_id: int, session: Session = Depends(get_session),
                                  current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(UniversityCoefficientModel).filter(UniversityCoefficientModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        session.delete(selected_record)
        session.commit()
        return {"detail": "Selected record deleted"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
