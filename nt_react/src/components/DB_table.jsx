import React, { useEffect, useState } from "react";
import {Table, Divider, message, Pagination, Spin, Modal, Image, Button} from "antd";
import getColumns from './getColumns.jsx';
import {fetchData, getFiltersData} from './serviceData.jsx';
import tableFormation from "./tableFormation.js";
import { useNavigate } from "react-router-dom";
import CreateRecord from './AddRecord';
import '@ant-design/v5-patch-for-react-19';

const ViewTableDb = ({ tableName, tableTitle, isAuthenticated}) => {
    const navigate = useNavigate();
    const [data, setData] = useState([]); // Исходные данные из БД
    const [dataAll, setDataAll] = useState([]); // Исходные данные из БД
    const [recordCount, setRecordCount] = useState(0); // Количество записей
    const [loading, setLoading] = useState(true); // Состояние загрузки
    const [currentPage, setCurrentPage] = useState(1); // Текущая страница
    const [recordsPerPage, setRecordsPerPage] = useState(null); // Количество записей на страницу
    const [sortField, setSortField] = useState(null); // Поле для сортировки
    const [sortOrder, setSortOrder] = useState('asc'); // Порядок сортировки
    const [filters, setFilters] = useState({}); // Состояние для фильтров
    const [isModalVisible, setIsModalVisible] = useState(false);
    const [selectedImage, setSelectedImage] = useState(null);


    // Получение данных с сервера
    const loadData = async ( ) => {
        setLoading(true);

        // Установка размерности страниц
        if (isAuthenticated) {
            setRecordsPerPage(localStorage.getItem('settings_pagination'))
        }
        else {
            setRecordsPerPage(5)
        }
        // Получение данных со всеми параметрами
        const fetchedData = await fetchData(tableName, currentPage, recordsPerPage, sortField, sortOrder, filters, isAuthenticated);
        if (fetchedData) {
            setData(fetchedData);
        }

        // Получение количества записей, исходя из ограничений. Получение данных для фильтров
        const [dataAll, recordCount]  = await getFiltersData(tableName, filters);
        if (dataAll) {
            setDataAll(dataAll);
        }
        if (recordCount) {
            setRecordCount(recordCount)
        }

        setLoading(false);
    };

    useEffect(() => {
        loadData();
    }, [setData, sortField, sortOrder, filters, currentPage,  recordsPerPage, recordCount]);


    // Кастомизация строк
    const getRowClassName = (record, index) => {
        const originalIndex = index + (currentPage - 1) * recordsPerPage;
        const isEven = originalIndex % 2 === 0;
        const highlightCondition = record.shouldHighlight;
        const highlightClass = highlightCondition ? 'no-sort-highlight' : '';
        return `${isEven ? 'even-row' : 'odd-row'} ${highlightClass}`.trim();
    };

    // Обработчик фильтров
    const handleFilterChange = (value, tableName, columnName) => {

        switch (tableName) {
            case 'university_coefficient':
                if (columnName === 'basic_scholarship' && value) {
                    const foundRecord = dataAll.find(item => item.basic_scholarship === value);
                    value = foundRecord.basic_scholarship_id;
                }
                break;
            case 'student':
                if (columnName === 'group' && value) {
                    const foundRecord = dataAll.find(item => item.group === value);
                    value = foundRecord.group_id;
                }
                break;
            case 'scholarship_history':
                if (columnName === 'basic_scholarship' && value) {
                    const foundRecord = dataAll.find(item => item.basic_scholarship === value);
                    value = foundRecord.basic_scholarship_id;
                }
                if (columnName === 'student' && value) {
                    const foundRecord = dataAll.find(item => item.student === value);
                    value = foundRecord.student_id;
                }
        }
        const filterMappings = {
            basic_scholarship: {
                name_scholarship: 'filter_name_scholarship',
            },
            university_coefficient: {
                name_university: 'filter_name_university',
                coefficient: 'filter_coefficient',
                basic_scholarship: 'filter_basic_scholarship',

            },
            university_group: {
                name_group: 'filter_name_group',
                course: 'filter_course',
                admission_year: 'filter_admission_year',
                university_name: 'filter_university_name',
                curator_name: 'filter_curator_name',
                curator_surname: 'filter_curator_surname',
                curator_patronymic: 'filter_curator_patronymic'
            },
            student: {
                name: 'filter_name',
                surname: 'filter_surname',
                patronymic: 'filter_patronymic',
                group: 'filter_group',
            },
            scholarship_history: {
                semester: 'filter_semester',
                basic_scholarship: 'filter_basic_scholarship',
                student: 'filter_student'
            }
        };

        const filterKey = filterMappings[tableName]?.[columnName];

        setFilters((prevfilters) => ({
            ...prevfilters,
            [filterKey]: value,
        }));
        console.log('filters', filters)
        setCurrentPage(1);
    };


    const handleRecordCreated = () => {
        loadData();
        handleCancel();
    };

    // Обработчик для перехода к окну редактирования
    const handleEdit = (tableName, id, isAuthenticated) => {
        navigate(`/update/${tableName}/${id}`);
    };

    // Обработчик удаления записи
    const handleDelete = async (record) => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch(`http://127.0.0.1:8000/${tableName}/${record}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${token}`,
                },
            });

            if (!response.ok) {
                const errorData = await response.json();
                console.error('Ошибка при удалении записи:', errorData);
                message.error('Не удалось удалить запись: ' + (errorData.message || 'Неизвестная ошибка'));
                return;
            }

            message.success('Запись удалена успешно');
            setCurrentPage(1);
            loadData();
        } catch (error) {
            console.error('Ошибка:', error);
            message.error('Не удалось удалить запись');
        }
    };

        // Обработчик для открытия модального окна
    const showModal = () => {
        setIsModalVisible(true);
    };

    // Обработчик для закрытия модального окна
    const handleCancel = () => {
        setIsModalVisible(false);
    };

    const handleImageClick = (imageUrl) => {
        setSelectedImage(imageUrl);
        setIsModalVisible(true);
    };

    const handleImageCancel = () => {
        setIsModalVisible(false);
        setSelectedImage(null);
    };

    // Формирование содержимого колонок в зависимости от таблицы
    const columns = getColumns(tableName, dataAll, isAuthenticated, handleDelete, handleEdit, handleFilterChange, handleImageClick);
    // Формирование таблиц
    const columnsFormat = tableFormation(columns, sortField, sortOrder, setSortField, setSortOrder, filters, setFilters);

    return (
        <div className="centered-container">
            <div>
                <Divider style={{ fontSize: '32px', borderColor: '#245B7B' }} >{tableTitle}</Divider>
                <p>
                    По Вашему запросу найдено {recordCount} запись(ей)
                </p>
            </div>
            {loading ? (
                <Spin size="large" />
            ) : (
                <div className="custom-container">
                    <Table
                        columns={columnsFormat}
                        rowClassName={getRowClassName}
                        dataSource={data}
                        rowKey="id"
                        size="default"
                        pagination={false}
                        className="custom-table"
                    />
                    <Modal
                        open={isModalVisible}
                        footer={null}
                        onCancel={handleImageCancel}
                        width={500}
                    >
                    {selectedImage && (
                        <Image
                            src={selectedImage}
                            alt="Изображение"
                            style={{ width: '100%' }}
                        />
                    )}
                    </Modal>

                    <Pagination
                        current={currentPage}
                        pageSize={recordsPerPage}
                        total={recordCount}
                        onChange={(page, pageSize) => {
                            setCurrentPage(page);
                            setRecordsPerPage(pageSize);
                        }}
                    />
                </div>
            )}
            {loading ? (
                <Spin size="large" />
            ) : (
                isAuthenticated && (
                    <div className="button-container">
                        <Button
                            type="primary"
                            className="button_style_2"
                            onClick={(handleRecordCreated) => navigate(`/create/${tableName}`)}>
                            Добавить запись
                        </Button>
                    </div>
                )
            )}
        </div>
    );

};

export default ViewTableDb;



