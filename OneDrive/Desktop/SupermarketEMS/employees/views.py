# employees/views.py

from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .forms import EmployeeForm
from .models import Employee, PerformanceRecord

@login_required(login_url='user_login')
def employee_list(request):
    if not request.user.is_staff:
        return redirect('employee_dashboard')

    employees = Employee.objects.all()
    return render(request, 'employees/list.html', {'employees': employees})


@login_required(login_url='user_login')
def employee_credentials(request):
    if not request.user.is_staff:
        return redirect('employee_dashboard')

    employees = Employee.objects.select_related('user').all()
    return render(request, 'employees/employee_credentials.html', {
        'employees': employees,
        'default_password': '1234!'
    })


@login_required(login_url='user_login')
def reset_employee_password(request, pk):
    if not request.user.is_staff:
        return redirect('employee_dashboard')

    employee = get_object_or_404(Employee, pk=pk)
    if employee.user and request.method == 'POST':
        employee.user.set_password('1234!')
        employee.user.save()
    return redirect('employee_credentials')


def get_unique_username(name):
    base = name.strip().split()[0].lower() if name and name.strip() else 'employee'
    username = base
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    return username


@login_required(login_url='user_login')
def register_employee(request):
    if not request.user.is_staff:
        return redirect('employee_dashboard')

    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save(commit=False)
            employee.user = None
            employee.save()

            username = get_unique_username(employee.name)
            user = User.objects.create_user(username=username, password='1234!')
            user.first_name = employee.name.split()[0] if employee.name else username
            user.last_name = ' '.join(employee.name.split()[1:]) if len(employee.name.split()) > 1 else ''
            user.save()

            employee.user = user
            employee.save()

            if not employee.performance_records.exists():
                start = employee.date_hired or timezone.now().date()
                sample_scores = [60, 72, 81, 88, 94]
                for idx, score in enumerate(sample_scores):
                    PerformanceRecord.objects.create(
                        employee=employee,
                        date=start + timedelta(weeks=idx * 2),
                        score=score,
                    )

            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/register.html', {'form': form})


@login_required(login_url='user_login')
def employee_dashboard(request):
    if request.user.is_staff:
        return redirect('employee_list')

    employee = Employee.objects.filter(user=request.user).first()
    if not employee:
        return redirect('homepage')

    is_checked_in = bool(employee.last_check_in and (not employee.last_check_out or employee.last_check_in > employee.last_check_out))
    return render(request, 'employees/employee_dashboard.html', {
        'employee': employee,
        'records': employee.performance_records.all(),
        'is_checked_in': is_checked_in,
    })


@login_required(login_url='user_login')
def check_in(request):
    if request.method == 'POST' and not request.user.is_staff:
        employee = Employee.objects.filter(user=request.user).first()
        if employee:
            employee.last_check_in = timezone.now()
            employee.save()
    return redirect('employee_dashboard')


@login_required(login_url='user_login')
def check_out(request):
    if request.method == 'POST' and not request.user.is_staff:
        employee = Employee.objects.filter(user=request.user).first()
        if employee:
            employee.last_check_out = timezone.now()
            employee.save()
    return redirect('employee_dashboard')


@login_required(login_url='user_login')
def delete_employee(request, pk):
    if not request.user.is_staff:
        return redirect('employee_dashboard')

    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        employee.delete()
    return redirect('employee_list')


def user_register(request):
    if request.user.is_authenticated:
        return redirect('employee_list')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('employee_list')
    else:
        form = UserCreationForm()
    return render(request, 'employees/user_register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('employee_list' if request.user.is_staff else 'employee_dashboard')

    next_page = request.GET.get('next', request.POST.get('next'))
    if request.method == 'POST':
        data = request.POST.copy()
        if 'username' in data:
            raw_username = data['username'].strip()
            data['username'] = raw_username
            matching_user = User.objects.filter(username__iexact=raw_username).first()
            if matching_user:
                data['username'] = matching_user.username

        form = AuthenticationForm(request, data)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('employee_list')
            return redirect('employee_dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'employees/login.html', {'form': form, 'next': next_page})


def homepage(request):
    return render(request, 'employees/homepage.html')


def user_logout(request):
    logout(request)
    return redirect('user_login')
