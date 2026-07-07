from django.db import models
from users.models import User
from tranzactions.models import Wallet
from tranzactions.models import Currency
from django.utils import timezone

class Income(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    source = models.CharField(max_length=25, verbose_name="Источники дохода",
    choices=[
        ("scholarship", "Стипендия"),
        ("job", "Подработка"),
        ("freelancing", "Фриланс")
    ])
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, verbose_name="Кошелёк")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE, default="KZT")
    date = models.DateTimeField(default=timezone.now)

    
class Category(models.Model):
    name = models.CharField(max_length=20, verbose_name="Наименование категории (Обязательное, Переменное, Импульсивное)",
    choices=[
        ("required", "Обязательные"),
        ("variable", "Переменные"),
        ("impulsive", "Непредвиденные")
    ])
    coef = models.FloatField(default=1.0, verbose_name="Коэффицент распределения")

    def __str__(self):
        return self.name

class ExpenseDistribution(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    months = models.IntegerField()

    def __str__(self):
        return f"{self.category} | {self.amount}"