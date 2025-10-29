import axios from 'axios';
import { message } from 'antd';

export const fetchData = async (tableName,
                                currentPage,
                                recordsPerPage,
                                sortField,
                                sortOrder,
                                filters) => {
    let enrichedData;
    try {
        // Запрос к API
        const response = await axios.get(`http://127.0.0.1:8000/${tableName}/`, {
            params: {
                ...filters,
                sort_by: sortField,
                sort_order: sortOrder,
                n_records: recordsPerPage,
                num_page: currentPage

            }
        });

        if (Array.isArray(response.data)) {
            enrichedData = response.data;
        } else {
            console.log(response.data);
            message.error("Неверный формат данных: ожидается массив");
            return null;
        }

        // Получение данных из связанных таблиц
        switch (tableName) {
            case 'university_coefficient':
                const basic_scholarshipResponse = await axios.get(`http://127.0.0.1:8000/basic_scholarship/`);
                const basic_scholarship = basic_scholarshipResponse.data;

                // Создаем объект для быстрого доступа к названиям стипендий по их id
                const scholarshipMap = {};
                basic_scholarship.forEach(scholarship => {
                    scholarshipMap[scholarship.id] = scholarship.name_scholarship; // Сохраняем название стипендии по её id
                });

                // Обогащаем данные студентов, добавляя название стипендии
                enrichedData = enrichedData.map(item => ({
                    ...item,
                    basic_scholarship: scholarshipMap[item.basic_scholarship_id] || "Неизвестно", // Используем объект для получения названия стипендии
                }));

                // Сортируем по названию стипендии
                if (sortField === 'basic_scholarship') {
                    enrichedData.sort((a, b) => {
                    const nameA = a.basic_scholarship ? a.basic_scholarship.toLowerCase() : '';
                    const nameB = b.basic_scholarship ? b.basic_scholarship.toLowerCase() : '';
                    if (sortOrder === 'asc') {
                        return nameA.localeCompare(nameB);
                    } else {
                        return nameB.localeCompare(nameA);
                    }
                });
            }
            break;

            case 'student':
                const university_groupResponse = await axios.get(`http://127.0.0.1:8000/university_group/`);
                const university_group = university_groupResponse.data;

                // Создаем объект для быстрого доступа к названиям групп по их id
                const groupMap = {};
                university_group.forEach(group => {
                    groupMap[group.id] = group.name_group; // Сохраняем название группы по её id
                });

                // Обогащаем данные студентов, добавляя название группы
                enrichedData = enrichedData.map(item => ({
                    ...item,
                    group: groupMap[item.group_id] || "Неизвестно", // Используем объект для получения названия группы
                }));

                // Сортируем по названию группы
                if (sortField === 'group') {
                    enrichedData.sort((a, b) => {
                        const nameA = a.group ? a.group.toLowerCase() : '';
                        const nameB = b.group ? b.group.toLowerCase() : '';
                        if (sortOrder === 'asc') {
                            return nameA.localeCompare(nameB);
                        } else {
                            return nameB.localeCompare(nameA);
                        }
                    });
                }
                break;

            case 'scholarship_history':
                    const basic_scholarshipResponse2 = await axios.get(`http://127.0.0.1:8000/basic_scholarship/`);
                    const basic_scholarship2 = basic_scholarshipResponse2.data;

                    // Создаем объект для быстрого доступа к названиям стипендий по их id
                    const scholarshipMap2 = {};
                    basic_scholarship2.forEach(scholarship => {
                        scholarshipMap2[scholarship.id] = scholarship.name_scholarship; // Сохраняем название стипендии по её id
                    });

                    // Обогащаем данные студентов, добавляя название стипендии
                    enrichedData = enrichedData.map(item => ({
                        ...item,
                        basic_scholarship: scholarshipMap2[item.basic_scholarship_id] || "Неизвестно", // Добавляем название стипендии
                    }));

                    // Получаем данные студентов
                    const studentResponse = await axios.get(`http://127.0.0.1:8000/student/`);
                    const studentData = studentResponse.data;

                    // Обогащаем данные, добавляя имя студента
                    enrichedData = enrichedData.map(item => {
                        const student = studentData.find(student => student.id === item.student_id);
                        return {
                            ...item,
                            student: student ? `${student.name} ${student.surname} ${student.patronymic}`.trim() : "Неизвестно",
                        };
                    });

                    // Сортируем по названию стипендии
                    if (sortField === 'basic_scholarship') {
                        enrichedData.sort((a, b) => {
                            const nameA = a.basic_scholarship ? a.basic_scholarship.toLowerCase() : '';
                            const nameB = b.basic_scholarship ? b.basic_scholarship.toLowerCase() : '';
                            if (sortOrder === 'asc') {
                                return nameA.localeCompare(nameB);
                            } else {
                                return nameB.localeCompare(nameA);
                            }
                        });
                    }

                    // Сортируем по имени студента, если это необходимо
                    if (sortField === 'student') {
                        enrichedData.sort((a, b) => {
                            const nameA = a.student ? a.student.toLowerCase() : '';
                            const nameB = b.student ? b.student.toLowerCase() : '';
                            if (sortOrder === 'asc') {
                                return nameA.localeCompare(nameB);
                            } else {
                                return nameB.localeCompare(nameA);
                            }
                        });
                    }
                break;

            default:
                break;
        }

        // Добавление поля с последовательным номером записи
        const numberedData = enrichedData.map((item, index) => ({
            key: (currentPage - 1) * recordsPerPage + index + 1, // Номер записи
            ...item,
        }));

        return numberedData; // Возвращаем данные с добавленным полем
    } catch (error) {
        message.error("Ошибка при загрузке данных: " + error.message);
        return null; // Возвращаем null в случае ошибки
    }
};

async function fetchScholarships() {
    const response = await axios.get(`http://127.0.0.1:8000/basic_scholarship/`);
    const scholarships = response.data;

    const scholarshipMap = {};
    scholarships.forEach(scholarship => {
        scholarshipMap[scholarship.id] = scholarship.name_scholarship;
    });

    return scholarshipMap;
}

export const getFiltersData = async (tableName, filters) => {
    let FiltersData;
    try {
        // Получение информации о фильтрах
        const filters_response = await axios.get(`http://127.0.0.1:8000/${tableName}/`, {
            params: {
                ...filters
            }
        });

        if (Array.isArray(filters_response.data)) {
            FiltersData = filters_response.data;
        } else {
            console.log(filters_response.data);
            message.error("Неверный формат данных: ожидается массив");
            return null;
        }

        // Обработка данных в зависимости от имени таблицы
        switch (tableName) {
            case 'university_coefficient':
                const scholarshipMap = await fetchScholarships(); // Получаем данные о стипендиях

                FiltersData = FiltersData.map(item => ({
                    ...item,
                    basic_scholarship: scholarshipMap[item.basic_scholarship_id] || "Неизвестно", // Обновляем поле стипендии
                }));
                break;

            case 'student':
                const university_groupResponse = await axios.get(`http://127.0.0.1:8000/university_group/`);
                const university_group = university_groupResponse.data;

                const groupMap = {};
                university_group.forEach(group => {
                    groupMap[group.id] = group.name_group;
                });

                FiltersData = FiltersData.map(item => ({
                    ...item,
                    group: groupMap[item.group_id] || "Неизвестно",
                }));
                break;

            case 'scholarship_history':
                const studentResponse = await axios.get(`http://127.0.0.1:8000/student/`);

                const students = studentResponse.data;
                const studentMap = {};
                        students.forEach(student => {
                            studentMap[student.id] = `${student.name} ${student.surname} ${student.patronymic}`; // Форматируем ФИО
                        });

                        FiltersData = FiltersData.map(item => ({
                            ...item,
                            student: studentMap[item.student_id] || "Неизвестно",
                        }));

                        const basic_scholarshipResponse2 = await axios.get(`http://127.0.0.1:8000/basic_scholarship/`);
                        const basic_scholarship2 = basic_scholarshipResponse2.data;

                        const scholarshipMap2 = {};
                        basic_scholarship2.forEach(scholarship => {
                            scholarshipMap2[scholarship.id] = scholarship.name_scholarship;
                        });

                        FiltersData = FiltersData.map(item => ({
                            ...item,
                            basic_scholarship: scholarshipMap2[item.basic_scholarship_id] || "Неизвестно",
                        }));

                        break;


            default:
                break;
        }

        return [FiltersData, FiltersData.length];
    } catch (error) {
        message.error("Ошибка при загрузке данных: " + error.message);
        return null;
    }
};



