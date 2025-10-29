from typing import Optional, Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from base import get_session
from CRUD_entities.CRUD_user import get_current_user
from models import ScholarshipHistory as ScholarshipHistoryModel
from models import Student as StudentModel
from models import UniversityCoefficient as UniversityCoefficientModel
from models import BasicScholarship as BasicScholarshipModel
from models import User as UserModel
from schema import ScholarshipHistoryBase
from schema import ScholarshipHistoryCreateBase

router = APIRouter()


# Вычисление размера стипендии
def calculate_scholarship(student_id: int, basic_scholarship_id: int, session: Session):
    # Определение студента, которому назначена стипендия
    query = select(StudentModel).where(StudentModel.id == student_id)
    student = session.execute(query).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=422, detail="Invalid foreign key (entity - student)")
    # Определение группы, в которой находится студент
    group = student.group
    if not group:
        raise HTTPException(status_code=404, detail="Group not found for the student")
    query = select(BasicScholarshipModel).where(BasicScholarshipModel.id == basic_scholarship_id)
    # Определение типа назначенной стипендии
    basic_scholarship = session.execute(query).scalar_one_or_none()
    if not basic_scholarship:
        raise HTTPException(status_code=404, detail="Invalid foreign key (entity - basic scholarship)")

    query = select(UniversityCoefficientModel).where(
        UniversityCoefficientModel.basic_scholarship_id == basic_scholarship.id,
        UniversityCoefficientModel.name_university == group.university_name
    )
    university_coefficient = session.execute(query).scalar_one_or_none()

    if not university_coefficient:
        raise HTTPException(status_code=404, detail="University coefficient not found for the basic scholarship")

    # Итоговая сумма стипендии
    total_amount = basic_scholarship.basic_amount * university_coefficient.coefficient

    return total_amount


# СУЩНОСТЬ - ИСТОРИЯ НАЗНАЧЕНИЯ СТИПЕНДИЙ
# Получение (чтение) списка сущности
@router.get("/scholarship_history/")
def get_scholarship_history_all(session: Session = Depends(get_session),
    # Фильтрация
    filter_semester: Optional[int] = Query(None, description="Значение поля semester для фильтрации"),
    filter_basic_scholarship: Optional[int] = Query(None,
                                                    description="Значение поля basic_scholarship_id для фильтрации"),
    filter_student: Optional[int] = Query(None, description="Значение поля student_id для фильтрации"),
    # Сортировка
    sort_by: Literal['semester', 'basic_scholarship', 'student', 'basic_amount'] = Query(None,
    description="Поле для сортировки: 'semester', 'basic_scholarship', 'student', 'basic_amount'"),
    sort_order: Literal['asc', 'desc'] = Query("asc",
                                           description="Сортировка: asc - по возрастанию, desc - по убыванию'"),
    # Пагинация
    num_page: int = Query(1, ge=1, description="Номер страницы"),
    n_records: int = Query(None, ge=1, le=100, description="Количество записей на странице")):
    try:
        query = select(ScholarshipHistoryModel)

        # Фильтрация
        filters = {
            "semester": filter_semester,
            "basic_scholarship_id": filter_basic_scholarship,
            "student_id": filter_student
        }
        for field, value in filters.items():
            if value:
                query = query.filter(getattr(ScholarshipHistoryModel, field) == value)

        # Сортировка
        sort_fields = {
            "semester": ScholarshipHistoryModel.semester,
            "basic_scholarship": ScholarshipHistoryModel.basic_scholarship_id,
            "student":ScholarshipHistoryModel.student_id,
            "basic_amount": ScholarshipHistoryModel.basic_amount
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
@router.get("/scholarship_history/{record_id}")
def get_scholarship_history_one(record_id: int, session: Session = Depends(get_session)):
    try:
        query = select(ScholarshipHistoryModel).filter(ScholarshipHistoryModel.id == record_id)
        record = session.execute(query).scalars().first()
        if record is None:
            raise HTTPException(status_code=404, detail=f"Selected record not found")
        return record
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


# Создание новой записи
@router.post("/scholarship_history/")
def create_scholarship_history(base: ScholarshipHistoryCreateBase = Depends(), session: Session = Depends(get_session),
                               current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == base.basic_scholarship_id)
        basic_scholarship = session.execute(query).scalars().first()
        if not basic_scholarship:
            raise HTTPException(status_code=422, detail="Invalid foreign key (entity - basic scholarship)")

        query = select(StudentModel).filter(StudentModel.id == base.student_id)
        student = session.execute(query).scalars().first()
        if not student:
            raise HTTPException(status_code=422, detail="Invalid foreign key (entity - student)")

        new_record = ScholarshipHistoryModel(**base.dict(),
                                basic_amount=calculate_scholarship(base.student_id, base.basic_scholarship_id, session))
        session.add(new_record)
        session.commit()
        session.refresh(new_record)
        return new_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Редактирование существующей записи
@router.patch("/scholarship_history/{record_id}")
def update_scholarship_history(record_id: int, base: ScholarshipHistoryBase = Depends(),
                               session: Session = Depends(get_session),
                               current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(ScholarshipHistoryModel).filter(ScholarshipHistoryModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")

        if base.basic_scholarship_id is not None:
            query = select(BasicScholarshipModel).filter(BasicScholarshipModel.id == base.basic_scholarship_id)
            basic_scholarship = session.execute(query).scalars().first()
            if not basic_scholarship:
                raise HTTPException(status_code=422, detail="Invalid foreign key (entity - basic scholarship)")

        if base.student_id is not None:
            query = select(StudentModel).filter(StudentModel.id == base.student_id)
            student = session.execute(query).scalars().first()
            if not student:
                raise HTTPException(status_code=422, detail="Invalid foreign key (entity - student)")

        update_data = base.dict(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None:
                setattr(selected_record, key, value)
        selected_record.basic_amount = calculate_scholarship(selected_record.student_id,
                                                             selected_record.basic_scholarship_id, session)

        session.commit()
        session.refresh(selected_record)
        return selected_record
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Удаление существующей записи
@router.delete("/scholarship_history/{record_id}")
def delete_scholarship_history(record_id: int, session: Session = Depends(get_session),
                               current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(ScholarshipHistoryModel).filter(ScholarshipHistoryModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        session.delete(selected_record)
        session.commit()
        return {"detail": f"Selected record deleted"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))

