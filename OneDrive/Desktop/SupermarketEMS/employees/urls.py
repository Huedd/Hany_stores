from django.urls import path
from . import views


  # employees/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_employee, name='register_employee'),
    path('', views.employee_list, name='employee_list'),  # We’ll create this next
]


