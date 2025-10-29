import React, { useState } from 'react';
import {Form, Input, Button, message, Divider} from 'antd';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';


const Login = ({ setIsAuthenticated }) => {
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const onFinish = async (values) => {
    setLoading(true);

    if (!values.username || !values.password) {
      console.error('Пользователь или пароль не указаны!');
      setLoading(false);
      return;
    }

    try {
      const response = await axios.post
      (`http://127.0.0.1:8000/auth/?username=${values.username}&password=${values.password}`);

      setTimeout(() => {
        message.success('Успешный вход!');
      }, 0);

      localStorage.setItem('access_token', response.data.access_token);
      localStorage.setItem('id_user', response.data.id);
      setIsAuthenticated(true);
      navigate('/');
    } catch (error) {
      console.error('Ошибка:', error.response);
      setTimeout(() => {
        message.error(error.response?.data?.detail || 'Ошибка входа!');
      }, 0);
    } finally {
      setLoading(false);
    }
  };

  return (
      <div className="centered-container">
        <Divider style={{ fontSize: '32px', borderColor: '#245B7B' }} >
          Авторизация пользователя
        </Divider>
        <Form onFinish={onFinish} layout="vertical">
          <div className="custom-container">
            <div className="field-container">
              <Form.Item
                name="username"
                label="Имя пользователя"
                rules={[{ required: true, message: 'Не введено имя пользователя!' }]}>
                <Input />
              </Form.Item>

              <Form.Item
                name="password"
                label="Пароль"
                rules={[{ required: true, message: 'Не введен пароль!' }]}>
                <Input.Password />
              </Form.Item>

              <Form.Item>
                <Button type="primary"
                        htmlType="submit"
                        loading={loading}
                        className="button_style_2">
                  Войти
                </Button>
              </Form.Item>
            </div>
          </div>
        </Form>
      </div>
  );
};

export default Login;





