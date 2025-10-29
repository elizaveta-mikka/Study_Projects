import { EditOutlined, DeleteOutlined } from '@ant-design/icons';
import {Button} from "antd";
import React, { useState } from "react";
import axios from 'axios';

const getColumns = (tableName, data, isAuthenticated, handleDelete, handleEdit, handleFilterChange, handleImageClick) => {

    const commonColumn = {
        title: '№ записи',
        dataIndex: 'key',
        key: 'key',
        width: '50px',
        sorter: false,
    };

    const mapStudentsById = (data) => {
        return data.reduce((acc, student) => {
            acc[student.student] = student.student_id; // Сопоставляем ФИО и ID
            return acc;
        }, {});
    };

    const getUniqueValues = (data, key) => {
        const uniqueValues = [...new Set(data.map(item => item[key]))].map(value => ({
            text: value,
            value: value
        }));
        return [{ text: 'Нет фильтров', value: null }, ...uniqueValues];
    };

    // Колонка для изменения
    const editColumn = {
        key: 'edit',
        render: (text, record) => (
            isAuthenticated ? (
                <Button type="link" onClick={() => handleEdit(tableName, record.id, isAuthenticated)}
                        icon={<EditOutlined style={{ fontSize: '20px' }} />} />
            ) : null
        ),
        sorter: false,
    };

    // Колонка для удаления
    const deleteColumn = {
        key: 'delete',
        render: (text, record) => (
            isAuthenticated ? (
                <Button type="link" danger onClick={() => handleDelete(record.id)}
                        icon={<DeleteOutlined style={{ fontSize: '20px' }} />} />
            ) : null
        ),
        sorter: false,
    };

    switch (tableName) {
        case 'basic_scholarship':
            return [
                commonColumn,
                {
                    title: "Тип стипендии",
                    dataIndex: "name_scholarship",
                    key: "name_scholarship",
                    align: "left",
                    filters: getUniqueValues(data, 'name_scholarship'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'name_scholarship')
                    },
                    filterMultiple: false,
                },
                {
                    title: "Базовый размер стипендии",
                    dataIndex: "basic_amount",
                    key: "basic_amount",
                    align: "center",
                    isFilterable: false,
                },

                editColumn,
                deleteColumn
            ];
        case 'university_coefficient':
            return [
                commonColumn,
                {
                    title: "Название ВУЗа",
                    dataIndex: "name_university",
                    key: "name_university",
                    align: "left",
                    filters: getUniqueValues(data, 'name_university'),
                    onFilter: (value) => {
                        handleFilterChange(value, tableName, 'name_university');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Коэффициент ВУЗа",
                    dataIndex: "coefficient",
                    key: "coefficient",
                    align: "center",
                    filters: getUniqueValues(data, 'coefficient'),
                    onFilter: (value) => {
                        handleFilterChange(value, tableName, 'coefficient');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Тип стипендии",
                    dataIndex: "basic_scholarship",
                    key: "basic_scholarship",
                    align: "left",
                    filters: getUniqueValues(data, 'basic_scholarship'),
                    onFilter: (value) => {
                        handleFilterChange(value, tableName, 'basic_scholarship');
                    },
                    filterMultiple: false,
                },
                editColumn,
                deleteColumn
            ];
        case 'university_group':
            return [
                commonColumn,
                {
                    title: "Название группы",
                    dataIndex: "name_group",
                    key: "name_group",
                    align: "left",
                    filters: getUniqueValues(data, 'name_group'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'name_group');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Номер курса",
                    dataIndex: "course",
                    key: "course",
                    align: "center",
                    filters: getUniqueValues(data, 'course'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'course');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Год поступления",
                    dataIndex: "admission_year",
                    key: "admission_year",
                    align: "center",
                    filters: getUniqueValues(data, 'admission_year'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'admission_year');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Название университета",
                    dataIndex: "university_name",
                    key: "university_name",
                    align: "left",
                    filters: getUniqueValues(data, 'university_name'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'university_name');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Имя куратора",
                    dataIndex: "curator_name",
                    key: "curator_name",
                    align: "left",
                    filters: getUniqueValues(data, 'curator_name'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'curator_name');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Фамилия куратора",
                    dataIndex: "curator_surname",
                    key: "curator_surname",
                    align: "left",
                    filters: getUniqueValues(data, 'curator_surname'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'curator_surname');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Отчество куратора",
                    dataIndex: "curator_patronymic",
                    key: "curator_patronymic",
                    align: "left",
                    filters: getUniqueValues(data, 'curator_patronymic'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'curator_patronymic');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Фото куратора",
                    dataIndex: "curator_photo",
                    key: "curator_photo",
                    render: (text, record) => (
                        <a onClick={() => handleImageClick(record.curator_photo)}>Открыть фото</a>
                    ),
                },
                editColumn,
                deleteColumn
            ];
        case 'student':
            return [
                commonColumn,
                {
                    title: "Имя студента",
                    dataIndex: "name",
                    key: "name",
                    align: "left",
                    filters: getUniqueValues(data, 'name'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'name');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Фамилия студента",
                    dataIndex: "surname",
                    key: "surname",
                    align: "left",
                    filters: getUniqueValues(data, 'surname'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'surname');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Отчество студента",
                    dataIndex: "patronymic",
                    key: "patronymic",
                    align: "left",
                    filters: getUniqueValues(data, 'patronymic'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'patronymic');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Группа студента",
                    dataIndex: "group",
                    key: "group",
                    align: "left",
                    filters: getUniqueValues(data, 'group'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'group');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Адрес студента",
                    dataIndex: "address",
                    key: "address",
                    align: "left",
                },
                editColumn,
                deleteColumn
            ];
        case 'scholarship_history':
            return [
                commonColumn,
                {
                    title: "Номер семестра",
                    dataIndex: "semester",
                    key: "semester",
                    align: "center",
                    filters: getUniqueValues(data, 'semester'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'semester');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Тип стипендии",
                    dataIndex: "basic_scholarship",
                    key: "basic_scholarship",
                    align: "left",
                    filters: getUniqueValues(data, 'basic_scholarship'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'basic_scholarship');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Студент, получающий стипендию",
                    dataIndex: "student",
                    key: "student",
                    align: "left",
                    filters: getUniqueValues(data, 'student'),
                    onFilter: (value, record) => {
                        handleFilterChange(value, tableName, 'student');
                    },
                    filterMultiple: false,
                },
                {
                    title: "Итоговая сумма стипендии",
                    dataIndex: "basic_amount",
                    key: "basic_amount",
                    align: "center",
                },
                editColumn,
                deleteColumn
            ];
        default:
            return [];
    }
};

export default getColumns;
