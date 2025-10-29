import base64

from typing import Literal, Optional

import magic
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from base import get_session
from CRUD_entities.CRUD_user import get_current_user
from models import UniversityGroup as UniversityGroupModel
from models import User as UserModel
from schema import UniversityGroupBase  # для обновления записи
from schema import UniversityGroupCreateBase  # для создания записи

router = APIRouter()

image_extensions = ('.jpeg', '.jpg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp')
image_mime_types = ('image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/tiff', 'image/webp')



# Формирование содержания ответа
def create_response_data(group):
    response_data = {
        "id": group.id,
        "name_group": group.name_group,
        "course": group.course,
        "admission_year": group.admission_year,
        "university_name": group.university_name,
        "curator_name": group.curator_name,
        "curator_surname": group.curator_surname,
        "curator_patronymic": group.curator_patronymic,
    }

    if group.curator_photo:
        if not isinstance(group.curator_photo, bytes):
            raise HTTPException(status_code=400, detail="Photo must be in bytes format.")

        mime = magic.Magic(mime=True)
        mime_type = mime.from_buffer(group.curator_photo)
        if mime_type not in image_mime_types:
            raise HTTPException(status_code=400, detail="Invalid image format.")

        try:
            encoded_image = base64.b64encode(group.curator_photo).decode('utf-8')
            response_data["curator_photo"] = f"data:{mime_type};base64,{encoded_image}"
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error encoding image: {str(e)}")

    return response_data


# СУЩНОСТЬ - УНИВЕРСИТЕТСКИЕ ГРУППЫ
# Получение (чтение) списка сущности
@router.get("/university_group/")
def get_university_group_all(session: Session = Depends(get_session),
    # Фильтрация
    filter_name_group: Optional[str] = Query(None,
                                                  description="Значение поля name_group для фильтрации"),
    filter_course: Optional[float] = Query(None,
                                                description="Значение поля course для фильтрации"),
    filter_admission_year: Optional[int] = Query(None,
                                                    description="Значение поля admission_year для фильтрации"),
    filter_university_name: Optional[str] = Query(None,
                                                  description="Значение поля university_name для фильтрации"),
    filter_curator_name: Optional[float] = Query(None,
                                                description="Значение поля curator_name для фильтрации"),
    filter_curator_surname: Optional[int] = Query(None,
                                                    description="Значение поля curator_surname для фильтрации"),
    filter_curator_patronymic: Optional[int] = Query(None,
                                                    description="Значение поля curator_patronymic для фильтрации"),
    # Сортировка
    sort_by: Literal['name_group', 'course', 'admission_year', 'university_name', 'curator_name', 'curator_surname',
    'curator_patronymic'] = Query(None, description="Поле для сортировки: 'name_group', 'course', 'admission_year', "
                                        "'university_name', 'curator_name', 'curator_surname', 'curator_patronymic'"),
    sort_order: Literal['asc', 'desc'] = Query("asc",
                                               description="Сортировка: asc - по возрастанию, desc - по убыванию'"),
    # Пагинация
    num_page: int = Query(1, ge=1, description="Номер страницы"),
    n_records: int = Query(None, ge=1, le=100, description="Количество записей на странице")):
    try:
        query = select(UniversityGroupModel)

        # Фильтрация
        filters = {
            "name_group": filter_name_group,
            "course": filter_course,
            "admission_year": filter_admission_year,
            "university_name": filter_university_name,
            "curator_name": filter_curator_name,
            "curator_surname": filter_curator_surname,
            "curator_patronymic": filter_curator_patronymic,
        }
        for field, value in filters.items():
            if value:
                query = query.filter(getattr(UniversityGroupModel, field) == value)

        # Сортировка
        sort_fields = {
            "name_group": UniversityGroupModel.name_group,
            "course": UniversityGroupModel.course,
            "admission_year": UniversityGroupModel.admission_year,
            "university_name": UniversityGroupModel.university_name,
            "curator_name": UniversityGroupModel.curator_name,
            "curator_surname": UniversityGroupModel.curator_surname,
            "curator_patronymic": UniversityGroupModel.curator_patronymic,
        }
        if sort_by in sort_fields:
            order_by = sort_fields[sort_by]
            query = query.order_by(order_by.desc() if sort_order == "desc" else order_by.asc())

        # Пагинация
        if n_records:
            query = query.offset((num_page - 1) * n_records).limit(n_records)

        records = session.execute(query).scalars().all()
        if not records:
            return records

        records_with_images = []
        for record in records:
            response_data = create_response_data(record)
            records_with_images.append(response_data)
        return records_with_images

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Получение (чтение) записи сущности
@router.get("/university_group/{record_id}")
def get_university_group(record_id: int, session: Session = Depends(get_session)):
    try:
        query = select(UniversityGroupModel).filter(UniversityGroupModel.id == record_id)
        record = session.execute(query).scalars().first()
        if record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        response_data = create_response_data(record)
        return response_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Создание новой записи
@router.post("/university_group/")
def create_university_group(base: UniversityGroupCreateBase = Depends(), photo: UploadFile = File(),
                            session: Session = Depends(get_session),
                            current_user: UserModel = Depends(get_current_user)):
    try:
        # Проверка файла (изображение ли это)
        if not photo.filename.endswith(image_extensions):
            raise HTTPException(status_code=400, detail="Invalid image format.")
        photo_content = photo.file.read()

        new_record = UniversityGroupModel(**base.dict(), curator_photo=photo_content)
        session.add(new_record)
        session.commit()
        return {"detail": "New record successfully created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Редактирование существующей записи
@router.patch("/university_group/{record_id}")
def update_university_group(record_id: int, base: UniversityGroupBase = Depends(), photo: UploadFile = File(None),
                            session: Session = Depends(get_session),
                            current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(UniversityGroupModel).filter(UniversityGroupModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if not selected_record:
            raise HTTPException(status_code=404, detail="Selected record not found.")

        update_data = base.dict(exclude_unset=True)

        # Обновление только переопределенных полей
        for key, value in update_data.items():
            if value is not None:
                setattr(selected_record, key, value)

        # Если есть переопределение изображения
        if photo:
            if not photo.filename.endswith(image_extensions):
                raise HTTPException(status_code=400,detail="Invalid image format.")
            photo_content = photo.file.read()
            selected_record.curator_photo = photo_content

        session.commit()
        return {"detail": "Selected record successfully updated"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Удаление существующей записи
@router.delete("/university_group/{record_id}")
def delete_university_group(record_id: int, session: Session = Depends(get_session),
                            current_user: UserModel = Depends(get_current_user)):
    try:
        query = select(UniversityGroupModel).filter(UniversityGroupModel.id == record_id)
        selected_record = session.execute(query).scalars().first()
        if selected_record is None:
            raise HTTPException(status_code=404, detail="Selected record not found")
        session.delete(selected_record)
        session.commit()
        return {"detail": "Selected record deleted"}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
