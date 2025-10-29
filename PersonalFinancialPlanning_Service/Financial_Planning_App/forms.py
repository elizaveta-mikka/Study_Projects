from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone
import pytz

from Financial_Planning_App import models
from PersonalFinancialPlanning_Service import settings


class LoginUserForm(forms.Form):
    username = forms.CharField(label="Логин", widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput(attrs={'class': 'form-input'}))

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            User = get_user_model()
            try:
                user = User.objects.get(username=username)
                if not user.check_password(password):
                    self.add_error('password', "Неверный пароль.")
            except User.DoesNotExist:
                self.add_error('username', "Пользователь с таким логином не найден.")

        return cleaned_data


class RegisterUserForm(forms.ModelForm):
    username = forms.CharField(label="Логин")
    email = forms.CharField(label="E-mail")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput())
    password2 = forms.CharField(label="Подтверждение пароля", widget=forms.PasswordInput(), required=True)

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'password', 'password2']
        labels = {
            'email': 'E-mail'
        }

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError("Пароли не совпадают!")
        return cd['password']

    def clean_email(self):
        email = self.cleaned_data['email']
        if get_user_model().objects.filter(email=email).exists():
            raise forms.ValidationError("Такой E-mail уже существует!")
        return email


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(label="Старый пароль", widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    new_password = forms.CharField(label="Новый пароль", widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    new_password2 = forms.CharField(label="Подтверждение нового пароля", widget=forms.PasswordInput(attrs={
        'class': 'form-input'
    }))

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise forms.ValidationError("Старый пароль введён неверно.")
        return old_password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        new_password2 = cleaned_data.get('new_password2')

        if new_password and new_password2 and new_password != new_password2:
            raise forms.ValidationError("Новые пароли не совпадают.")
        return cleaned_data


class UpdateUserForm(forms.ModelForm):
    first_name = forms.CharField(label="Имя", required=False)
    last_name = forms.CharField(label="Фамилия", required=False)
    username = forms.CharField(label="Никнейм")
    email = forms.EmailField(label="E-mail")

    class Meta:
        model = get_user_model()
        fields = ['first_name', 'last_name', 'username', 'email']

    def clean_email(self):
        email = self.cleaned_data['email']
        user_qs = get_user_model().objects.filter(email=email).exclude(pk=self.instance.pk)
        if user_qs.exists():
            raise forms.ValidationError("Такой E-mail уже существует!")
        return email

    def clean_username(self):
        username = self.cleaned_data['username']
        user_qs = get_user_model().objects.filter(username=username).exclude(pk=self.instance.pk)
        if user_qs.exists():
            raise forms.ValidationError("Такой никнейм уже используется!")
        return username


class AccountsForm(forms.ModelForm):

    class Meta:
        model = models.Accounts
        fields = ['name', 'balance', 'type', 'comments']
        labels = {
            'name': 'Название счета',
            'balance': 'Баланс счета',
            'type': 'Тип счета',
            'comments': 'Комментарии'
        }
        widgets = {
            'name': forms.TextInput(attrs={'maxlength': '30', 'class': 'form-control',
                                           'placeholder': 'Введите наименование счета'}),
            'balance': forms.NumberInput(attrs={'step': '1', 'min': '-100000000', 'max': '100000000',
                                                'class': 'form-control', 'placeholder': 'Введите баланс счета'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
            'comments':forms.Textarea(attrs={'class': 'form-control', 'maxlength': '200', 'rows': 3,
                                             'placeholder': 'Введите комментарий к счету'}),
        }

    def __init__(self, *args, **kwargs):
        super(AccountsForm, self).__init__(*args, **kwargs)
        self.fields['type'].choices = [('', 'Выберите тип счета')] + models.Accounts.TYPE_CHOICES


class CategoriesForm(forms.ModelForm):

    class Meta:
        model = models.Categories
        fields = ['name', 'type']
        labels = {
            'name': 'Название категории',
            'type': 'Тип категории',
        }
        widgets = {
            'name': forms.TextInput(attrs={'maxlength': '30', 'class': 'form-control',
                                           'placeholder': 'Введите название категории'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(CategoriesForm, self).__init__(*args, **kwargs)
        self.fields['type'].choices = [('', 'Выберите тип категории')] + models.Categories.TYPE_CHOICES


class OperationsForm(forms.ModelForm):

    class Meta:
        model = models.Operations  # Модель, с которой связана форма

        fields = [  # Поля модели, которые будут отображаться в форме
            'amount',
            'date_operation',
            'time_operation',
            'is_completed',
            'outgoing_account',
            'type',
            'category',
            'incoming_account',
        ]
        labels = {  # Определение заголовков для полей формы
            'amount': 'Сумма операции',
            'date_operation': 'Дата операции',
            'time_operation': 'Время операции',
            'outgoing_account': 'Счет для операции',
            'type': 'Тип операции',
            'category': 'Категория операции',
            'incoming_account': 'Счет для перевода',
            'is_completed': 'Операция планируется на будущую дату. Выберите какой она будет:',
        }
        help_texts = {
            'date_operation': 'Дата совершения операции',
            'time_operation': 'Время совершения операции',
            'is_completed': 'Операция будет автоматически выполнена в указанную дату и время',
        }
        widgets = {  # Определение виджетов для полей формы,
            'amount': forms.NumberInput(attrs={'step': '1', 'min': '1', 'max': '10000000',
                                               'placeholder': 'Введите сумму операции',
                                               'class': 'form-control'}),
            'date_operation': forms.DateInput({'type': 'date', 'class': 'form-control', 'id': 'date_field'}),
            'time_operation': forms.TimeInput({'type': 'time', 'class': 'form-control', 'id': 'time_field'}),
            'is_completed': forms.RadioSelect({'class': 'form-control-3', 'id': 'completion_field'}),
            'outgoing_account': forms.Select({'class': 'form-control', 'id': 'outgoing_account_field'}),
            'incoming_account': forms.Select({'class': 'form-control', 'id': 'incoming_account_field'}),
            'category': forms.Select({'class': 'form-control', 'id': 'category_field'}),
            'type': forms.Select({'class': 'form-control', 'id': 'type_field'}),
        }

    def __init__(self, *args, **kwargs):
        request = kwargs.pop('request', None)
        exclude = kwargs.pop('exclude', None)
        super().__init__(*args, **kwargs)
        if exclude:
            for field in exclude:
                self.fields.pop(field, None)

        self.fields['outgoing_account'].empty_label = 'Счет для свершения операции'
        self.fields['incoming_account'].empty_label = 'Счет принимающий операцию'
        self.fields['category'].empty_label = 'Категория операции'
        self.fields['type'].choices = [('', 'Тип операции')] + models.Operations.TYPE_CHOICES

        if not self.instance.pk and 'date_operation' in self.fields:
            user_time_zone = request.session.get('time_zone', settings.TIME_ZONE)
            local_tz = pytz.timezone(user_time_zone)
            current_time = timezone.now().astimezone(local_tz)
            self.fields['date_operation'].initial = current_time.strftime("%Y-%m-%d")
            self.fields['time_operation'].initial = current_time.strftime("%H:%M")
        elif 'date_operation' not in self.fields:
            self.fields['time_operation'].initial = "12:00"

        if request.user is not None:
            # Отображение только счетов и категорий данного пользователя
            self.fields['outgoing_account'].queryset = models.Accounts.objects.filter(account_holder=request.user)
            self.fields['incoming_account'].queryset = models.Accounts.objects.filter(account_holder=request.user)
            self.fields['category'].queryset = models.Categories.objects.filter(category_holder=request.user)

    def save(self, commit=True):
        # Сохраняем объект модели и возвращаем его
        operation = super().save(commit=False)
        if commit:
            operation.save()
        return operation


class SeriesOperationsForm(forms.ModelForm):

    class Meta:
        model = models.SeriesOperations  # Модель, с которой связана форма

        fields = [  # Поля модели, которые будут отображаться в форме
            'start_date',
            'end_date',
            'periodicity',
            'weekly_pattern',
            'monthly_pattern'
        ]
        labels = {  # Определение заголовков для полей формы
            'start_date': 'Дата начала',
            'end_date': 'Дата окончания',
            'periodicity': 'Периодичность',
            'weekly_pattern': 'Настройка еженедельной периодичности',
            'monthly_pattern': 'Настройка ежемесячной периодичности'
        }
        help_texts = {
            'end_date': 'Неуказанная дата окончания - серия операций бессрочна',
            'monthly_pattern': 'Если выбранного дня в месяце нет, то операция выполняется в крайний день месяца'
        }
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'id': 'start_date_field'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'id': 'end_date_field'}),
            'periodicity': forms.Select(attrs={'class': 'form-control', 'id': 'periodicity_type_field'}),
            'weekly_pattern': forms.CheckboxSelectMultiple(attrs={'class': 'form-control-2', 'id': 'weekly_pattern'}),
            'monthly_pattern': forms.CheckboxSelectMultiple(attrs={'class': 'form-control-2', 'id': 'monthly_pattern'})
        }

    def __init__(self, *args, **kwargs):
        request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        self.fields['periodicity'].choices = [('', 'Тип периодичности')] + models.SeriesOperations.PERIODICITY_CHOICES

        if not self.instance.pk and 'start_date' in self.fields:
            user_time_zone = request.session.get('time_zone', settings.TIME_ZONE)
            local_tz = pytz.timezone(user_time_zone)
            current_time = timezone.now().astimezone(local_tz)
            self.fields['start_date'].initial = current_time.strftime("%Y-%m-%d")


class FinancialGoalsForm(forms.ModelForm):

    class Meta:
        model = models.FinancialGoals

        fields = [  # Поля модели, которые будут отображаться в форме
            'name',
            'target_amount',
            'current_amount',
            'end_date',
            'comments'
        ]
        labels = {  # Определение заголовков для полей формы
            'name': 'Название цели',
            'target_amount': 'Сумма, которую планируете накопить',
            'current_amount': 'Начальная сумма',
            'end_date': 'Дата завершения цели',
            'comments': 'Комментарии'
        }
        help_texts = {
            'end_date': 'Неуказанная дата окончания - цель бессрочна',
        }
        widgets = {
            'name': forms.TextInput(attrs={'maxlength': '30', 'class': 'form-control', 'placeholder':
                                           'Введите название финансовой цели'}),
            'target_amount': forms.NumberInput(
                attrs={'step': '1', 'min': '1', 'max': '10000000', 'class': 'form-control',
                       'placeholder': 'Введите сумму, которую планируете накопить'}),
            'current_amount': forms.NumberInput(
                attrs={'step': '1', 'min': '1', 'max': '10000000', 'class': 'form-control',
                       'placeholder': 'Введите начальную сумму'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'comments': forms.Textarea(attrs={'maxlength': '200', 'class': 'form-control', 'rows': '3'})
        }

    def __init__(self, *args, **kwargs):
        super(FinancialGoalsForm, self).__init__(*args, **kwargs)
