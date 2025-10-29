from typing import Optional, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from base import get_session
from CRUD_entities.CRUD_user import get_current_user
from models import Student as StudentModel
from models import UniversityGroup as UniversityGroupModel
from models import User as UserModel
from schema import StudentBase  # для обновления
from schema import StudentCreateBase  # для создания

router = APIRouter()


# СУЩНОСТЬ - СТУДЕНТЫ
# Получение (чтение) списка сущности
@router.get("/student/")
def get_student_all(session: Session = Depends(get_session),
    # Фильтрация
    filter_name: Optional[str] = Query(None, description="Значение поля name для фильтрации"),
    filter_surname: Optional[str] = Query(None, description="Значение поля surname для фильтрации"),
    filter_patronymic: Optional[str] = Query(None, description="Значение поля patronymic для фильтрации"),
    filter_group: Optional[int] = Query(None, description="Значение поля group_id для фильтрации"),
    # Сортировка
    sort_by: Literal['name', 'surname', 'patronymic', 'group', 'address'] = Query(None,
    description="Поле для сортировки: 'name', 'surname', 'patronymic', 'group', 'address'"),
    sort_order: Literal['asc', 'desc'] = Query("asc",
                                           description="Сортировка: asc - по возрастанию, desc - по убыванию'"),
    # Пагинация
    num_page: int = Query(1, ge=1, description="Номер страницы"),
    n_records: int = Query(None, ge=1, le=100, description="Количество записей на странице")):
    try:
        query = select(StudentModel)

        # Фильтрация
        filters = {
            "name": filter_name,
            "surname": filter_surname,
            "patronymic": filter_patronymic,
            "group_id": filter_group,
        }
        for field, value in filters.items():
            if value:
                query = query.filter(getattr(StudentModel, field) == value)

        # Сортировка
        sort_fields = {
            "name": StudentModel.name,
            "surname": StudentModel.surname,
            "patronymic": StudentModel.patronymic,
            "group": StudentModel.group_id,
            "address": StudentModel.address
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
@router.get("/student/{record_id}")
def get_student_one(record_id: int, session: Session = Depends(get_session)):
    try:
        query = select(StudentModel).filter(StudentModel.id == record_id)
        record = session.execute(query).scalars().first()
        if record is None:
            raise HTTPException(status_code=404, detail=f"Selected record not found")
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Создание новой записи
@router.post("/student/")
def create_student(base: StudentCreateBase = Depends(), session: Session = Depends(get_session),
                   current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(UniversityGroupModel).filter(UniversityGroupModel.id == base.group_id)
        group = session.execute(query).scalars().first()
        if not group:
            raise HTTPException(status_code=404, detail="Invalid foreign key (entity - university group)")
        new_record = StudentModel(**base.dict())
        session.add(new_record)
        session.commit()
        session.refresh(new_record)
        return new_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Редактирование существующей записи
@router.patch("/student/{record_id}")
def update_student(record_id: int, base: StudentBase = Depends(), session: Session = Depends(get_session),
                   current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(StudentModel).filter(StudentModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")

        if base.group_id is not None:
            query = select(UniversityGroupModel).filter(UniversityGroupModel.id == base.group_id)
            group = session.execute(query).scalars().first()
            if not group:
                raise HTTPException(status_code=422, detail="Invalid foreign key (entity - group)")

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
@router.delete("/student/{record_id}")
def delete_student(record_id: int, session: Session = Depends(get_session),
                   current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(StudentModel).filter(StudentModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        session.delete(selected_record)
        session.commit()
        return {"detail": f"Selected record deleted"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
