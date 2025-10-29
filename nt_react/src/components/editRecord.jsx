import React, { useEffect, useState } from "react";
import {Form, Input, Button, message, Select, Modal, Divider} from "antd";
import { useParams } from "react-router-dom";
import columnsConfig from './configColumns';
import {UploadOutlined} from "@ant-design/icons";
import axios from "axios";
import { formatDisplayText } from './displayTextFormatter';


const EditRecord = ({ isAuthenticated }) => {
    const { tableName, id } = useParams(); // Передаваемые параметры
    const [form] = Form.useForm();
    const [record, setRecord] = useState(null);
    const [fileData, setFileData] = useState();
    const [isModalVisible, setIsModalVisible] = useState(false);
    const [foreignKeyData, setForeignKeyData] = useState({});
    const [imageSrc, setImageSrc] = useState('');
    const token = localStorage.getItem('access_token');

    const fetchRecord = async () => { // Получение параметров записи
        try {
            const response = await fetch(`http://127.0.0.1:8000/${tableName}/${id}`);
            if (!response.ok) {
                const errorData = await response.json();
                message.error(errorData.message || 'Ошибка при получении записи');
                return;
            }
            const data = await response.json();
            console.log(data);
            setRecord(data);
        } catch (error) {
            console.error('Ошибка при получении записи:', error);
            message.error('Не удалось получить запись');
        }
    }

    const fetchForeignKeyData = async () => { // Получение информации из связанных таблиц
        if (columnsConfig[tableName]) {
            const foreignKeys = columnsConfig[tableName].filter(col => col.isForeignKey);
            for (const key of foreignKeys) {
                try {
                    const response = await fetch(`http://127.0.0.1:8000/${key.key}`);
                    if (!response.ok) {
                        message.error(`Ошибка при получении данных для ${key.title}`);
                        continue;
                    }
                    const data = await response.json();
                    setForeignKeyData(prev => ({...prev, [key.key]: data}));
                } catch (error) {
                    console.error(error);
                    message.error(`Не удалось получить данные для ${key.title}`);
                }
            }
        }
    }

    useEffect(() => {
        fetchRecord();
        fetchForeignKeyData();

    }, [tableName, id]);


    const handleEdit = async (values) => { // Обновление данных записи
        const formData = new FormData();
        try {
            const params = new URLSearchParams(values);
            if (tableName === 'university_group') {
                if (fileData) {

                    formData.append('photo', fileData);
                }
            }
            const response = await axios.patch(`http://127.0.0.1:8000/${tableName}/${id}?${params}`, formData,{
                headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'multipart/form-data',
                },
                params: formData
            });

            const responseData = await response.data;
            console.log('Ответ сервера:', responseData);

            if (response.status !== 200) {
                message.error(`Ошибка при обновлении записи: ${responseData.message || 'Неизвестная ошибка'}`);
                return;
            }

            setRecord(responseData);
            message.success('Запись обновлена успешно');
            window.location.href = `/${tableName}/`;
        } catch (error) {
            console.error('Ошибка:', error);
            message.error('Не удалось обновить запись');
        }
    };

    if (!record) {
        return <p>Загрузка...</p>;
    }

    const handleFileChange = (event) => { // Чтение изображения
        const file = event.target.files[0];
        if (file) {
            setFileData(file);
            form.setFieldsValue({ photo: file });
        }
    };

    const showImageModal = (src) => { // Показ изображения
        setImageSrc(src);
        setIsModalVisible(true);
    };

    const handleModalClose = () => { // Свертывание окна с изображением
        setIsModalVisible(false);
        setImageSrc('');
    };

    const columns = columnsConfig[tableName] || [];

    return (
        <div className="centered-container">
            <Divider style={{fontSize: '32px', borderColor: '#245B7B'}}>
                Изменение записи
            </Divider>
        <Form initialValues={{ ...record, photo: record.curator_photo }} onFinish={handleEdit} className="custom-container">
            <div className="field-container">
            {columns.map(column => (
                column.dataIndex && (
                    <Form.Item
                        key={column.dataIndex}
                        label={column.title}
                        name={column.dataIndex}
                        rules={column.rules}
                        required={column.required}
                        help={column.description}>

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
                               name="photo"
                               rules={[{ required: true, message: 'Пожалуйста, загрузите изображение!' }]}>
                        <input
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
                        {fileData ? (
                            <p>
                                Выбран файл:
                                <Button
                                    type="link"
                                    onClick={() => showImageModal(URL.createObjectURL(fileData))}>
                                    Просмотр изображения
                                </Button>
                            </p>
                        ) : record.curator_photo? ( // Исходная фотография
                            <p>
                                Исходный файл:
                                <Button
                                    type="link"
                                    onClick={() => showImageModal(record.curator_photo)}>
                                    Просмотр изображения
                                </Button>
                            </p>
                        ) : null}
                    </Form.Item>
                </div>
            )}
            <Form.Item>
                <Button type="primary"
                        className="button_style_2"
                        htmlType="submit">
                    Сохранить
                </Button>
            </Form.Item>


            <Modal
                title="Просмотр изображения"
                open={isModalVisible}
                onCancel={handleModalClose}
                footer={null}>
                <img alt="Изображение" src={imageSrc} style={{ width: '100%', height: 'auto' }} />
            </Modal>

            </div>
        </Form>
        </div>
    );
};

export default EditRecord;



