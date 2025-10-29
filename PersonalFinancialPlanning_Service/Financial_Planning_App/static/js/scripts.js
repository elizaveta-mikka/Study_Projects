const errorCallback = (message) => {
    alert(message);
};


const successCallback = (responseData) => {
    console.log('Изменения успешно внесены:', responseData);
    window.location.reload();
};



// Загрузка шаблона новой строки (БЮДЖЕТ)
function NewRowBudget(linkThis, entity, budget_id, category_type) {
    return fetch(`/new_row_budget/${category_type}/${budget_id}/`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Ошибка при загрузке шаблона строки: ' + response.statusText);
            }
            return response.text();
        })
        .then(template => {
            const currentRow = linkThis.closest('tr');
            const tableBody = document.querySelector('tbody');
            const newRow = document.createElement('tr');
            newRow.innerHTML = template;
            if (currentRow) {
                tableBody.insertBefore(newRow, currentRow.nextSibling);
            }

            const editableCells = newRow.querySelectorAll('.category-select, #plan_amount');
            let category_id;
            let plan_amount;

             editableCells.forEach(cell => {
                cell.addEventListener('blur', function() {
                    const entity = linkThis.getAttribute('data-entity');
                    if (cell.classList.contains('category-select')) {
                        category_id = cell.value;
                    } else if (cell.id === 'plan_amount') {
                        plan_amount = cell.innerText;
                    }
                    const url = `/create/${entity}/${budget_id}/`;

                    const data = { category_type: category_type, category_id: category_id, plan_amount: plan_amount };

                    return saveDataToServer(url, data)
                        .then(result => {
                            console.log('Результат сохранения:', result);
                        })
                        .catch(error => {
                            console.error('Ошибка при сохранении данных:', error);
                        });
                });
            });

        })
        .catch(error => {
            console.error(error);
        });
}


// Загрузка шаблона новой строки (ПОДКАТЕГОРИЯ)
function NewRowCategories(linkThis, entity, category_id) {
    return fetch(`/new_row_categories/${category_id}/`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Ошибка при загрузке шаблона строки: ' + response.statusText);
            }
            return response.text();
        })

        .then(template => {

            const currentRow = linkThis.closest('tr');
            const table = currentRow.closest('table')
            const tableBody = table.querySelector('tbody');
            const newRow = document.createElement('tr');
            newRow.innerHTML = template;
            if (currentRow) {
                tableBody.insertBefore(newRow, currentRow.nextSibling);
            }

            const editableCell = newRow.querySelectorAll('#subcategory');
            let name_subcategory;

            // Обработчик события blur для editable
             editableCell.forEach(cell => {
                cell.addEventListener('blur', function() {
                    if (cell.id === 'subcategory') {
                        name_subcategory = cell.innerText;
                    }
                    const url = `/create/${entity}/${category_id}/`;
                    const data = { subcategory: name_subcategory };

                    return saveDataToServer(url, data)
                        .then(result => {
                            console.log('Результат сохранения:', result);
                        })
                        .catch(error => {
                            console.error('Ошибка при сохранении данных:', error);
                        });
                });
            });
        })
        .catch(error => {
            console.error(error);
        });
}


// Загрузка шаблона новой строки (ДОСТИЖЕНИЕ ФИНАНСОВОЙ ЦЕЛИ)
function NewRowAchievingFinGoal(linkThis, entity, record_id) {
    return fetch(`/new_row_achieving_fin_goal/${record_id}/`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Ошибка при загрузке шаблона строки: ' + response.statusText);
            }
            return response.text();
        })

        .then(template => {
            const currentRow = linkThis.closest('tr');
            const table = currentRow.closest('table')
            const tableBody = table.querySelector('tbody');
            const newRow = document.createElement('tr');
            newRow.innerHTML = template;
            if (currentRow) {
                tableBody.insertBefore(newRow, currentRow.nextSibling);
            }

            const editableCell = newRow.querySelectorAll('#achieving_fin_goal');
            let amount_achieving_fin_goal;

            // Обработчик события blur для editable
             editableCell.forEach(cell => {
                cell.addEventListener('blur', function() {
                    if (cell.id === 'achieving_fin_goal') {
                        amount_achieving_fin_goal = cell.innerText;
                    }
                    const url = `/create/${entity}/${record_id}/`;
                    const data = { amount: amount_achieving_fin_goal };

                    return saveDataToServer(url, data)
                        .then(result => {
                            console.log('Результат сохранения:', result);
                        })
                        .catch(error => {
                            console.error('Ошибка при сохранении данных:', error);
                        });
                });
            });
        })
        .catch(error => {
            console.error(error);
        });
}


// Отправка данных на сервер
async function saveDataToServer(url, data) {
    try {
        // Извлечение csrf-токена из куки
        const csrfToken = document.cookie.split('; ').find(row => row.startsWith('csrftoken=')).split('=')[1];

        // Отправка POST-запроса на указанный URL
        // Данные отправляются в формате JSON
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data),
        });

        // Тело ответа сервера преобразуется в объект JS
        const responseData = await response.json();

        if (responseData.status === 'success') {
            successCallback(responseData);
        } else {
            errorCallback(responseData.message);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}


// Диалоговое окно для подтверждения удаления
function confirmDelete(entity, record_id) {

    switch (entity) {
        case 'accounts':
            title = "Вы уверены, что хотите удалить денежный счет?";
            text = "Этот счет будет удален навсегда!";
            break;
        case 'categories':
            title = "Вы уверены, что хотите удалить категорию?";
            text = "Эта категория будет удалена навсегда!";
            break;
        case 'budget':
            title = "Вы уверены, что хотите удалить сводку план-факт?";
            text = "Эта сводка будет удалена навсегда!";
            break;
        case 'financial_goals':
            title = "Вы уверены, что хотите удалить финансовую цель?";
            text = "Эта финансовая цель будет удалена навсегда!";
            break;
        case 'achieving_financial_goals':
            title = "Вы уверены, что хотите удалить внесенную сумму?";
            text = "Эта сумма будет удалена навсегда!";
            break;
        case 'series_operations':
            title = "Вы уверены, что хотите удалить серию операций?";
            text = "Эта серия будет удалена навсегда!";
            break;
        case 'operations':
            title = "Вы уверены, что хотите удалить операцию?";
            text = "Эта операция будет удалена навсегда!";
            break;
        case 'users':
            title = "Вы уверены, что хотите удалить текущий профиль?";
            text = "Этот профиль будет удален навсегда!";
            break;
        default:
            title = "Вы уверены?";
            text = "Эта запись будет удалена навсегда!";
    }

    Swal.fire({
        title: title,
        text: text,
        icon: "warning",
        showCancelButton: true,
        confirmButtonText: 'Удалить',
        cancelButtonText: 'Отмена',
        dangerMode: true,
    }).then((result) => {
        if (result.isConfirmed) {
            window.location.href = `/delete/${entity}/${record_id}/`; // Перенаправление на URL удаления
        }
    });
}


// Инициализация модальных окон
function initializeModal() {
    $(document).ready(function() {

        $('button[data-toggle="modal"][data-action="create"], a[data-toggle="modal"][data-action="create"]').
        on('click', function() {
            const entity = $(this).data('entity');
            const foreign_id = $(this).data('foreign-id');

            const url = `/create/${entity}/` + (foreign_id ? `${foreign_id}/` : '');

            $("#createModal").load(url, function() {
                $("#createModal").modal('show');
                initializeFormToggle();
            });
        });

        $('button[data-toggle="modal"][data-action="edit"], a[data-toggle="modal"][data-action="edit"]').
        on('click', function() {
            const entity = $(this).data('entity');
            const recordId = $(this).data('id');

            const url = `/edit/${entity}/${recordId}/`;

            $("#editModal").load(url, function() {
                $("#editModal").modal('show');
                initializeFormToggle();
            });
        });

        $('td[data-toggle="modal"][data-action="view"]').
            on('click', function() {
            const year = $(this).data('year');
            const month = $(this).data('month');
            const day = $(this).data('day');

            const url = `/view_operations/${year}/${month}/${day}/`;

            $("#viewModal").load(url, function() {
                $("#viewModal").modal('show');
            });
        });
    });
}


// Инициализация следующих опциональных полей: category_field и outgoing_account_field
function initTypeCategoryFields() {
    const typeField = document.getElementById('type_field');
    const categoryField = document.getElementById('category_field');
    const incomingAccountField = document.getElementById('incoming_account_field');
    const outgoingAccountField= document.getElementById('outgoing_account_field')

    if (!typeField || !categoryField || !incomingAccountField) {
        console.log("Не найдены поля для типа и категории/входящего счета!");
        return;
    }

    function toggleFields() {
        const selectedType = typeField.value;

        if (selectedType === '1' || selectedType === '2') {
            categoryField.parentElement.style.display = '';
            incomingAccountField.parentElement.style.display = 'none';
            categoryField.required = true;
            incomingAccountField.required = false;
            if (selectedType === '1') {
                filterCategories(1);
            } else {
                filterCategories(2);
            }
        } else if (selectedType === '3') {
            categoryField.parentElement.style.display = 'none';
            incomingAccountField.parentElement.style.display = '';
            categoryField.required = false;
            incomingAccountField.required = true;
            filterIncomingAccount()
        } else {
            categoryField.parentElement.style.display = 'none';
            incomingAccountField.parentElement.style.display = 'none';
            categoryField.required = false;
            incomingAccountField.required = false;
        }
    }

    function filterCategories(type) {
        const categories = categoryField.options;
        for (let i = 0; i < categories.length; i++) {
            const categoryType = categories[i].getAttribute('data-type');
            categories[i].style.display = (categoryType === String(type)) ? '' : 'none';
        }
    }

    function filterIncomingAccount() {
        // Счет, с которого свершается перевод не доступен, для как входящий счет для перевода
        const selectedOutgoingAccount = outgoingAccountField.value;
        const incoming_account = incomingAccountField.options;

        for (let i = 0; i < incoming_account.length; i++) {
            const option = incoming_account[i];
            if (option.value === selectedOutgoingAccount) {
                option.style.display = 'none';
            } else {
                option.style.display = '';
            }
        }
    }

    toggleFields();

    typeField.addEventListener('change', toggleFields);
    outgoingAccountField.addEventListener('change', toggleFields)
}


// Инициализация следующих опциональных полей: date_field, time_field, completion_field
function initDateTimeFields() {
    const startDateField = document.getElementById('start_date_field');
    const endDateField = document.getElementById('end_date_field');
    const dateField = document.getElementById('date_field');
    const timeField = document.getElementById('time_field');
    const completionField = document.getElementById('completion_field');

    if (!completionField) {
        console.log("Не найдены поля completion!");
        return;
    }

    if ((!dateField || !timeField) && !endDateField) {
        console.log("Не найдены поля даты и времени, или end_date_field!");
        return;
    }

    function updateEndDateMin() {
        if (startDateField && !startDateField.value) {
            endDateField.min = '';
            return;
        }

        if (startDateField) {
            const startDate = new Date(startDateField.value);
            startDate.setDate(startDate.getDate() + 1);
            const startDateStr = startDate.toISOString().split('T')[0];
            endDateField.min = startDateStr;

            if (endDateField.value) {
                const endDate = new Date(endDateField.value);
                if (endDate < startDate) {
                    endDateField.value = startDateStr;
                }
            }
        }
    }

    function toggleFields2() {
        if (dateField && timeField) {
            const selectedDate = dateField.value;
            const selectedTime = timeField.value;

            if (!selectedDate || !selectedTime) {
                completionField.parentElement.style.display = 'none';
                return;
            }

            const selectedDateTime = new Date(`${selectedDate}T${selectedTime}`);
            const currentDateTime = new Date();

            if (selectedDateTime > currentDateTime) {
                completionField.parentElement.style.display = '';
                completionField.required = true;
            } else {
                completionField.parentElement.style.display = 'none';
                completionField.required = false;
            }
        }

        if (endDateField) {
            const selectedEndDate = endDateField.value;

            if (!selectedEndDate) {
                completionField.parentElement.style.display = '';
                completionField.required = true;
                return;
            }

            const today = new Date();
            today.setHours(0, 0, 0, 0);

            const endDate = new Date(selectedEndDate);
            endDate.setHours(0, 0, 0, 0);

            if (endDate){

                if (endDate >= today) {
                    completionField.parentElement.style.display = '';
                    completionField.required = true;
                } else {
                    completionField.parentElement.style.display = 'none';
                    completionField.required = false;
                }
            }
        }
    }

    // Инициализация при загрузке
    updateEndDateMin();
    toggleFields2(); // Переносим этот вызов ниже, чтобы убедиться, что все поля инициализированы

    // Подписываемся на события изменения соответствующих полей
    if (startDateField) {
        startDateField.addEventListener('input', updateEndDateMin);
    }
    if (dateField && timeField) {
        dateField.addEventListener('change', toggleFields2);
        timeField.addEventListener('change', toggleFields2);
    }
    if (endDateField) {
        endDateField.addEventListener('change', toggleFields2);
    }
}


// Инициализация следующих опциональных полей: periodicity_type_field, weekly_pattern, monthly_pattern
function initPeriodicityFields() {
    const periodicityTypeField = document.getElementById('periodicity_type_field');
    const weeklyPattern = document.getElementById('weekly_pattern');
    const monthlyPattern = document.getElementById('monthly_pattern');

    if (!periodicityTypeField || !weeklyPattern || !monthlyPattern) {
        console.log("Не найдены поля для периодичности!");
        return;
    }

    function toggleFields3() {
        const selectedPeriodicity = periodicityTypeField.value;

        if (selectedPeriodicity === '2') {
            weeklyPattern.parentElement.style.display = '';
            monthlyPattern.parentElement.style.display = 'none';
            weeklyPattern.required = true;
            monthlyPattern.required = false;
        } else if (selectedPeriodicity === '3') {
            weeklyPattern.parentElement.style.display = 'none';
            monthlyPattern.parentElement.style.display = '';
            weeklyPattern.required = false;
            monthlyPattern.required = true;
        } else {
            weeklyPattern.parentElement.style.display = 'none';
            monthlyPattern.parentElement.style.display = 'none';
            weeklyPattern.required = false;
            monthlyPattern.required = false;
        }
    }

    toggleFields3();

    // Вызов функции toggleFields3 при изменении периодичности
    periodicityTypeField.addEventListener('change', toggleFields3);
}


// Инициализация опциональных полей формы
function initializeFormToggle() {
    initTypeCategoryFields();
    initDateTimeFields();
    initPeriodicityFields();
}

// Запуск инициализации после загрузки DOM
document.addEventListener('DOMContentLoaded', () => {
    initializeFormToggle();

    // Если используете jQuery и Bootstrap модальные окна
    $('#createModal').on('shown.bs.modal', initializeFormToggle);
    $('#editModal').on('shown.bs.modal', initializeFormToggle);
});

initializeModal();


// Добавление новой суммы в пользу финансовой цели
document.addEventListener('DOMContentLoaded', function() {
    const createAchievingLinks = document.querySelectorAll('.create_achieving_fin_goal');

    createAchievingLinks.forEach(link => {
        link.addEventListener('click', function(event) {
            const entity = this.getAttribute('data-entity');
            const record_id = this.getAttribute('data-id');

            // Предотвращение перехода по ссылке
            event.preventDefault();

            NewRowAchievingFinGoal(this, entity, record_id)
                .then(result => {
                    console.log('Результат сохранения: ', result);
                })
                .catch(error => {
                    console.error('Ошибка при сохранении данных:', error);
                });
        });
    });
});


// Обновление значения внесенной суммы в пользу финансовой цели
document.addEventListener('DOMContentLoaded', function () {
    const editfields = document.querySelectorAll('#achieving_fin_goal_amount');

    editfields.forEach(field => {
        const record_id = field.getAttribute('data-id');
        const entity = 'achieving_financial_goals';
        let amount;
        let url;
        let data;
        let new_amount;
        field.addEventListener('blur', function (event) {
            new_amount = this.innerText;
            url = `/edit/${entity}/${record_id}/`;
            data = {'amount': new_amount};
            saveDataToServer(url, data)
                .then(result => {
                    console.log('Успешно изменено название категории.')
                })
                .catch(error => {
                    console.error('Ошибка: ', error)
                })
        })
    })

});


// Добавление новой подкатегории
document.addEventListener('DOMContentLoaded', function() {
    const createSubcategoryLinks = document.querySelectorAll('.create_subcategory');

    createSubcategoryLinks.forEach(link => {
        link.addEventListener('click', function(event) {
            console.log('Вход');
            const entity = this.getAttribute('data-entity');
            const category_id = this.getAttribute('data-category');

            // Предотвращение перехода по ссылке
            event.preventDefault();

            NewRowCategories(this, entity, category_id)
                .then(result => {
                    console.log('Результат сохранения: ', result);
                })
                .catch(error => {
                    console.error('Ошибка при сохранении данных:', error);
                });
        });
    });
});


// Обновление названия категории или подкатегории
document.addEventListener('DOMContentLoaded', function () {
    const editfields = document.querySelectorAll('#name_category');

    editfields.forEach(field => {
        const category_id = field.getAttribute('data-category');
        const entity = 'categories';
        let new_name_category;
        let url;
        let data;
        field.addEventListener('blur', function (event) {
            new_name_category = this.innerText;
            url = `/edit/${entity}/${category_id}/`;
            data = {'name_category': new_name_category};
            saveDataToServer(url, data)
                .then(result => {
                    console.log('Успешно изменено название категории.')
                })
                .catch(error => {
                    console.error('Ошибка: ', error)
                })
        })
    })

});


// Добавление нового плана в бюджете
document.addEventListener('DOMContentLoaded', function() {
    const createPlanLinks = document.querySelectorAll('.create_plan');

    createPlanLinks.forEach(link => {
        link.addEventListener('click', function(event) {

            // Получение значений: тип категории плана и изменяемая сущность
            const category_type = parseInt(this.getAttribute('data-type'));
            const entity = this.getAttribute('data-entity');
            const budget_id = this.getAttribute('data-budget')
            // Предотвращение перехода по ссылке
            event.preventDefault();

            NewRowBudget(this, entity, budget_id, category_type)
                .then(result => {
                    console.log('Результат сохранения: ', result)
                })
                .catch(error => {
                    console.error('Ошибка при сохранении данных:', error);
                });
        });
    });
});


// Изменение категории в сводки план-факт в бюджете
document.addEventListener('DOMContentLoaded', function() {
    const categoryDisplays = document.querySelectorAll('.category-display');

    categoryDisplays.forEach(display => {
        display.addEventListener('click', function () {
            // При клике на название категории появляется выпадающий список категорий
            const container = this.parentNode;
            const displaySpan = this;
            const selectLabel = container.querySelector('.category-select-label');
            displaySpan.style.display = 'none';
            selectLabel.style.display = 'inline-block';

            const selectElement = selectLabel.querySelector('select');

            selectElement.addEventListener('change', function () {
                const category_id = this.value;
                const plan_id = this.closest('tr').querySelector('.editable').dataset.plan;
                const entity = this.closest('tr').querySelector('.editable').dataset.entity;

                const url = `/edit/${entity}/${plan_id}/`;
                const data = {category: category_id};

                // Вызов общей функции для сохранения данных
                saveDataToServer(url, data)
                    .then(result => {
                        console.log('Успешно изменено название категории.')
                    })
                    .catch(error => {
                        console.error('Ошибка: ', error)
                    })
            });
        });
    });
});


// Изменение планируемой суммы в сводки план-факт в бюджете
document.addEventListener('DOMContentLoaded', function() {
    const editableCells = document.querySelectorAll('.editable');

    editableCells.forEach(cell => {
        cell.addEventListener('blur', function() {
            const planId = this.getAttribute('data-plan');
            const entity = this.getAttribute('data-entity');

            const newValue = this.innerText;
            const url = `/edit/${entity}/${planId}/`;
            const data = { id: planId, plan_amount: newValue };

            // Вызов общей функции для сохранения данных
            saveDataToServer(url, data)
                .then(result => {
                    console.log('Успешно изменено название категории.')
                })
                .catch(error => {
                    console.error('Ошибка: ', error)
                })
        });
    });
});


// Настройка мобильного главного окна
document.addEventListener('DOMContentLoaded', function() {
    const menuToggle = document.getElementById('menu-toggle');
    const menuList = document.getElementById('menu-list');

    if (menuToggle && menuList) {
        menuToggle.addEventListener('click', function(event) {
            event.preventDefault();
            menuList.classList.toggle('show');
        });

        document.addEventListener('click', function(event) {
            const target = event.target;
            // Если меню открыто и происходит клик куда-то кроме меню - меню закрывается
            if (menuList.classList.contains('show') && !menuList.contains(target) && !menuToggle.contains(target)) {
                menuList.classList.remove('show');
            }
        });
    }
});


// Переключение между журналом операций и журналом серий операций
function switchTable(tableNumber) {
    const pageSize = document.getElementById('page_size').value || 10;
    window.location.href = `${window.location.pathname}?table=${tableNumber}&page_size=${pageSize}&page=1`;
}

/*
// Клиентская валидация дат начала и окончания серии операций
document.addEventListener('DOMContentLoaded', function() {
    const startDateField = document.getElementById('start_date_field');
    const endDateField = document.getElementById('end_date_field');

    function updateEndDateMin() {
        // Если дата начала не обозначена, для даты окончания доступна любое значение
        if (!startDateField.value) {
            endDateField.min = '';
            return;
        }

        const startDate = new Date(startDateField.value);
        const startDateStr = startDate.toISOString().split('T')[0];
        endDateField.min = startDateStr;

        if (endDateField.value) {
            const endDate = new Date(endDateField.value);
            // Если дата начала стоит позже даты окончания, дата окончания переставляется на дату начала
            if (endDate < startDate) {
                endDateField.value = startDateStr;
            }
        }
    }

    // Обновление дат начала и окончания серии
    updateEndDateMin();

    // updateEndDateMin вновь отрабатывает при изменении даты начала
    startDateField.addEventListener('change', updateEndDateMin);
});*/


// Отображение и скрытие списка сумм финансовой цели
document.addEventListener('DOMContentLoaded', function() {
    // Кнопки класса toggle-list отвечающие за отображение/скрытие списка
    document.querySelectorAll('.toggle-list').forEach(function(button) {
        button.addEventListener('click', function(event) {
            event.preventDefault();

            const goalId = this.getAttribute('data-id');
            const listRows = document.querySelectorAll(`.list_achieving_fin_goal[data-id="${goalId}"]`);
            const createIcon = this.parentElement.querySelector('.create_achieving_fin_goal');
            const notification = document.querySelector(`.notification[data-id="${goalId}"]`);

            // Текущее состояние списка (виден или скрыт)
            const isVisible = listRows[0] && window.getComputedStyle(listRows[0]).display === 'table-row';

            // Изменение состояния списка
            listRows.forEach(function(listRow) {
                listRow.style.display = isVisible ? 'none' : 'table-row';
            });

            // Переключение состояния иконки создания суммы
            if (createIcon) {
                createIcon.style.display = isVisible ? 'none' : 'inline';
            }

            // Проверка, если суммы внесенные в пользу финансовой цели
            const hasRows = Array.from(listRows).some(row => window.getComputedStyle(row).display !== 'none');

            // Переключение состояния сообщения о пустоте списка
            if (notification) {
                // Если список пуст и виден, показывается сообщение
                notification.style.display = hasRows ? 'none' : 'table-row';
            }
        });
    });
});


// Скрытие сообщений
document.addEventListener('DOMContentLoaded', function() {
    // Получение сообщений
    const messages = document.querySelectorAll('#messages li');

    messages.forEach((message, index) => {
        // Для каждого сообщения устанавливается таймер
        // Выполнение функции после задержки в 5 секунд
        setTimeout(() => {
            // Сообщение скрывается и удаляется из DOM через 1 сек
            message.style.opacity = 0;
            setTimeout(() => {
                message.remove();
            }, 1000);
        }, 5000 * (index + 1)); // Увеличиваем время для каждого сообщения
    });
});
