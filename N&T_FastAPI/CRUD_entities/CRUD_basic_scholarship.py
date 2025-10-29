from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select

from CRUD_entities.CRUD_user import get_current_user
from base import get_session
from models import BasicScholarship as BasicScholarshipModel
from models import User as UserModel
from schema import BasicScholarshipBase  # для обновления
from schema import BasicScholarshipCreateBase  # для создания


router = APIRouter()


# СУЩНОСТЬ - БАЗОВАЯ СТИПЕНДИЯ
# Получение (чтение) списка сущности
@router.get("/basic_scholarship/")
def get_basic_scholarship_all(
    session: Session = Depends(get_session),
    # Фильтрация
    filter_name_scholarship: Literal['Повышенная', 'Обычная', 'Социальная'] = Query(None,
                                                        description="Значение поля scholarship_name для фильтрации"),
    # Сортировка
    sort_by: Literal['name_scholarship', 'basic_amount'] = Query(None,
                                                description="Поле для сортировки: 'name_scholarship', 'basic_amount'"),
    sort_order: Literal['asc', 'desc'] = Query("asc",
                                                description="Сортировка: asc - по возрастанию, desc - по убыванию'"),
    # Пагинация
    num_page: int = Query(1, ge=1, description="Номер страницы"),
    n_records: int = Query(None, ge=1, le=100, description="Количество записей на странице")):
    try:
        query = select(BasicScholarshipModel)

        # Фильтрация
        if filter_name_scholarship:
            query = query.filter(BasicScholarshipModel.name_scholarship == filter_name_scholarship)

        # Сортировка
        if sort_by == "basic_amount":
            if sort_order == "desc":
                query = query.order_by(BasicScholarshipModel.basic_amount.desc())
            else:
                query = query.order_by(BasicScholarshipModel.basic_amount.asc())
        else:
            if sort_order == "desc":
                query = query.order_by(BasicScholarshipModel.name_scholarship.desc())
            else:
                query = query.order_by(BasicScholarshipModel.name_scholarship.asc())

        # Пагинация
        if n_records:
            query = query.offset((num_page - 1) * n_records).limit(n_records)

        records = session.execute(query).scalars().all()
        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Получение (чтение) записи сущности
@router.get("/basic_scholarship/{record_id}")
def get_basic_scholarship_one(record_id: int,
                              session: Session = Depends(get_session)):
    try:
        query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == record_id)  # Выбор записи с record_id
        record = session.execute(query).scalars().first()
        if record is None:
            raise HTTPException(status_code=404, detail=f"Selected record not found")
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Создание новой записи
@router.post("/basic_scholarship/")
def create_basic_scholarship(base: BasicScholarshipCreateBase = Depends(), session: Session = Depends(get_session),
                             current_user: UserModel = Depends(get_current_user)):
    try:
        new_record = BasicScholarshipModel(**base.dict())
        session.add(new_record)
        session.commit()
        session.refresh(new_record)
        return new_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Редактирование существующей записи
@router.patch("/basic_scholarship/{record_id}")
def update_basic_scholarship(record_id: int, base: BasicScholarshipBase = Depends(),
                             session: Session = Depends(get_session),
                             current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")

        update_data = base.dict(exclude_unset=True)

        for key, value in update_data.items():
            if value is not None:
                setattr(selected_record, key, value)

        session.commit()
        session.refresh(selected_record)
        return selected_record
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Удаление существующей записи
@router.delete("/basic_scholarship/{record_id}")
def delete_basic_scholarship(record_id: int, session: Session = Depends(get_session),
                             current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        session.delete(selected_record)
        session.commit()
        return {"detail": "Selected record deleted"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))