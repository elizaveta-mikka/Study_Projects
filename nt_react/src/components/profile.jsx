import React, { useEffect, useState } from 'react';
import {Form, Input, Button, message, Divider} from 'antd';
import { useNavigate } from 'react-router-dom';
import columnsConfig from './configColumns';
import axios from 'axios';

const Profile = ({ setIsAuthenticated }) => {
  const [user, setUser] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const token = localStorage.getItem('access_token');
  const user_id = localStorage.getItem('id_user');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchUser  = async () => {
      if (token) {
        try {
          const response = await axios.get('http://localhost:8000/user/', {
            headers: { Authorization: `Bearer ${token}` },
          });
          setUser (response.data);
          localStorage.setItem('settings_pagination', response.data.settings_pagination);
        } catch (error) {
          console.error('Failed to fetch user data:', error);
        }
      }
    };
    fetchUser ();
  }, [token]);

  const handleUpdateUser  = async (values) => {
    try {

      const params = new URLSearchParams(values)
      const { newPassword, ...rest } = values;
      if (newPassword) {
        params.append('password', newPassword);
      }

      await axios.patch(`http://localhost:8000/user/${user_id}/?${params}`, params,{
        headers: { Authorization: `Bearer ${token}` },
      });
      setUser (values);
      setIsEditing(false);
      localStorage.setItem('settings_pagination', values.settings_pagination);
      message.success('Данные пользователя обновлены успешно!');
    } catch (error) {
      console.error('Failed to update user data:', error);
      message.error('Ошибка при обновлении данных пользователя.');
    }
  };

  const handleDeleteUser  = async () => {
    if (window.confirm('Вы уверены, что хотите удалить свой профиль?')) {
      try {
        await axios.delete(`http://localhost:8000/user/${user_id}/`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        alert('Профиль удален.');
        localStorage.removeItem('access_token');
        localStorage.removeItem('id_user');
        setIsAuthenticated(false);
        navigate('/');
      } catch (error) {
        console.error('Failed to delete user:', error);
      }
    }
  };

  return (
    <div className="centered-container">
      <Divider style={{fontSize: '32px', borderColor: '#245B7B'}}>
        Личный кабинет
      </Divider>
      {user ? (
        <div>
          {isEditing ? (
            <Form
              layout="vertical"
              initialValues={user}
              onFinish={handleUpdateUser}
            >
            <div className="custom-container">
              <div className="field-container">
                {columnsConfig.user.map((field) => (
                    <Form.Item
                        key={field.dataIndex}
                        name={field.dataIndex}
                        label={field.title}
                        rules={field.rules}>
                          {React.createElement(field.component, field.props)}
                    </Form.Item>
                ))}

                <Form.Item>
                  <div className="centered-container">
                    <Button type="primary" htmlType="submit" className="button_style_2">
                      Сохранить изменения
                    </Button>

                    <Button onClick={() => setIsEditing(false)} className="button_style_1">
                      Отменить изменения
                    </Button>
                  </div>
                </Form.Item>
              </div>
            </div>
            </Form>
          ) : (
            <div className="custom-container">
                <p className='userInfo'>Имя: {user.user_name}</p>
                <p className='userInfo'>Фамилия: {user.user_surname}</p>
                <p className='userInfo'>Отчество: {user.user_surname}</p>
                <p className='userInfo'>Логин: {user.username}</p>
                <p className='userInfo'>Email: {user.email}</p>

                <div className="button-container">
                  <Button onClick={() => setIsEditing(true)}
                        className="button_style_1">
                    Редактировать профиль
                  </Button>

                  <Button onClick={handleDeleteUser}
                      type="primary"
                      className="button_style_2">
                    Удалить профиль
                  </Button>
                </div>
            </div>
          )}
        </div>
      ) : (
        <p>Загрузка информации о пользователе...</p>
      )}
    </div>
  );
};

export default Profile;

