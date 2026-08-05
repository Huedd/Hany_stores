from django.db import models
from django.contrib.auth.models import User

class Employee(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=50)
    department = models.CharField(max_length=50)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    date_hired = models.DateField()
    date_paid = models.DateField(null=True, blank=True)
    payment_status = models.CharField(
        max_length=8,
        choices=[('Paid', 'Paid'), ('Pending', 'Pending')],
        default='Pending'
    )
    last_check_in = models.DateTimeField(null=True, blank=True)
    last_check_out = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def is_payment_pending(self):
        return self.payment_status == 'Pending'


class PerformanceRecord(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='performance_records')
    date = models.DateField()
    score = models.PositiveIntegerField()
    note = models.CharField(max_length=140, blank=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f"{self.employee.name} - {self.date}: {self.score}"
