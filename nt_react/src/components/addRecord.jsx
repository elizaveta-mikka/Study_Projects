import React, {useEffect, useState} from "react";
import {Button, Divider, Form, Input, message, Select} from "antd";
import {UploadOutlined} from '@ant-design/icons';
import {useParams} from "react-router-dom";
import columnsConfig from './configColumns';
import { formatDisplayText } from './displayTextFormatter';
import axios from "axios";

const CreateRecord = ({isAuthenticated, onRecordCreated}) => {
    const { tableName } = useParams();
    const [form] = Form.useForm();
    const [foreignKeyData, setForeignKeyData] = useState({});
    const [fileData, setFileData] = useState([]);
    const token = localStorage.getItem('access_token');



    // Получение данных внешних ключей
    useEffect(() => {
        const fetchForeignKeyData = async () => {
            if (columnsConfig[tableName]) {
                const foreignKeys = columnsConfig[tableName].filter(col => col.isForeignKey);
                for (const key of foreignKeys) {
                    try {
                        console.log('key', key)
                        const response = await fetch(`http://127.0.0.1:8000/${key.key}`);
                        if (!response.ok) {
                            throw new Error(`Ошибка при получении данных для ${key.title}`);
                        }
                        const data = await response.json();
                        console.log('data', data)
                        setForeignKeyData(prev => ({ ...prev, [key.key]: data }));
                        console.log('for key', foreignKeyData)
                    } catch (error) {
                        console.error(error);
                        message.error(`Не удалось получить данные для ${key.title}`);
                    }
                }
            }
        };

        fetchForeignKeyData();
    }, [tableName, columnsConfig, fileData]);

const handleCreate = async (values) => {

    if (tableName === 'university_group') {
        if (fileData) {
            await sendRequest(values, fileData);
        } else {
            message.error('Фотография не выбрана!')
        }

    } else {
        await sendRequest(values);
    }
};

const sendRequest = async (values, photo) => {
    try {
        console.log('values', values)
        const params = new URLSearchParams(values);
        const formData = new FormData();
        formData.append('photo', photo);

        const response = await axios.post(`http://127.0.0.1:8000/${tableName}/?${params}`, formData, {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'multipart/form-data',
            },
            params: formData
        });
        console.log('Ответ:', response.data);
        window.location.href = `/${tableName}/`;
    } catch (error) {
            console.error('Ошибка:', error);
        }
    };



    const handleFileChange = (event) => {
        const file = event.target.files[0];
        if (file) {
            setFileData(file);
            form.setFieldsValue({ photo: file });
        }
    };

    const handleSubmit = async (values) => {
        if (!fileData) {
            message.error('Пожалуйста, загрузите изображение!');
            return;
        }

        await handleCreate(values);
    }

    const columns = columnsConfig[tableName] || []; // Получаем колонки для конкретной таблицы

    return (
            <div className="centered-container">
                <Divider style={{fontSize: '32px', borderColor: '#245B7B'}}>
                    Добавление новой записи
                </Divider>
                <Form onFinish={handleSubmit} className="custom-container" form={form} initialValues={{ photo: null }}>

                    <div className="field-container">
                        {columns.map(column => (
                            column.dataIndex && (

                                <Form.Item
                                    key={column.dataIndex}
                                    label={column.title}
                                    name={column.dataIndex}
                                    rules={column.rules}
                                    required={column.required}
                                    help={column.description}
                                >
                                    {column.isForeignKey ? (
                                        <Select>
                                            {foreignKeyData[column.key]?.map(record => {
                                                const displayText = formatDisplayText(tableName, record, column.dataIndex);

                                                return (
                                                    <Select.Option key={record.id} value={record.id}>
                                                        {displayText}
                                                    </Select.Option>
                                                );
                                            })}
                                        </Select>
                                    ) : (
                                        React.createElement(column.component, column.props)
                                    )}
                                </Form.Item>

                            )
                        ))}
                        {tableName === 'university_group' && (
                            <div>
                                <Form.Item label="Фотография куратора:"
                                           name='photo'
                                           rules={[{ required: true, message: 'Пожалуйста, загрузите фотографию' }]}
                                           >
                                <Input
                                    type="file"
                                    accept="image/*"
                                    onChange={handleFileChange}
                                    style={{ display: 'none' }}
                                    id="file-upload"
                                />
                                    <label htmlFor="file-upload">
                                        <Button icon={<UploadOutlined />} onClick={() => document.getElementById('file-upload').click()}>
                                            Загрузить изображение
                                        </Button>
                                    </label>
                                    {fileData && <p>Выбран файл: {fileData.name}</p>}
                                </Form.Item>
                            </div>
                        )}
                        <Form.Item>
                            <Button type="primary" htmlType="submit" className="button_style_2">
                                Создать
                            </Button>
                        </Form.Item>

                    </div>
                </Form>
            </div>


        );

};

export default CreateRecord;

