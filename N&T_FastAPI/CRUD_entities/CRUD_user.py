from fastapi import APIRouter, HTTPException, Depends
from fastapi_jwt import JwtAccessBearer, JwtAuthorizationCredentials
from sqlalchemy.future import select
from sqlalchemy.orm import Session
from models import User as UserModel
from schema import UserBase  # для обновления
from schema import UserRegisterBase  # для регистрации
from schema import UserAuthBase  # для авторизации
from base import get_session
from passlib.context import CryptContext  # для хеширования паролей
from datetime import timedelta

router = APIRouter()

TOKEN_EXPIRE_MINUTES = 60*24

# Инициализация JWT
with open("secret_key.txt", "r") as file:
    JWT_SECRET = file.read().strip()
access_security = JwtAccessBearer(secret_key=JWT_SECRET)

# Хеширование пароля
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(password: str):
    return pwd_context.hash(password)


# Получение пользователя по имени
def get_user(username: str, session: Session):
    query = select(UserModel).filter(UserModel.username == username)
    user = session.execute(query).scalar_one_or_none()
    return user


# Регистрация пользователя
@router.post("/register/")
def user_registration(base: UserRegisterBase = Depends(), session: Session = Depends(get_session)):
    existing_user = get_user(base.username, session)
    if existing_user:
        raise HTTPException(status_code=422, detail="This user already exists")
    hashed_password = hash_password(base.password)
    new_record = UserModel(
        user_name=base.user_name,
        user_surname=base.user_surname,
        user_patronymic=base.user_patronymic,
        email=base.email,
        username=base.username,
        password=hashed_password,
        settings_pagination=base.settings_pagination
    )
    session.add(new_record)
    session.commit()
    session.refresh(new_record)
    return new_record


# Авторизация пользователя
@router.post("/auth/")
def user_authorization(base: UserAuthBase = Depends(), session: Session = Depends(get_session)):
    existing_user = get_user(base.username, session)
    if not existing_user:
        raise HTTPException(status_code=400, detail="This user not found")
    verified_password = pwd_context.verify(base.password, existing_user.password)
    if not verified_password:
        raise HTTPException(status_code=401, detail="Verification error")
    token = access_security.create_access_token(subject={"username": existing_user.username})

    token = access_security.create_access_token(
        subject={"username": existing_user.username},
        expires_delta=timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    )

    return {
        "id": existing_user.id,
        "username": existing_user.username,
        "access_token": token
    }


# Получение текущего пользователя
def get_current_user(credentials: JwtAuthorizationCredentials = Depends(access_security),  # инфорамция о JWT-токене
                     session: Session = Depends(get_session)):

    subject = credentials.subject
    if isinstance(subject, dict) and "username" in subject:
        username = subject["username"]
    elif isinstance(subject, str):
        username = subject
    else:
        raise HTTPException(status_code=401, detail="Error in token")
    user = get_user(username, session)
    if not user:
        raise HTTPException(status_code=400, detail="This user not found")
    return user


# Получение информации о текущем пользователе
@router.get("/user/")
def read_current_user(current_user: UserModel = Depends(get_current_user)):
    return {
        "user_name": current_user.user_name,
        "user_surname": current_user.user_surname,
        "user_patronymic": current_user.user_patronymic,
        "email": current_user.email,
        "username": current_user.username,
        "settings_pagination": current_user.settings_pagination
    }


# Изменение информации о пользователе
@router.patch("/user/{record_id}/")
def update_current_user(record_id: int, base: UserBase = Depends(), current_user: UserModel = Depends(get_current_user),
                        session: Session = Depends(get_session)):
    selected_record = session.get(UserModel, record_id)
    if not selected_record:
        raise HTTPException(status_code=400, detail="This user not found")

    if selected_record.username != current_user.username:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")

    update_data = base.dict(exclude_unset=True)

    for key, value in update_data.items():
        if key == 'password' and value is not None:
            hashed_password = hash_password(base.password)
            setattr(selected_record, key, hashed_password)
        elif value is not None:
            setattr(selected_record, key, value)

    session.commit()
    session.refresh(selected_record)
    return selected_record


# Удаление пользователя
@router.delete("/user/{record_id}/")
def delete_current_user(record_id: int, current_user: UserModel = Depends(get_current_user),
                session: Session = Depends(get_session)):
    user = session.get(UserModel, record_id)
    if not user:
        raise HTTPException(status_code=400, detail="This user not found")

    if user.username != current_user.username:
        raise HTTPException(status_code=403, detail="Not authorized to delete this user")

    session.delete(user)
    session.commit()
    return {"detail": "Selected record deleted"}
