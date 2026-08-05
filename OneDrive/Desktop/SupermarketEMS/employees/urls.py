from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('accounts/login/', views.user_login, name='user_login'),
    path('accounts/register/', views.user_register, name='user_register'),
    path('accounts/logout/', views.user_logout, name='user_logout'),
    path('dashboard/', views.employee_list, name='employee_list'),
    path('register/', views.register_employee, name='register_employee'),
    path('credentials/', views.employee_credentials, name='employee_credentials'),
    path('credentials/<int:pk>/reset-password/', views.reset_employee_password, name='reset_employee_password'),
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('employee/check-in/', views.check_in, name='check_in'),
    path('employee/check-out/', views.check_out, name='check_out'),
    path('employee/<int:pk>/delete/', views.delete_employee, name='delete_employee'),
]


