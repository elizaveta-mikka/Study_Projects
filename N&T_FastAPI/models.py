from sqlalchemy import Column, Integer, String, ForeignKey, Float, Enum, LargeBinary
from sqlalchemy.orm import relationship
from fastapi import Depends
from base import Base, get_session

session = Depends(get_session)

# Таблица - Базовая стипендия
class BasicScholarship(Base):
    __tablename__ = "basic_scholarship"

    id = Column(Integer, primary_key=True)
    name_scholarship = Column(Enum('Повышенная', 'Обычная', 'Социальная'))
    basic_amount = Column(Integer)
    university_coefficient = relationship("UniversityCoefficient", back_populates="basic_scholarship",
                                          cascade="all, delete-orphan")


# Таблица - Коэффициенты по ВУЗам
class UniversityCoefficient(Base):
    __tablename__ = "university_coefficient"

    id = Column(Integer, primary_key=True)
    name_university = Column(String)
    coefficient = Column(Float)
    basic_scholarship_id = Column(Integer, ForeignKey("basic_scholarship.id"), nullable=False)
    basic_scholarship = relationship("BasicScholarship", back_populates="university_coefficient")


# Таблица - Группы в университете
class UniversityGroup(Base):
    __tablename__ = "university_group"

    id = Column(Integer, primary_key=True)
    name_group = Column(String)
    course = Column(Integer)
    admission_year = Column(Integer)
    university_name = Column(String)
    curator_name = Column(String)
    curator_surname = Column(String)
    curator_patronymic = Column(String)
    curator_photo = Column(LargeBinary)


# Таблица - Студенты
class Student(Base):
    __tablename__ = "student"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    surname = Column(String)
    patronymic = Column(String)
    group_id = Column(Integer, ForeignKey("university_group.id"))
    address = Column(String)

    group = relationship("UniversityGroup")
    scholarship_history = relationship("ScholarshipHistory", back_populates="student", cascade="all, delete-orphan")


# Таблица - История назначения стипендии по семестрам
class ScholarshipHistory(Base):
    __tablename__ = "scholarship_history"

    id = Column(Integer, primary_key=True)
    semester = Column(Integer)
    basic_scholarship_id = Column(Integer, ForeignKey("basic_scholarship.id"))
    student_id = Column(Integer, ForeignKey("student.id"))
    basic_amount = Column(Integer)

    student = relationship("Student", back_populates="scholarship_history")
    scholarship_type = relationship("BasicScholarship")


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String)
    user_surname = Column(String)
    user_patronymic = Column(String)
    email = Column(String)
    username = Column(String)
    password = Column(String)
    settings_pagination = Column(Integer, nullable=True, default=10)






