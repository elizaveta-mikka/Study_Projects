from pydantic import BaseModel, Field
from typing import Literal, Optional


#Base - update
#CreateBase - create


class BasicScholarshipBase(BaseModel):
    name_scholarship: Optional[Literal['Повышенная', 'Обычная', 'Социальная']] = Field(None, title='Тип стипендии')
    basic_amount: Optional[int] = Field(None, ge=1000, le=10000, title='Базовый размер стипендии')


class BasicScholarshipCreateBase(BaseModel):
    name_scholarship: Literal['Повышенная', 'Обычная', 'Социальная'] = Field(..., title='Тип стипендии')
    basic_amount: Optional[int] = Field(..., ge=1000, le=10000, title='Базовый размер стипендии')


class UniversityCoefficientBase(BaseModel):
    name_university: Optional[str] = Field(None, min_length=2, max_length=50, title='Название университета')
    coefficient: Optional[float] = Field(None, ge=1.0, le=2.0, title='Коэффициент стипендии в вузе')
    basic_scholarship_id: Optional[int] = Field(None, ge=1, title='Тип стипендии')


class UniversityCoefficientCreateBase(BaseModel):
    name_university: Optional[str] = Field(..., min_length=2, max_length=50, title='Название университета')
    coefficient: Optional[float] = Field(..., ge=1.0, le=2.0, title='Коэффициент стипендии в вузе')
    basic_scholarship_id: Optional[int] = Field(..., ge=1, title='Тип стипендии')


class UniversityGroupBase(BaseModel):
    name_group: Optional[str] = Field(None, min_length=5, max_length=15, title='Название группы')
    course: Optional[int] = Field(None, ge=1, le=6, title='Курс')
    admission_year: Optional[int] = Field(None, ge=2018, le=2024, title='Год поступления')
    university_name: Optional[str] = Field(None, min_length=2, max_length=50, title='Название университета')
    curator_name: Optional[str] = Field(None, min_length=2, max_length=50, title='Имя куратора')
    curator_surname: Optional[str] = Field(None, min_length=2, max_length=50, title='Фамилия куратора')
    curator_patronymic: Optional[str] = Field(None, min_length=5, max_length=50, title='Отчество куратора')


class UniversityGroupCreateBase(BaseModel):
    name_group: Optional[str] = Field(..., min_length=5, max_length=15, title='Название группы')
    course: Optional[int] = Field(..., ge=1, le=5, title='Курс')
    admission_year: Optional[int] = Field(..., ge=2018, le=2024, title='Год поступления')
    university_name: Optional[str] = Field(..., min_length=2, max_length=50, title='Название университета')
    curator_name: Optional[str] = Field(..., min_length=2, max_length=50, title='Имя куратора')
    curator_surname: Optional[str] = Field(..., min_length=2, max_length=50, title='Фамилия куратора')
    curator_patronymic: Optional[str] = Field(..., min_length=5, max_length=50, title='Отчество куратора')


class StudentBase(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50, title='Имя студента')
    surname: Optional[str] = Field(None, min_length=2, max_length=50, title='Фамилия студента')
    patronymic: Optional[str] = Field(None, min_length=5, max_length=50, title='Отчество студента')
    group_id: Optional[int] = Field(None, ge=1, title='Номер группы')
    address: Optional[str] = Field(None, min_length=10, max_length=100, title='Адрес')


class StudentCreateBase(BaseModel):
    name: Optional[str] = Field(..., min_length=2, max_length=50, title='Имя студента')
    surname: Optional[str] = Field(..., min_length=2, max_length=50, title='Фамилия студента')
    patronymic: Optional[str] = Field(..., min_length=5, max_length=50, title='Отчество студента')
    group_id: Optional[int] = Field(..., ge=1, title='Номер группы')
    address: Optional[str] = Field(..., min_length=10, max_length=100, title='Адрес')


class ScholarshipHistoryBase(BaseModel):
    semester: Optional[int] = Field(None, ge=1, le=12, title='Номер семестра')
    basic_scholarship_id: Optional[int] = Field(None, ge=1, title='Тип стипендии')
    student_id: Optional[int] = Field(None, ge=1, title='ID студента')


class ScholarshipHistoryCreateBase(BaseModel):
    semester: Optional[int] = Field(..., ge=1, le=12, title='Номер семестра')
    basic_scholarship_id: Optional[int] = Field(..., ge=1, title='Тип стипендии')
    student_id: Optional[int] = Field(..., ge=1, title='ID студента')


class UserBase(BaseModel):
    user_name: Optional[str] = Field(None, min_length=2, max_length=50, title='Имя пользователя')
    user_surname: Optional[str] = Field(None, min_length=2, max_length=50, title='Фамилия пользователя')
    user_patronymic: Optional[str] = Field(None, min_length=5, max_length=50, title='Отчество пользователя')
    email: Optional[str] = Field(None, min_length=5, max_length=50, title='Email')
    username: Optional[str] = Field(None, min_length=3, max_length=50, title='Логин')
    password: Optional[str] = Field(None, min_length=3, max_length=50, title='Пароль')
    settings_pagination: Optional[int] = Field(None, ge=1, title='Настройки пагинации (количество записей на странице)')


class UserRegisterBase(BaseModel):
    user_name: Optional[str] = Field(..., min_length=2, max_length=50, title='Имя пользователя')
    user_surname: Optional[str] = Field(..., min_length=2, max_length=50, title='Фамилия пользователя')
    user_patronymic: Optional[str] = Field(..., min_length=5, max_length=50, title='Отчество пользователя')
    email: Optional[str] = Field(..., min_length=5, max_length=50, title='Email')
    username: Optional[str] = Field(..., min_length=3, max_length=50, title='Логин')
    password: Optional[str] = Field(..., min_length=3, max_length=50, title='Пароль')
    settings_pagination: Optional[int] = Field(None, ge=1, title='Настройки пагинации (количество записей на странице)')


class UserAuthBase(BaseModel):
    username: Optional[str] = Field(..., min_length=3, max_length=50, title='Логин')
    password: Optional[str] = Field(..., min_length=3, max_length=50, title='Пароль')


class BasicScholarship(BasicScholarshipBase):
    id: int


class UniversityCoefficient(UniversityCoefficientBase):
    id: int


class UniversityGroup(UniversityGroupBase):
    id: int


class Student(StudentBase):
    id: int


class ScholarshipHistory(ScholarshipHistoryBase):
    id: int


class User(UserBase):
    id: int


class BasicScholarshipCreate(BasicScholarshipBase):
    pass


class UniversityCoefficientCreate(UniversityCoefficientBase):
    pass


class UniversityGroupCreate(UniversityGroupBase):
    pass


class StudentCreate(StudentBase):
    pass


class ScholarshipHistoryCreate(ScholarshipHistoryBase):
    pass


class UserCreate(UserBase):
    pass
