from datetime import timedelta
from dateutil.relativedelta import relativedelta

from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models, transaction, IntegrityError
from django.db.models import Sum, Q
from django.utils import timezone


#  Функция валидации значения balance (баланс счета)
def validate_balance(value):
    if value < -100000000:
        raise ValidationError("Баланс не может уходить в минус больше чем на 100,000,000")
    if value > 100000000:
        raise ValidationError("Баланс не может превышать 100,000,000")


#  Функция валидации значения amount (суммы операции)
def validate_amount(value):
    if value <= 0:
        raise ValidationError("Сумма операции должна быть положительной")
    if value > 10000000:
        raise ValidationError("Максимальная сумма операции - 10,000,000")


#  Функция валидации значения amount (планируемая сумма)
def validate_amount_2(value):
    if value < 0:
        raise ValidationError("Сумма операции не может быть отрицательной")
    if value > 10000000:
        raise ValidationError("Максимальная сумма операции - 10,000,000")


# Возвращение текущей даты
def get_current_date():
    return timezone.now().date()


# Возвращение текущего времени
def get_current_time():
    return timezone.now().time()


class Profiles(AbstractUser):
    # Расширение класса AbstractUser

    class Meta:
        verbose_name_plural = "Пользователи"

    def save(self, *args, **kwargs):
        is_new_user = self.pk is None
        super().save(*args, **kwargs)  # Сначала сохранение пользователя
        # Создаем счет для нового пользователя
        if is_new_user:
            Accounts.objects.create(
                name=f"Кошелек",  # Или используйте любое другое имя
                account_holder=self,  # Устанавливаем владельца счета
                type=1  # Укажите тип счета по умолчанию, например, 1 - дебитовый
            )

            self.create_default_categories()
            self.create_budget_for_current_month()

    def create_budget_for_current_month(self):
        today = timezone.now()
        year = today.year
        month = today.month

        # Создаем бюджет
        budget = Budget.objects.create(
            year=year,
            month=month,
            budget_holder=self  # Устанавливаем владельца бюджета
        )

    def create_default_categories(self):
        # Расходные категории по умолчанию
        # Категория - еда
        food_category = Categories.objects.create(
            name="Еда",
            type=2,
            category_holder=self,
        )

        Categories.objects.create(
            name="Продукты",
            type=2,
            category_holder=self,
            parent_category=food_category
        )

        Categories.objects.create(
            name="Готовая еда (доставка, рестораны)",
            type=2,
            category_holder=self,
            parent_category=food_category
        )

        # Категория - дом
        home_category = Categories.objects.create(
            name="Дом",
            type=2,
            category_holder=self,
        )

        Categories.objects.create(
            name="Хозтовары",
            type=2,
            category_holder=self,
            parent_category=home_category
        )

        Categories.objects.create(
            name="Квартплата",
            type=2,
            category_holder=self,
            parent_category=home_category
        )

        Categories.objects.create(
            name="Аренда",
            type=2,
            category_holder=self,
            parent_category=home_category
        )

        # Категория - семья
        family_category = Categories.objects.create(
            name="Семья",
            type=2,
            category_holder=self,
        )

        Categories.objects.create(
            name="Дети",
            type=2,
            category_holder=self,
            parent_category=family_category
        )

        Categories.objects.create(
            name="Родители",
            type=2,
            category_holder=self,
            parent_category=family_category
        )

        Categories.objects.create(
            name="Домашние животные",
            type=2,
            category_holder=self,
            parent_category=family_category
        )

        # Категория - транспорт
        transport_category = Categories.objects.create(
            name="Транспорт",
            type=2,
            category_holder=self,
        )

        Categories.objects.create(
            name="Личное авто",
            type=2,
            category_holder=self,
            parent_category=transport_category
        )

        Categories.objects.create(
            name="Общественный транспорт",
            type=2,
            category_holder=self,
            parent_category=transport_category
        )

        Categories.objects.create(
            name="Такси",
            type=2,
            category_holder=self,
            parent_category=transport_category
        )

        # Категория - одежда
        clothes_category = Categories.objects.create(
            name="Одежда",
            type=2,
            category_holder=self,
        )

        # Категория - досуг и отдых
        rest_category = Categories.objects.create(
            name="Досуг и отдых",
            type=2,
            category_holder=self,
        )

        # Категория - здоровье
        health_category = Categories.objects.create(
            name="Здоровье",
            type=2,
            category_holder=self,
        )


# Счета пользователей
class Accounts(models.Model):
    TYPE_CHOICES = [
        (1, 'Дебетовый счет/Наличные'),
        (2, 'Кредитный счет')
    ]
    name = models.CharField(max_length=30)
    balance = models.IntegerField(
        default=0,
        validators=[validate_balance]
    )  # Баланс счета
    type = models.IntegerField(choices=TYPE_CHOICES)  # Тип счета
    comments = models.CharField(max_length=200, blank=True, null=True)  # Комментарии к счету
    account_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE, related_name='accounts')  # Владелец счета

    class Meta:
        verbose_name_plural = "Денежные счета"

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        account_count = self.account_holder.accounts.count()
        if account_count == 1:
            raise ValidationError("Ошибка. Нельзя удалить единственный счет.")
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.name


# Категории и подкатегории
class Categories(models.Model):
    TYPE_CHOICES = [
        (1, 'Доход'),
        (2, 'Расход'),
    ]
    name = models.CharField(max_length=50)
    type = models.IntegerField(choices=TYPE_CHOICES)  # Тип категории (расход/доход)
    category_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE)  # Владелец категории
    parent_category = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True,
                                        related_name='subcategories')  # "Родительская" категория (для подкатегорий)

    class Meta:
        verbose_name_plural = "Категории и подкатегории"

    def clean(self):
        # Проверка вложенности категорий
        if self.parent_category and self.parent_category.parent_category:
            raise ValidationError("Ошибка. У подкатегории не может быть своих подкатегорий.")

        # Проверка на максимальную длину имени
        if len(self.name) > 50:
            raise ValidationError("Ошибка. Имя категории не может превышать 50 символов.")

    def save(self, *args, **kwargs):
        self.clean()  # Проверка данных перед сохранением
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Если у категории нет родительской категории (категория - главная)
        if not self.parent_category:
            Operations.objects.filter(category=self).update(category=None)
        else:
            # Если у категории есть родительская категория (значит данная категория - подкатегория)
            parent = self.parent_category
            Operations.objects.filter(category=self).update(category=parent)
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.name


class Operations(models.Model):
    TYPE_CHOICES = [
        (1, 'Доход'),
        (2, 'Расход'),
        (3, 'Перевод'),  # Перевод со счета на счет
    ]
    EXECUTION_CHOICES = [
        (1, 'Фактическая'),
        (0, 'Планируемая'),
    ]
    amount = models.IntegerField(validators=[validate_amount])  # Сумма операции
    date_operation = models.DateField(
        null=True,  # Разрешает хранить NULL в базе данных
        blank=True,
        default=get_current_date,
    )
    time_operation = models.TimeField(
        default=get_current_time,
    )
    outgoing_account = models.ForeignKey(Accounts, on_delete=models.CASCADE,
                                         related_name='outgoing_operations')  # Исходящий счет (откуда)
    type = models.IntegerField(choices=TYPE_CHOICES)  # Тип операции (расход, доход, перевода со счета на счет)
    category = models.ForeignKey(Categories, blank=True, null=True, on_delete=models.SET_NULL)  # Категория
    incoming_account = models.ForeignKey(Accounts, on_delete=models.CASCADE, blank=True, null=True,
                                         related_name='incoming_operations')  # Входящий счет
    is_completed = models.IntegerField(choices=EXECUTION_CHOICES, default=1)  # Статус выполнения операции
    operation_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE)  # Владелец операции
    ID_series_operations = models.ForeignKey('SeriesOperations', on_delete=models.SET_NULL, null=True, blank=True,
                                             default=None)

    class Meta:
        verbose_name_plural = "Операции"

    def clean(self):
        super().clean()
        if self.type in [1, 2]:  # Если тип операции - расход/доход
            if not self.category:
                raise ValidationError('Категория обязательна для заполнения при доходе или расходе.')
        elif self.type == 3:  # Если тип операции - перевод со счета на счет
            if not self.incoming_account:
                raise ValidationError('Входящий счет обязателен для заполнения при переводе со счета на счет.')

    def save(self, *args, **kwargs):
        self.full_clean()  # Валидация текущего экземпляра

        try:
            with transaction.atomic():  # При единственной ошибке - все изменения будут отменены

                if self.date_operation:

                    # Получение месячного бюджета (создание - в случае отсутствия)
                    budget_for_current_month, created = Budget.objects.get_or_create(
                        month=self.date_operation.month,
                        year=self.date_operation.year,
                        budget_holder=self.operation_holder
                    )

                    # Обработка предыдущего экземпляра (если операция уже была совершена)
                    if self.pk:
                        past_instance = self.__class__.objects.get(id=self.pk)  # Получение прошлого экземпляра
                        if past_instance.is_completed:
                            self.processing_previous_instance(budget_for_current_month)
                    else:
                        past_instance = None

                    if self.is_completed:
                        # Обработка текущего экземпляра (если сохраняемая операция - фактическая)
                        self.processing_current_instance(budget_for_current_month)

                        # Обновление итогов бюджета
                        # (если операция лишь планируемая, она не совершена и не может вносить изменений в бюджет)
                        self.update_final_plan(budget_for_current_month)

                    super().save(*args, **kwargs)

                    self.update_category_plan(budget_for_current_month, self.category, self.type)

                    if past_instance:
                        if past_instance.is_completed:
                            self.update_category_plan(budget_for_current_month, past_instance.category, past_instance.type)
                else:
                    super().save(*args, **kwargs)

        except IntegrityError as e:
            print(f"Ошибка при сохранении: {e}")

    # Обработка предыдущего экземпляра (если операция - фактическая)
    def processing_previous_instance(self, operation_budget):
        past_instance = self.__class__.objects.get(id=self.pk)  # Получение прошлого экземпляра
        past_outgoing_account = past_instance.outgoing_account  # Прошлый исходящий счет
        past_operation_amount = -past_instance.amount if past_instance.type > 1 else past_instance.amount

        if past_instance.type in [1, 2]:  # Прошлый тип операции - доход или расход
            past_outgoing_account.balance -= past_operation_amount
            # При доходе - баланс исходящего счета уменьшается на amount
            # При расходе - баланс исходящего счета увеличивается на amount

            # Общий итог по доходам/расходам
            main_plan_type = BudgetPlanning.objects.get(budget=operation_budget, category=None, type=past_instance.type)
            main_plan_type.fact_amount -= past_instance.amount
            main_plan_type.save()
            self.update_final_plan(operation_budget)
        else:  # Прошлый тип операции - перевод
            incoming_account = past_instance.incoming_account  # Входящий счет
            incoming_account.balance -= past_instance.amount
            past_outgoing_account.balance += past_instance.amount
            incoming_account.save()

        past_outgoing_account.save()

    # Обработка текущего экземпляра (если операция - фактическая)
    def processing_current_instance(self, operation_budget):
        outgoing_account = Accounts.objects.get(id=self.outgoing_account_id)
        operation_amount = -self.amount if self.type == 2 else self.amount
        # Если счет кредитный, отрицательный amount

        if self.type in [1, 2]:  # Доход или расход
            outgoing_account.balance += operation_amount

            # Общий итог по доходам/расходам
            main_plan_type = BudgetPlanning.objects.get(budget=operation_budget, category=None, type=self.type)
            main_plan_type.fact_amount += self.amount
            main_plan_type.save()
            self.update_final_plan(operation_budget)
        else:  # Перевод
            incoming_account = Accounts.objects.get(id=self.incoming_account_id)
            outgoing_account.balance -= self.amount
            incoming_account.balance += self.amount
            incoming_account.save()
        outgoing_account.save()

    # Обновление итогов бюджета
    def update_final_plan(self, operation_budget):
        # Обновление всех итогов планов
        overall_final_plan = BudgetPlanning.objects.get(budget=operation_budget, category=None, type=0)
        overall_income_plan = BudgetPlanning.objects.get(budget=operation_budget, category=None, type=1)
        overall_expense_plan = BudgetPlanning.objects.get(budget=operation_budget, category=None, type=2)

        overall_final_plan.fact_amount = overall_income_plan.fact_amount - overall_expense_plan.fact_amount
        overall_final_plan.save()

    # Обновление плана для категории (и главной категории - при наличии)
    def update_category_plan(self, operation_budget, category, type):
        try:
            # Сохранение категории операции (обработка изменений в методе save)
            operation_plan = BudgetPlanning.objects.get(budget=operation_budget, category=category,
                                                        type=type)
            operation_plan.save()

            # Обработка родительской категории, если она есть
            if category.parent_category:
                operation_plan_parent_category = BudgetPlanning.objects.get(budget=operation_budget,
                                                                            category=category.parent_category,
                                                                            type=type)
                operation_plan_parent_category.save()
        except BudgetPlanning.DoesNotExist:
            pass

    def delete(self, *args, **kwargs):
        if not self.date_operation:  # Если операция базовая
            super().delete(*args, **kwargs)
            return

        budget_for_current_budget = Budget.objects.get(month=self.date_operation.month,
                                                       year=self.date_operation.year,
                                                       budget_holder=self.operation_holder)
        try:
            with transaction.atomic():
                if self.is_completed:
                    outgoing_account = Accounts.objects.get(id=self.outgoing_account_id)
                    operation_amount = -self.amount if self.type > 1 else self.amount

                    if self.type in [1, 2]:
                        outgoing_account.balance -= operation_amount

                        main_plan_type = BudgetPlanning.objects.get(budget=budget_for_current_budget, category=None,
                                                                    type=self.type)
                        main_plan_type.fact_amount -= self.amount
                        main_plan_type.save()
                    else:
                        incoming_account = Accounts.objects.get(id=self.incoming_account_id)
                        outgoing_account.balance += self.amount
                        incoming_account.balance -= self.amount
                        incoming_account.save()

                    outgoing_account.save()

                    self.update_final_plan(budget_for_current_budget)

                    super().delete(*args, **kwargs)

                    self.update_category_plan(budget_for_current_budget, self.category, self.type)
                else:
                    super().delete(*args, **kwargs)
        except IntegrityError as e:
            print(f"Ошибка при удалении: {e}")


class WeeklyPattern(models.Model):
    WEEKDAY_CHOICES = [
        (1, 'Пн'),
        (2, 'Вт'),
        (3, 'Ср'),
        (4, 'Чт'),
        (5, 'Пт'),
        (6, 'Сб'),
        (7, 'Вс'),
    ]
    days_of_week = models.IntegerField(choices=WEEKDAY_CHOICES)

    def __str__(self):
        day_dict = dict(self.WEEKDAY_CHOICES)
        return day_dict.get(self.days_of_week, 'Неизвестный день')


class MonthlyPattern(models.Model):
    days_in_month = models.IntegerField(validators=[
        MinValueValidator(1),
        MaxValueValidator(31)
    ])

    def __str__(self):
        return str(self.days_in_month)


class SeriesOperations(models.Model):
    PERIODICITY_CHOICES = [
        (1, 'Ежедневно'),
        (2, 'Еженедельно'),
        (3, 'Ежемесячно')
    ]
    ID_basic_operation = models.ForeignKey(Operations, on_delete=models.CASCADE, null=True, blank=True)
    start_date = models.DateField(default=get_current_date)
    end_date = models.DateField(null=True, blank=True)
    periodicity = models.IntegerField(choices=PERIODICITY_CHOICES)
    weekly_pattern = models.ManyToManyField(WeeklyPattern, null=True, blank=True)
    monthly_pattern = models.ManyToManyField(MonthlyPattern, null=True, blank=True)
    series_operations_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE)  # Владелец серии операций

    def save(self, *args, **kwargs):
        self.full_clean()  # Вызываем валидацию перед сохранением

        try:
            with transaction.atomic():
                if self.ID_basic_operation:
                    operation_reference = Operations.objects.get(id=self.ID_basic_operation_id)
                    series_start_date = self.start_date
                    series_end_date = self.end_date

                    if self.pk:
                        # Удаление связанных с данной серией операций, кроме основной
                        self.delete_existing_operations()

                    super().save(*args, **kwargs)

                    now = timezone.now()
                    current_date = now.date()
                    current_time = now.time()

                    if series_end_date is None:
                        series_end_date = current_date + relativedelta(months=36)

                    if self.ID_basic_operation.is_completed:
                        # Все операции фактические
                        self.create_operations_for_dates(operation_reference, series_start_date, series_end_date, True)
                    else:

                        if series_start_date > current_date:
                            # Все операции планируемые
                            self.create_operations_for_dates(operation_reference, series_start_date, series_end_date,
                                                             False)
                        else:
                            # Часть операций фактические, часть планируемые
                            past_end_date = current_date
                            # Если время операции еще не наступило, считаем операции до вчерашнего дня фактическими
                            if self.ID_basic_operation.time_operation > current_time:
                                past_end_date = current_date - timedelta(days=1)

                            # Фактические операции
                            self.create_operations_for_dates(operation_reference, series_start_date, past_end_date, True)
                            # Планируемые операции
                            future_start_date = past_end_date + timedelta(days=1)
                            if future_start_date <= series_end_date:
                                self.create_operations_for_dates(operation_reference, future_start_date, series_end_date,
                                                             False)
                else:
                    super().save(*args, **kwargs)
        except IntegrityError as e:
            print(f"Ошибка при сохранении: {e}")

    def delete_existing_operations(self):
        operations_to_delete = Operations.objects.filter(ID_series_operations_id=self.pk).\
            exclude(id=self.ID_basic_operation_id)
        for operation in operations_to_delete:
            operation.delete()

    def create_operations_for_dates(self, operation_reference, start_date, end_date, is_actual):
        current_date = start_date

        while current_date <= end_date:
            if self.periodicity == 1:  # Ежедневно
                self.create_operation(operation_reference, current_date, is_actual)
            elif self.periodicity == 2:  # Еженедельно
                for pattern in self.weekly_pattern.all():
                    if pattern.days_of_week == current_date.isoweekday():
                        self.create_operation(operation_reference, current_date, is_actual)
            elif self.periodicity == 3:  # Ежемесячно
                for pattern in self.monthly_pattern.all():
                    # Крайний день месяца
                    last_day_of_month = (current_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(
                        days=1)

                    if pattern.days_in_month == current_date.day:  # День паттерна совпадает с текущим
                        self.create_operation(operation_reference, current_date, is_actual)
                    elif pattern.days_in_month > last_day_of_month.day:  # День паттерна больше крайнего дня в месяце
                        self.create_operation(operation_reference, last_day_of_month, is_actual)
            current_date += timedelta(days=1)

    def create_operation(self, operation_reference, current_date, is_completed):
        new_operation = Operations(
            amount=operation_reference.amount,
            time_operation=operation_reference.time_operation,
            outgoing_account=operation_reference.outgoing_account,
            type=operation_reference.type,
            category=operation_reference.category,
            incoming_account=operation_reference.incoming_account,
            operation_holder=operation_reference.operation_holder,
            ID_series_operations=operation_reference.ID_series_operations,
        )
        new_operation.date_operation = current_date
        new_operation.is_completed = is_completed
        new_operation.save()

    def delete(self, *args, **kwargs):
        self.delete_existing_operations()
        operation_reference = Operations.objects.get(id=self.ID_basic_operation_id)
        operation_reference.delete()
        super().delete(*args, **kwargs)


# Бюджет
class Budget(models.Model):
    year = models.IntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)]
    )
    month = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)]
    )
    budget_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE)  # Владелец плана

    class Meta:
        verbose_name_plural = "Бюджет"

    def save(self, *args, **kwargs):

        budget_is_new = not self.pk
        super().save(*args, **kwargs)
        # Создание итоговых планов по доходам, расходам и всем суммам (один раз, только при создании бюджета)
        if budget_is_new:
            final_plans = BudgetPlanning.objects.create(
                budget=self,
                type=0,
                category=None,
                plan_amount=0
            )

            income_plans = BudgetPlanning.objects.create(
                budget=self,
                type=1,
                category=None,
                plan_amount=0
            )

            expense_plans = BudgetPlanning.objects.create(
                budget=self,
                type=2,
                category=None,
                plan_amount=0
            )


# Планирование бюджета
class BudgetPlanning(models.Model):
    TYPE_CHOICES = [
        (1, 'Доход'),
        (2, 'Расход'),
    ]
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE)  # Какой бюджет планируется
    type = models.IntegerField(choices=TYPE_CHOICES, blank=True, default=0)
    category = models.ForeignKey(Categories, blank=True, null=True, on_delete=models.CASCADE)  # Категория
    # (если категории нет - берутся все категории)
    fact_amount = models.IntegerField(
        default=0,
        validators=[validate_amount_2]
    )  # Планируемая сумма
    plan_amount = models.IntegerField(
        default=0,
        validators=[validate_amount_2]
    )  # Фактическая сумма
    difference = models.IntegerField(default=0)  # Фактическая сумма

    class Meta:
        verbose_name_plural = "Планирование бюджета"

    def clean(self):
        # Проверка, что введенное значение является числовым
        try:
            plan_amount_value = int(self.plan_amount)
        except (ValueError, TypeError):
            raise ValidationError("Сумма должна быть числом.")

        # Валидация суммы
        if plan_amount_value < 0:
            raise ValidationError("Сумма не должна быть отрицательной")

        if plan_amount_value > 10000000:
            raise ValidationError("Сумма не должна превышать 10,000,000.")

    def save(self, *args, **kwargs):
        self.clean()
        # Получение бюджета, к которому относится план
        current_budget = Budget.objects.get(pk=self.budget_id)
        month = current_budget.month
        year = current_budget.year

        if self.pk:
            try:
                past_instance = self.__class__.objects.get(id=self.pk)  # Получение прошлого экземпляра
                past_category = past_instance.category
                if self.category != past_category:
                    subcategory_for_past_category = Categories.objects.filter(parent_category=past_category)
                    plans_to_delete = BudgetPlanning.objects.filter(budget=current_budget,
                                                                    category__in=subcategory_for_past_category)
                    if plans_to_delete:
                        plans_to_delete.delete()

            except BudgetPlanning.DoesNotExist:
                pass

        if self.category:

            if self.category.parent_category:  # Категория - дочерняя
                category_operations = Operations.objects.filter(operation_holder=current_budget.budget_holder,
                                                                date_operation__month=month,
                                                                date_operation__year=year,
                                                                is_completed=True, category=self.category)
            else:  # Категория - главная
                child_categories = Categories.objects.filter(parent_category=self.category)
                category_operations = Operations.objects.filter(operation_holder=current_budget.budget_holder,
                                                                date_operation__month=month,
                                                                date_operation__year=year, is_completed=True).filter(
                    Q(category=self.category) | Q(category__in=child_categories))
            category_fact_amount = category_operations.aggregate(total=Sum('amount'))['total'] or 0
            self.fact_amount = category_fact_amount
            self.difference = abs(self.fact_amount - int(self.plan_amount))

            # Если категория не имеет родительской категории значит это главная категория,
            # план для нее просто сохраняется
            # Если категория имеет родительскую категорию значит это подкатегория,
            # сохраняется план для нее и для главной
            category_plan = Categories.objects.get(id=self.category_id)
            if category_plan.parent_category:
                try:
                    plan_main_category = BudgetPlanning.objects.get(budget_id=self.budget,
                                                                    category=category_plan.parent_category)
                    plan_main_category.fact_amount += self.fact_amount
                except BudgetPlanning.DoesNotExist:

                    new_plan_main_category = BudgetPlanning(
                        budget=self.budget,
                        plan_amount=self.plan_amount,
                        category=category_plan.parent_category,
                        type=category_plan.parent_category.type
                    )
                    new_plan_main_category.save()
        else:
            self.difference = abs(self.fact_amount - int(self.plan_amount))
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Если категория главная, удаляется планы для главной и её дочерних категорий
        if not self.category.parent_category:
            child_categories = Categories.objects.filter(parent_category=self.category)
            child_plans = BudgetPlanning.objects.filter(budget=self.budget, category__in=child_categories)
            if child_plans.exists():
                try:
                    child_plans.delete()
                except Exception as e:
                    print(f"Ошибка при удалении дочерних планов: {e}")

        super().delete(*args, **kwargs)


# Финансовые цели
class FinancialGoals(models.Model):
    name = models.CharField(max_length=30)
    target_amount = models.IntegerField(validators=[validate_amount])  # Целевая сумма
    current_amount = models.IntegerField(validators=[validate_amount])  # Текущая сумма
    comments = models.CharField(max_length=200, blank=True, null=True)  # Комментарии к счету
    is_completed = models.BooleanField(default=False)
    target_holder = models.ForeignKey(Profiles, on_delete=models.CASCADE)  # Владелец финансовой цели
    start_date = models.DateField(auto_now_add=True)  # Дата единожды устанавливается при создании и больше не меняется
    end_date = models.DateField(null=True, blank=True)
    progress_value = models.FloatField(validators=[MinValueValidator(0.0)])

    class Meta:
        verbose_name_plural = "Финансовые цели"

    def save(self, *args, **kwargs):

        if self.current_amount >= self.target_amount:  # Если накопленная сумма больше или равна целевой,
            # то финансовая цель достигнута
            self.is_completed = True

        progress = (self.current_amount / self.target_amount) * 100
        self.progress_value = round(progress, 2)
        super().save(*args, **kwargs)


# Достижение финансовой цели
class FinancialGoalsAchieving(models.Model):
    ID_financial_goal = models.ForeignKey(FinancialGoals, on_delete=models.CASCADE)
    amount = models.IntegerField(validators=[validate_amount])
    date = models.DateField(auto_now=True)  # Дата автоматически меняется при сохранении

    def clean(self):
        # Проверка, что введенное значение является числовым
        try:
            amount_value = int(self.amount)
        except (ValueError, TypeError):
            raise ValidationError("Сумма должна быть числом.")

        # Валидация суммы
        if amount_value <= 0:
            raise ValidationError("Сумма должна быть положительной.")

        if amount_value > 10000000:
            raise ValidationError("Сумма не должна превышать 10,000,000.")

    def save(self, *args, **kwargs):
        self.clean()
        amount_value = int(self.amount)

        if self.pk:  # Изменение существующей записи
            past_instance = FinancialGoalsAchieving.objects.get(pk=self.pk)
            financial_goal_of_instance = FinancialGoals.objects.get(id=past_instance.ID_financial_goal_id)
            # Откат сумму прошлого экземпляра
            financial_goal_of_instance.current_amount -= past_instance.amount
            financial_goal_of_instance.save()

        current_financial_goal = FinancialGoals.objects.get(id=self.ID_financial_goal_id)
        current_financial_goal.current_amount += amount_value
        current_financial_goal.save()

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Удаление суммы из текущей суммы финансовой цели
        current_financial_goal = FinancialGoals.objects.get(id=self.ID_financial_goal_id)
        current_financial_goal.current_amount -= self.amount
        current_financial_goal.save()

        super().delete(*args, **kwargs)

