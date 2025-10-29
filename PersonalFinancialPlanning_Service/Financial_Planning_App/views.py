import json
from datetime import datetime, time
import calendar as cal

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import *
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.http import HttpResponseNotFound, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from Financial_Planning_App import forms

days_of_week = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
accounts_fields = ['Имя счета', 'Баланс', 'Тип', 'Комментарии', '', '']
operations_headers = ['Сумма', 'Дата', 'Время', 'Счет', 'Тип операции', 'Категория', 'Счет для перевода',
                      'Статус выполнения', '', '']
series_operations_headers = ['Дата начала', 'Дата окончания', 'Время', 'Периодичность', 'Сумма', 'Тип операций',
                             'Категория/Счет для перевода', 'Счет', '', '']
budget_fields = ['', '', '', 'Фактическая сумма', 'Планируемая сумма', 'Разница', '']
financial_goals_headers = ['Цель', 'Необходимая сумма', 'Имеющаяся сумма', 'Срок цели', 'Комментарии']
months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь',
          'Ноябрь', 'Декабрь']

model_classes = {
    'accounts': Accounts,
    'categories': Categories,
    'operations': Operations,
    'budget': BudgetPlanning,
    'financial_goals': FinancialGoals,
    'series_operations': SeriesOperations,
    'achieving_financial_goals': FinancialGoalsAchieving,
    'user_data': Profiles,
    'password': Profiles
}
form_classes = {
    'accounts': forms.AccountsForm,
    'categories': forms.CategoriesForm,
    'operations': forms.OperationsForm,
    'series_operations': forms.SeriesOperationsForm,
    'financial_goals': forms.FinancialGoalsForm,
    'user_data': forms.UpdateUserForm,
    'password': forms.ChangePasswordForm
}
titles_create_modal = {
    'accounts': 'Создание нового счета',
    'categories': 'Создание новой категории',
    'operations': 'Создание новой операции',
    'series_operations': 'Создание новой серии операций',
    'financial_goals': 'Создание новой финансовой цели'
}
titles_edit_modal = {
    'accounts': 'Изменение существующего счета',
    'operations': 'Изменение существующей операции',
    'series_operations': 'Изменение существующей серии операций',
    'financial_goals': 'Изменение существующей финансовой цели'
}
redirect_map = {
    'subcategories': 'categories',
    'series_operations': 'operations',
}
using_form_create = ['accounts', 'operations', 'categories', 'series_operations', 'financial_goals']
using_form_edit = ['accounts', 'operations', 'series_operations', 'financial_goals', 'user_data', 'password']

default_num_pages = 10


# Изменение статуса операций
def change_of_status_completed(user_operations, current_date, current_time):
    for operation in user_operations:
        if operation.date_operation:
            if not operation.is_completed:
                if operation.date_operation < current_date:
                    operation.is_completed = True
                    operation.save()
                elif operation.date_operation == current_date:
                    if operation.time_operation <= current_time:
                        operation.is_completed = True
                        operation.save()


# Обновление операций
def update_operation_states(request):
    # Получение всех планируемых операций
    user_operations = Operations.objects.filter(operation_holder=request.user, is_completed=False)
    # Получение серий операций пользователя
    user_series_operations = SeriesOperations.objects.filter(series_operations_holder=request.user)

    # Локальный часовой пояс
    local_tz = timezone.get_current_timezone()

    # Текущее время и дата
    now = timezone.now()

    # Преобразование текущего времени и даты в локальный часовой пояс
    now_local = now.astimezone(local_tz)

    current_date = now_local.date()
    current_time = now_local.time()

    # Выполнение операций вне серии
    change_of_status_completed(user_operations, current_date, current_time)

    # Выполнение запланированных операций в серии
    for series in user_series_operations:
        # Получение связанных с серией операций
        user_operations = Operations.objects.filter(ID_series_operations=series.pk). \
            exclude(id=series.ID_basic_operation_id)
        # Выполнение запланированных операций в серии
        change_of_status_completed(user_operations, current_date, current_time)


# Сортировка категорий
def sorted_categories(request, working_categories):  # working_categories - какие категории необходимо отсортировать
    # Родительские категории из working_categories
    user_categories = working_categories.filter(category_holder=request.user, parent_category=None).order_by('id')
    user_sorted_categories = []
    # Порядок - главная категория, ее подкатегории, следующая главная категория, ее подкатегории и т.д.
    for category in user_categories:
        user_sorted_categories.append(category)
        user_sorted_categories.extend(working_categories.filter(parent_category=category.id))
    return user_sorted_categories


# Доступные категории для сводок в бюджете
def available_categories(request, budget_id, category_type):
    # Получение всех категорий пользователя
    user_plans_categories_all = Categories.objects.filter(category_holder=request.user)
    # Получение уже существующих сводок бюджета, для которых определены категории
    user_plans_categories = BudgetPlanning.objects.filter(budget=budget_id).exclude(category=None)

    for i, plan in enumerate(user_plans_categories):
        # У каждой сводки определяется категория
        plan_category = Categories.objects.get(id=plan.category_id)

        if not plan_category.parent_category:  # Если категория - родительская
            subcategories_total = user_plans_categories_all.filter(parent_category=plan_category)
            subcategory_ids = subcategories_total.values_list('id', flat=True)
            # Количество сводок, относящихся к дочерним категориям plan_category
            count_subcategories_budget = user_plans_categories.filter(category__in=subcategory_ids).count()
            # Если количество дочерних категорий plan_category больше сводок, относящихся к этим категориям,
            # родительская категория удаляется
            if len(subcategory_ids) > count_subcategories_budget:
                user_plans_categories = user_plans_categories.exclude(id=plan.id)

    # Список категорий, которые не нужно выводить (сводки для этих категорий уже есть)
    excluded_categories = user_plans_categories.values_list('category_id', flat=True).distinct()
    # Отбор только тех категорий, для которых не определен план
    user_available_categories = Categories.objects.filter(category_holder=request.user, type=category_type). \
        exclude(id__in=excluded_categories).order_by('id')

    return user_available_categories


# Определение предыдущего месяца
def get_prev_month_year(month, year):
    if month == 1:
        return 12, year - 1
    else:
        return month - 1, year


# Определение следующего месяца
def get_next_month_year(month, year):
    if month == 12:
        return 1, year + 1
    else:
        return month + 1, year


# Получение адреса URL для сущности
def get_url_pattern(entity):
    if entity in redirect_map:
        return str(redirect_map.get(entity))
    else:
        return str(entity)


# Конвертировать дату и время в локальные дату и время
def convert_to_local_datetime(date_value, local_tz, time_value=time(12, 0)):
    if date_value and time_value:
        combined_datetime = datetime.combine(date_value, time_value)  # Объединение даты и времени
        local_datetime = combined_datetime.astimezone(local_tz)  # Дата и время преобразуются в локальные

        return local_datetime.strftime("%Y-%m-%d"), local_datetime.strftime("%H:%M")
    return None, None


# Страница - Операции
def operations(request):  # request - вся текущая информация о запросе
    update_operation_states(request)  # Обновление состояний операций и серий операций

    page_size = int(request.GET.get('page_size', default_num_pages))
    current_table = request.GET.get('table', '1')

    if current_table == '1':  # Если текущая таблица - Операции
        user_records = Operations.objects.filter(operation_holder=request.user).exclude(date_operation=None)
        records_headers = operations_headers
    else:  # Если текущая таблица - Серии операций
        user_records = SeriesOperations.objects.filter(series_operations_holder=request.user)
        records_headers = series_operations_headers

    paginator = Paginator(user_records, page_size)

    page_number = request.GET.get('page', '1')

    try:
        records_page = paginator.page(page_number)
    except PageNotAnInteger:
        records_page = paginator.page(1)
    except EmptyPage:
        records_page = paginator.page(paginator.num_pages)

    context = {
        'title': 'Журнал операций и серий операций',
        'records': records_page,
        'num_records': user_records.count(),
        'headers': records_headers,
        'page_size': page_size,
        'current_table': current_table
    }
    return render(request, 'operations.html', context=context)


# Страница - Счета
def accounts(request):
    update_operation_states(request)   # Обновление состояний операций и серий операций
    user_accounts = Accounts.objects.filter(account_holder=request.user).order_by('id').reverse()
    num_user_accounts = user_accounts.count()

    page_size = int(request.GET.get('page_size', default_num_pages))

    paginator = Paginator(user_accounts, page_size)

    page = request.GET.get('page', '1')

    try:
        accounts_page = paginator.page(page)
    except PageNotAnInteger:
        accounts_page = paginator.page(1)
    except EmptyPage:
        accounts_page = paginator.page(paginator.num_pages)

    context = {
        'title': 'Доступные счета',
        'accounts': accounts_page,
        'num_accounts': num_user_accounts,
        'headers': accounts_fields,
        'paginator': paginator,
        'page_size': page_size,
    }
    return render(request, 'accounts.html', context=context)


# Страница - Категории
def categories(request):
    # Получение расходных и доходных категорий пользователя
    expense_categories = Categories.objects.filter(category_holder=request.user, type=2)
    income_categories = Categories.objects.filter(category_holder=request.user, type=1)
    # Сортировка полученных категорий
    user_expense_categories = sorted_categories(request, expense_categories)
    user_income_categories = sorted_categories(request, income_categories)

    context = {
        'title': 'Категории',
        'categories': {
            'expense': user_expense_categories,
            'income': user_income_categories
        }
    }
    return render(request, 'categories.html', context=context)


# Страница - Планирование бюджета
def budget(request, month=None, year=None):
    update_operation_states(request)   # Обновление состояний операций и серий операций
    # Если не переданы месяц и год, берется текущие месяц и год
    if not month and not year:
        today = timezone.now()
        year = today.year
        month = today.month
    else:
        year = int(year)
        month = int(month)

    # Поиск бюджета пользователя на выбранный месяц и год, если не удалось найти, бюджет создается
    user_budget, created = Budget.objects.get_or_create(
        month=month,
        year=year,
        budget_holder=request.user
    )

    # Суммарные сводки план-факт на доходы, расходы и все суммы
    income_plans = BudgetPlanning.objects.filter(budget=user_budget.id, type=1, category=None)
    expense_plans = BudgetPlanning.objects.filter(budget=user_budget.id, type=2, category=None)
    user_final_plan = BudgetPlanning.objects.filter(budget=user_budget.id, type=0)

    # Список сводок для доходов и расходов по категориям
    user_income_plans = []
    user_expense_plans = []

    plans = {
        1: income_plans,
        2: expense_plans
    }

    user_plans = {
        1: user_income_plans,
        2: user_expense_plans
    }

    for plan_type in plans:
        user_plan = user_plans[plan_type]
        for plan in plans[plan_type]:
            # В список планов типа plan_type добавляется сначала суммарная сводка
            user_plan.append(plan)
            # Получение сводок для родительских категорий
            plan_parent_categories = BudgetPlanning.objects.filter(budget=user_budget.id, type=plan_type,
                                                                category__parent_category=None).exclude(category=None)
            for plan_parent_category in plan_parent_categories:
                # Добавление в список сводки для родительской категории, а после имеющиеся сводки для дочерних
                user_plan.append(plan_parent_category)
                user_plan.extend(BudgetPlanning.objects.filter(budget=user_budget.id,
                                                               category__parent_category=plan_parent_category.category))

    working_categories = Categories.objects.filter(category_holder=request.user)
    user_categories_subcategories = sorted_categories(request, working_categories)

    prev_month, prev_year = get_prev_month_year(month, year)
    next_month, next_year = get_next_month_year(month, year)

    context = {
        'title': 'Планирование бюджета',
        'prev_month': prev_month,
        'prev_year': prev_year,
        'month': month,
        'year': year,
        'next_month': next_month,
        'next_year': next_year,
        'month_year': f"{months[month - 1]} {year} года",
        'categories': user_categories_subcategories,
        'plans': {
            'income': user_income_plans,
            'expense': user_expense_plans,
            'final': user_final_plan
        },
        'headers': budget_fields,
        'budget_id': user_budget.id
    }
    return render(request, 'budget.html', context=context)


# Страница - Календарь
def calendar(request, month=None, year=None):
    update_operation_states(request)
    if not month and not year:
        today = timezone.now()
        year = today.year
        month = today.month
    else:
        year = int(year)
        month = int(month)

    prev_month, prev_year = get_prev_month_year(month, year)
    next_month, next_year = get_next_month_year(month, year)
    cale = cal.monthcalendar(year, month)  # Получение календаря на месяц в виде матрицы

    user_operations = Operations.objects.filter(date_operation__year=year, date_operation__month=month,
                                                operation_holder=request.user)

    completed_operations_by_date = {}
    planned_operations_by_date = {}

    # Определение, в какие дни есть выполненные и запланированные операции
    for operation in user_operations:
        date_key = operation.date_operation.day
        if operation.is_completed:  # Если операция уже выполнена
            completed_operations_by_date[date_key] = 1
        else:  # Если операция только запланирована
            planned_operations_by_date[date_key] = 1

    context = {
        'title': 'Календарь',
        'month_year': f"{months[month - 1]} {year} года",
        'prev_month': prev_month,
        'prev_year': prev_year,
        'month': month,
        'year': year,
        'next_month': next_month,
        'next_year': next_year,
        'days_of_week': days_of_week,
        'cal': cale,
        'completed_operations': completed_operations_by_date,
        'planned_operations': planned_operations_by_date
    }
    return render(request, 'calendar.html', context=context)


# Страница - Финансовые цели
def financial_goals(request):
    user_financial_goals = FinancialGoals.objects.filter(target_holder=request.user)
    user_achieving_fin_goals = {}

    # Дня каждой финансовой цели определяются внесенные суммы
    for fin_goal in user_financial_goals:
        user_achieving_fin_goals[fin_goal] = FinancialGoalsAchieving.objects.filter(ID_financial_goal=fin_goal)

    context = {
        'title': 'Финансовые цели',
        'financial_goals': user_financial_goals,
        'achieving_fin_goals': user_achieving_fin_goals,
        'headers': financial_goals_headers,
    }
    return render(request, 'financial_goals.html', context=context)


# Страница - Профиль пользователя
def profile_user(request):
    current_user = request.user

    context = {
        'title': 'Профиль пользователя',
        'user': current_user
    }
    return render(request, 'profile.html', context=context)


# Модальное окно с операциями на конкретный день
def view_operations_for_day(request, year, month, day):
    combined_date = datetime(year, month, day)
    user_operations_for_day = Operations.objects.filter(operation_holder=request.user, date_operation__year=year,
                                                        date_operation__month=month, date_operation__day=day)
    context = {
        'title': f'Операции за дату ' + combined_date.strftime('%d-%m-%Y'),
        'operations': user_operations_for_day,
    }
    return render(request, 'view_modal.html', context=context)


# Создание новой сводки план-факт в бюджете
def create_new_row_budget(request, category_type, budget_id):
    # Определение категорий, которые могут определить сводку в бюджете
    user_categories = available_categories(request, budget_id, category_type)

    context = {
        'category_type': category_type,
        'categories': sorted_categories(request, user_categories)
    }
    return render(request, 'subtemplates/new_row_budget.html', context=context)


# Создание новой категории
def create_new_row_categories(request, category_id):
    context = {
        'category_id': category_id,
    }
    return render(request, 'subtemplates/new_row_categories.html', context=context)


# Создание новой суммы финансовой цели
def create_new_row_achieving_fin_goal(request, record_id):
    context = {
        'record_id': record_id,
    }
    return render(request, 'subtemplates/new_row_achieving_fin_goal.html', context=context)


# Редактирование записей
@login_required
def edit(request, entity, record_id):
    working_categories = Categories.objects.filter(category_holder=request.user)
    model_class = model_classes.get(entity)
    record = get_object_or_404(model_class, id=record_id)

    title = titles_edit_modal.get(entity)

    if entity in using_form_edit:
        form_class = form_classes.get(entity)
        if request.method == 'POST':
            if entity in ['operations', 'series_operations']:
                edit_form = form_class(request.POST, instance=record, request=request)
            else:
                edit_form = form_class(request.POST, instance=record)
            if edit_form.is_valid():
                if entity == 'series_operations':
                    edit_form.ID_basic_operation_id = None
                    edit_form_instance = edit_form.save()
                    series_operations_id = edit_form_instance.id

                    operation_record = get_object_or_404(Operations, id=record.ID_basic_operation_id)
                    edit_form2 = forms.OperationsForm(request.POST, request=request, instance=operation_record,
                                                      exclude=['date_operation'])
                    if edit_form2.is_valid():
                        edit_form_instance2 = edit_form2.save(commit=False)
                        edit_form_instance2.save()

                        series_operations = SeriesOperations.objects.get(id=series_operations_id)
                        series_operations.ID_basic_operation = edit_form_instance2
                        series_operations.save()
                else:
                    edit_form.save()

            if entity == 'series_operations':
                return redirect('operations')
            else:
                return redirect(entity)
        else:  # GET запрос
            if entity == 'operations':
                # Текущая временная зона
                local_tz = timezone.get_current_timezone()

                # Получение даты и времени из полей
                date_value = record.date_operation
                time_value = record.time_operation

                # Преобразование времени и даты в локальные
                formatted_date, formatted_time = convert_to_local_datetime(date_value, local_tz, time_value)

                if formatted_date and formatted_time:
                    record.date_operation = formatted_date
                    record.time_operation = formatted_time

                edit_form = form_class(request=request, instance=record)
            elif entity == 'financial_goals':
                # Текущая временная зона
                local_tz = timezone.get_current_timezone()

                # Получение даты завершения
                date_value = record.end_date

                # Преобразование времени и даты в локальные
                formatted_date, formatted_time = convert_to_local_datetime(date_value, local_tz)

                if formatted_date:
                    record.end_date = formatted_date
                edit_form = form_class(instance=record)
            elif entity == 'series_operations':
                local_tz = timezone.get_current_timezone()  # Текущая временная зона

                # Получение дат начала и конца, преобразование их в локальные значение и вставка в запись
                start_date_value = record.start_date
                formatted_start_date = convert_to_local_datetime(start_date_value, local_tz)
                record.start_date = formatted_start_date[0]
                if record.end_date:
                    end_date_value = record.end_date
                    formatted_end_date = convert_to_local_datetime(end_date_value, local_tz)
                    record.end_date = formatted_end_date[0]

                edit_form = form_class(request=request, instance=record)
                operation_record = get_object_or_404(Operations, id=record.ID_basic_operation_id)
                edit_form2 = forms.OperationsForm(request=request, instance=operation_record, exclude=['date_operation'])
                edit_form = [edit_form, edit_form2]
            else:
                edit_form = form_class(instance=record)

            if entity != 'series_operations':
                edit_form = [edit_form]

            context = {
                'entity': entity,
                'title_edit_modal': title,
                'record_id': record_id,
                'forms': edit_form,
                'list_categories': sorted_categories(request, working_categories)
            }
        return render(request, 'edit_modal.html', context=context)
    else:
        data = json.loads(request.body)

        if entity == 'budget':
            plan_amount = data.get('plan_amount')
            category = data.get('category')

            if category:
                if BudgetPlanning.objects.filter(budget_id=record.budget_id, category_id=category).count():
                    messages.error(request, "! Сводка план-факт для данной категории уже есть в бюджете ")
                    return JsonResponse({'status': 'success', 'redirect_url': '/budget/'})

            if plan_amount:
                record.plan_amount = plan_amount
            if category:
                record.category_id = category
            if plan_amount or category:
                try:
                    try:
                        record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success', 'redirect_url': '/budget/'})
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})
        elif entity == 'categories':
            category = data.get('name_category')

            if category:
                record.name = category
                try:
                    try:
                        record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success', 'redirect_url': '/categories/'})
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})
        elif entity == 'achieving_financial_goals':
            amount = data.get('amount')

            if amount:
                record.amount = amount
                try:
                    try:
                        record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success'})
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})


# Создание записей
@login_required
def create(request, entity, foreign_id=None):
    working_categories = Categories.objects.filter(category_holder=request.user)
    title = titles_create_modal.get(entity)
    create_form_list = []

    if entity in using_form_create:
        form_class = form_classes.get(entity)
        if request.method == 'POST':

            if entity in ['operations', 'series_operations']:
                create_form = form_class(request.POST, request=request)
            elif entity == 'subcategories':
                create_form = form_class(request.POST, parent_category=foreign_id)
            else:
                create_form = form_class(request.POST)

            if create_form.is_valid():
                create_form_instance = create_form.save(commit=False)

                if entity == 'accounts':
                    create_form_instance.account_holder = request.user
                elif entity == 'categories':
                    create_form_instance.category_holder = request.user
                elif entity == 'subcategories':
                    create_form_instance.category_holder = request.user
                    type_subcategories = Categories.objects.get(id=foreign_id).type
                    create_form_instance.type = type_subcategories
                elif entity == 'operations':
                    create_form_instance.operation_holder = request.user
                elif entity == 'series_operations':
                    # Сначала сохраняется серия
                    create_form_instance.ID_basic_operation_id = None
                    create_form_instance.series_operations_holder = request.user
                    create_form_instance.save()
                    create_form.save_m2m()  # Сохранение связей типа ManyToMany
                    series_operations_id = create_form_instance.id

                    # После серии сохраняется базовая операция
                    create_form2 = forms.OperationsForm(request.POST, request=request, exclude=['date_operation'])
                    create_form_list.append(create_form2)
                    if create_form2.is_valid():
                        create_form_instance2 = create_form2.save(commit=False)
                        create_form_instance2.operation_holder = request.user
                        create_form_instance2.ID_series_operations_id = series_operations_id
                        create_form_instance2.date_operation = None
                        create_form_instance2.save()

                        series_operations = SeriesOperations.objects.get(id=series_operations_id)
                        series_operations.ID_basic_operation = create_form_instance2
                        series_operations.save()

                elif entity == 'financial_goals':
                    create_form_instance.target_holder = request.user

                if entity != 'series_operations':
                    create_form_instance.save()

                return redirect(get_url_pattern(entity))
        else:  # GET запрос

            if entity == 'operations':
                create_form = form_class(request=request)
            elif entity == 'series_operations':
                create_form = form_class(request=request)
                create_form2 = forms.OperationsForm(request=request, exclude=['date_operation'])
                create_form = [create_form, create_form2]
            elif entity == 'subcategories':
                create_form = form_class(parent_category=foreign_id)
            else:
                create_form = form_class()

            if entity != 'series_operations':
                create_form = [create_form]

        context = {
            'title_create_modal': title,
            'entity': entity,
            'forms': create_form,
            'foreign_id': foreign_id,
            'list_categories': sorted_categories(request, working_categories)
        }

        return render(request, 'create_modal.html', context=context)
    else:
        data = json.loads(request.body)
        if entity == 'budget':
            plan_amount = data.get('plan_amount')
            category = data.get('category_id')

            if plan_amount and category:  # Проверка наличия данных
                try:
                    plan_category = Categories.objects.get(id=category)
                    new_record = BudgetPlanning(
                        budget_id=foreign_id,
                        plan_amount=plan_amount,
                        category_id=category,
                        type=plan_category.type
                    )
                    try:
                        new_record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success', 'redirect_url': '/budget/'})
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})

        elif entity == 'subcategories':
            subcategory = data.get('subcategory')

            if subcategory:  # Проверка наличия данных
                try:
                    # Получение типа подкатегории, используя главную категорию
                    main_category = Categories.objects.get(id=foreign_id)

                    new_record = Categories(
                        name=subcategory,
                        category_holder=request.user,
                        type=main_category.type,
                        parent_category=main_category
                    )
                    try:
                        new_record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success', 'redirect_url': '/categories/'})
                except ValueError as e:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})
        elif entity == 'achieving_financial_goals':
            amount = data.get('amount')

            if amount:
                try:
                    fin_goal = FinancialGoals.objects.get(id=foreign_id)
                    new_record = FinancialGoalsAchieving(
                        amount=amount,
                        ID_financial_goal=fin_goal)
                    try:
                        new_record.save()
                    except ValidationError as e:
                        messages.error(request, e.message)
                    return JsonResponse({'status': 'success'})
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Некорректное значение'})


# Удаление записей
def delete(request, entity, record_id):
    try:
        if entity != 'users':
            model_class = model_classes.get(entity)
            record = model_class.objects.get(id=record_id)
        else:
            record = request.user
        record.delete()
        if entity == 'users':
            logout(request)
    except ValidationError as e:
        messages.error(request, e.message)

    if entity == 'achieving_financial_goals':
        return redirect('financial_goals')
    elif entity == 'series_operations':
        return redirect('operations')
    elif entity == 'users':
        return redirect('register')
    else:
        return redirect(entity)


# Авторизация пользователя
def login_user(request):

    # Если пользователь уже авторизован, перенаправление на раздел операций
    if request.user.is_authenticated:
        return redirect('operations')

    if request.method == 'POST':
        login_form = forms.LoginUserForm(request.POST)
        if login_form.is_valid():
            cd = login_form.cleaned_data
            # Аутентификация пользователя
            user = authenticate(request, username=cd['username'], password=cd['password'])
            if user:  # Если аутентификация прошла успешно
                login(request, user)  # Авторизация пользователя
                return redirect('operations')
    else:
        login_form = forms.LoginUserForm()

    context = {
        'title': 'Авторизация пользователя',
        'form': login_form
    }
    return render(request, 'users/login.html', context=context)


# Выход из системы
def logout_user(request):
    logout(request)
    return redirect('login')


# Регистрация нового пользователя
def register_user(request):
    if request.method == 'POST':
        register_form = forms.RegisterUserForm(request.POST)
        if register_form.is_valid():
            user = register_form.save(commit=False)
            user.set_password(register_form.cleaned_data['password'])
            user.save()
            messages.success(request, "Успешно был создан новой пользователь!")
            return redirect('login')
    else:
        register_form = forms.RegisterUserForm()
    context = {
        'title': 'Регистрация нового пользователя',
        'form': register_form
    }
    return render(request, 'users/register.html', context=context)


# Изменение пароля
def change_password(request):

    if request.method == 'POST':
        form = forms.ChangePasswordForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = request.user
            user.set_password(form.cleaned_data['new_password'])
            user.save()
            # Обновление сессии (пользователю не нужно повторно авторизоваться)
            update_session_auth_hash(request, user)
            messages.success(request, "Пароль успешно изменён.")
            return redirect('profile')
    else:
        form = forms.ChangePasswordForm(user=request.user)

    context = {
        'form': form
    }
    return render(request, 'users/change_password.html', context=context)


# Изменение профиля
def update_profile(request):
    if request.method == 'POST':
        form = forms.UpdateUserForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ваши данные успешно обновлены!')
            return redirect('profile')
    else:
        form = forms.UpdateUserForm(instance=request.user)
    context = {
        'form': form
    }
    return render(request, 'users/update_profile.html', context=context)


def page_not_found(request, exception):
    return HttpResponseNotFound("Страница не найдена!")
