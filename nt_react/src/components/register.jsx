import {Form, Input, Button, message, Divider} from 'antd';
import { useNavigate } from 'react-router-dom';
import columnsConfig from './configColumns';
import React, { useState } from 'react';
import axios from 'axios';

const Register = ({ setIsAuthenticated }) => {
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const onFinish = async (values) => {
    setLoading(true);

    if (!values.username || !values.password || !values.user_name || !values.user_surname || !values.user_patronymic || !values.email || !values.settings_pagination) {
      console.error('Не все поля заполнены!');
      setLoading(false);
      return;
    }

    try {
      const registerResponse = await axios.post
      (`http://localhost:8000/register/?user_name=${values.user_name}&user_surname=${values.user_surname}&user_patronymic=${values.user_patronymic}&email=${values.email}&username=${values.username}&password=${values.password}&settings_pagination=${values.settings_pagination}`);

      message.success('Регистрация успешна!');

      const loginResponse = await axios.post(`http://localhost:8000/auth/?username=${values.username}&password=${values.password}`);

      console.log(loginResponse)
      localStorage.setItem('access_token', loginResponse.data.access_token);
      localStorage.setItem('settings_pagination', values.settings_pagination);
      localStorage.setItem('id_user', loginResponse.data.id);
      setIsAuthenticated(true);
      navigate('/');
    } catch (error) {
      console.error('Ошибка:', error.response);
      message.error(error.response?.data?.detail || 'Ошибка регистрации или входа!');
    } finally {
      setLoading(false);
    }
  };

  return (
      <div className="centered-container">
          <Divider style={{ fontSize: '32px', borderColor: '#245B7B' }} >
            Регистрация пользователя
          </Divider>
            <Form onFinish={onFinish} layout="vertical">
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
                          <Button type="primary" htmlType="submit" loading={loading} className="button_style_2">
                            Зарегистрироваться
                          </Button>
                        </Form.Item>

                    </div>
                </div>
            </Form>
      </div>
  );
};

export default Register;




