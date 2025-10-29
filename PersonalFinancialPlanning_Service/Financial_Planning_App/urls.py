from django.contrib.auth.decorators import login_required
from django.urls import path, include, re_path
from . import views

urlpatterns = [
    path('operations/', login_required(views.operations), name='operations'),
    path('accounts/', login_required(views.accounts), name='accounts'),
    path('categories/', login_required(views.categories), name='categories'),
    re_path(r'^budget/(?:(?P<year>\d{4})/(?P<month>\d{1,2})/)?$', login_required(views.budget), name='budget'),
    re_path(r'^calendar/(?:(?P<year>\d{4})/(?P<month>\d{1,2})/)?$', login_required(views.calendar), name='calendar'),
    path('financial_goals/', login_required(views.financial_goals), name='financial_goals'),


    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('change_password/', views.change_password, name='change_password'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path('profile/', views.profile_user, name='profile'),

    # Подшаблоны
    path('new_row_budget/<int:category_type>/<int:budget_id>/', login_required(views.create_new_row_budget),
         name='new_row_budget'),
    path('new_row_categories/<int:category_id>/', login_required(views.create_new_row_categories),
         name='new_row_categories'),
    path('new_row_achieving_fin_goal/<int:record_id>/', login_required(views.create_new_row_achieving_fin_goal),
         name='new_row_achieving_fin_goal'),

    path('delete/<str:entity>/<int:record_id>/', login_required(views.delete), name='delete'),
    # Модальные окна
    path('edit/<str:entity>/<int:record_id>/', login_required(views.edit), name='edit'),
    re_path(r'^create/(?P<entity>\w+)(?:/(?P<foreign_id>\d+))?/$', login_required(views.create), name='create'),
    path('view_operations/<int:year>/<int:month>/<int:day>/', login_required(views.view_operations_for_day),
         name='view_operations'),
]