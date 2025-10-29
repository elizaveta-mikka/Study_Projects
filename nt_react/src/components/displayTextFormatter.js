export const formatDisplayText = (tableName, record, dataIndex) => {
    switch (tableName) {
        case 'university_coefficient':
            return `Тип стипендии - ${record.name_scholarship}; Базовый размер стипендии - ${record.basic_amount}`;
        case 'student':
            return `Название группы -${record.name_group}; Курс - ${record.course}; Год поступления - ${record.admission_year}; 
            ВУЗ - ${record.university_name}; ФИО куратора - ${record.curator_surname} ${record.curator_name} ${record.curator_patronymic}`;
        case 'scholarship_history':
            if (dataIndex === 'basic_scholarship_id') {
                return `Тип стипендии - ${record.name_scholarship}; Базовый размер стипендии - ${record.basic_amount}`;
            }
            if (dataIndex === 'student_id') {
                return `ФИО студента - ${record.surname} ${record.name} ${record.patronymic}`;
            }
            break;
        default:
            return 0;
    }
};