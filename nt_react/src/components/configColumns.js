import { Input, Select } from 'antd';

const columnsConfig = {
    basic_scholarship: [
        {
            title: "Тип стипендии",
            dataIndex: "name_scholarship",
            key: "name_scholarship",
            required: true,
            description: "Допустимые типы стипендий: Социальная, Обычная, Повышенная",
            rules: [
                { required: true, message: 'Не введен тип стипендии!' },
                { type: 'enum', enum: ['Социальная', 'Обычная', 'Повышенная'], message: 'Допустимые типы стипендий: Социальная, Обычная, Повышенная' }
            ],
            component: Select,
            props: {
                options: [
                    { label: 'Социальная', value: 'Социальная' },
                    { label: 'Обычная', value: 'Обычная' },
                    { label: 'Повышенная', value: 'Повышенная' }
                ]
            }
        },
        {
            title: "Базовый размер стипендии",
            dataIndex: "basic_amount",
            key: "basic_amount",
            description: "Базовый размер стипендии - от 1000 до 10000",
            required: true,
            rules: [
                { required: true, message: 'Не введен базовый размер стипендии!' },
                { min: 1000, max: 10000, message: 'Базовый размер стипендии - от 1000 до 10000', transform: value => Number(value)}
            ],
            component: Input,
            props: { type : "number"}
        }
    ],
    university_coefficient: [
        {
            title: "Название ВУЗа",
            dataIndex: "name_university",
            key: "name_university",
            required: true,
            description: "Название ВУЗа - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введено название ВУЗа!' },
                { min: 2, max: 50, message: 'Название ВУЗа должно быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Коэффициент ВУЗа",
            dataIndex: "coefficient",
            key: "coefficient",
            required: true,
            description: "Коэффициент ВУЗа - от 1.0 до 2.0",
            rules: [
                { required: true, message: 'Не введен коэффициент ВУЗа!' },
                { min: 1.0, max: 2.0,  message: 'Коэффициент ВУЗа должен быть от 1.0 до 2.0', transform: value => Number(value) }
            ],
            component: Input,
            props: { type: 'number', step: '0.01' }
        },
        {
            title: "Тип стипендии",
            dataIndex: "basic_scholarship_id",
            key: "basic_scholarship",
            isForeignKey: true,
            description: "Выберите тип стипендии",
            required: true
        }
    ],
    university_group: [
        {
            title: "Название группы",
            dataIndex: "name_group",
            required: true,
            description: "Название группы - от 5 до 15 символов",
            rules: [
                { required: true, message: 'Не введено название группы!' },
                { min: 5, max: 15, message: 'Название группы должно быть от 5 до 15 символов' }
            ],
            component: Input,
            props: { maxLength: 15 }
        },
        {
            title: "Номер курса",
            dataIndex: "course",
            required: true,
            description: "Номер курса - от 1 до 6",
            rules: [
                { required: true, message: 'Не введен номер курса!' },
                { type: 'number', min: 1, max: 6, message: 'Номер курса должен быть от 1 до 6', transform: value => Number(value) }
            ],
            component: Input,
            props: { type: 'number', step: '1' }
        },
        {
            title: "Год поступления",
            dataIndex: "admission_year",
            required: true,
            description: "Год поступления - от 2018 до 2024",
            rules: [
                { required: true, message: 'Не введен год поступления!' },
                { type: 'number', min: 2018, max: 2024, message: 'Год поступления должен быть от 2018 до 2024', transform: value => Number(value) }
            ],
            component: Input,
            props: { type: 'number', step: '1' }
        },
        {
            title: "Название университета",
            dataIndex: "university_name",
            required: true,
            description: "Название ВУЗа - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введено название ВУЗа!' },
                { min: 2, max: 50, message: 'Название ВУЗа должно быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Имя куратора",
            dataIndex: "curator_name",
            required: true,
            description: "Имя куратора - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введено имя куратора!' },
                { min: 2, max: 50, message: 'Имя куратора должно быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Фамилия куратора",
            dataIndex: "curator_surname",
            required: true,
            description: "Фамилия куратора - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введена фамилия куратора!' },
                { min: 2, max: 50, message: 'Фамилия куратора должна быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Отчество куратора",
            dataIndex: "curator_patronymic",
            required: true,
            description: "Отчество куратора - от 5 до 50 символов",
            rules: [
                { required: true, message: 'Не введено отчество куратора!' },
                { min: 5, max: 50, message: 'Отчество куратора должно быть от 5 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },

    ],
    student: [
        {
            title: "Имя студента",
            dataIndex: "name",
            required: true,
            description: "Имя студента - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введено имя студента!' },
                { min: 2, max: 50, message: 'Имя студента должно быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Фамилия студента",
            dataIndex: "surname",
            required: true,
            description: "Фамилия студента - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введена фамилия студента!' },
                { min: 2, max: 50, message: 'Фамилия студента должна быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Отчество студента",
            dataIndex: "patronymic",
            required: true,
            description: "Отчество студента - от 2 до 50 символов",
            rules: [
                { required: true, message: 'Не введено отчество студента!' },
                { min: 2, max: 50, message: 'Отчество студента должно быть от 2 до 50 символов' }
            ],
            component: Input,
            props: { maxLength: 50 }
        },
        {
            title: "Группа студента",
            dataIndex: "group_id",
            key: "university_group",
            required: true,
            isForeignKey: true,
            description: "Выберите университетскую группу",
        },
        {
            title: "Адрес студента",
            dataIndex: "address",
            required: true,
            description: "Адрес студента - от 10 до 100 символов",
            rules: [
                { required: true, message: 'Не введен адрес студента!' },
                { min: 10, max: 100, message: 'Адрес студента должен быть от 10 до 100 символов' }
            ],
            component: Input,
            props: { maxLength: 100 }
        },
    ],
    scholarship_history: [
        {
            title: "Номер семестра",
            dataIndex: "semester",
            required: true,
            description: "Номер семестра - от 1 до 12",
            rules: [
                { required: true, message: 'Не введен номер семестра!' },
                { type: 'number', min: 1, max: 12, message: 'Номер семестра должен быть от 1 до 12', transform: value => Number(value)}
            ],
            component: Input,
            props: { type: 'number', step: '1' }
        },
        {
            title: "Тип стипендии",
            dataIndex: "basic_scholarship_id",
            key: "basic_scholarship",
            required: true,
            isForeignKey: true,
            description: "Выберите тип стипендии",
        },
        {
            title: "Студент, получающий стипендию",
            dataIndex: "student_id",
            key: "student",
            required: true,
            isForeignKey: true,
            description: "Выберите студента, которому будет назначаться стипендия",
        },
    ],
    user: [
        {
            title: "Имя",
            dataIndex: "user_name",
            required: true,
            rules: [
                { required: true, message: 'Не введено имя!' },
                { min: 2, max: 50, message: 'Имя должно быть от 2 до 50 символов!' }
            ],
            component: Input,
        },
        {
            title: "Фамилия",
            dataIndex: "user_surname",
            required: true,
            rules: [
                { required: true, message: 'Не введена фамилия!' },
                { min: 2, max: 50, message: 'Фамилия должна быть от 2 до 50 символов!' }
            ],
            component: Input,
        },
        {
            title: "Отчество",
            dataIndex: "user_patronymic",
            required: true,
            rules: [
                { required: true, message: 'Не введено отчество!' },
                { min: 5, max: 50, message: 'Отчество должно быть от 5 до 50 символов!' }
            ],
            component: Input,
        },
        {
            title: "Email",
            dataIndex: "email",
            required: true,
            rules: [
                { required: true, message: 'Не введён email!' },
                { type: 'email', message: 'Введите корректный email!' },
                { min: 5, max: 50, message: 'Email должен быть от 5 до 50 символов!' }
            ],
            component: Input,
        },
        {
            title: "Логин",
            dataIndex: "username",
            required: true,
            rules: [
                { required: true, message: 'Не введён логин!' },
                { min: 3, max: 50, message: 'Логин должен быть от 3 до 50 символов!' }
            ],
            component: Input,
        },
        {
            title: "Пароль",
            dataIndex: "password",
            required: true,
            rules: [
                { required: true, message: 'Не введён пароль!' },
                { min: 3, max: 50, message: 'Пароль должен быть от 3 до 50 символов!' }
            ],
            component: Input.Password,
        },
        {
            title: "Параметры пагинации",
            dataIndex: "settings_pagination",
            required: true,
            rules: [
                { required: true, message: 'Не введены параметры пагинации!' },
                { min: 1, max: 50, message: 'Параметры пагинации должны быть больше или равны 1!', transform: value => Number(value)}
            ],
            component: Input,
            props: { type: "number" },
        },
    ]
};

export default columnsConfig;
