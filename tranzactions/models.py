from django.db import models
from users.models import User
from decimal import Decimal

class Currency(models.Model):
    code = models.CharField(max_length=3, unique=True,
        choices=[
            ("KZT", "Тенге"),
            ("USD", "Доллар"),
            ("RUB", "Рубль")
        ])
    title = models.CharField(max_length=30)
    rate = models.DecimalField(max_digits=12, decimal_places=2)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.code} - {self.rate}({self.title}), ({self.updated_at})"

class Operations(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    summ = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.ForeignKey(Currency, on_delete=models.PROTECT)
    description = models.CharField(max_length=255, null=False, blank=True)
    date = models.DateField()
     
    type = models.CharField(max_length=20, choices=[
        ("income", "Доход"),
        ("expense", "Расход"),
        ("transfer", "Перевод")
        ])
    
    def __str__(self):
        return f"{self.user.fname} -> {self.summ} {self.currency.code}"
    
class Wallet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=45, blank=True)
    balance = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal("0.00"),
        null=False
        )
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.fname} | {self.balance} {self.currency.code}"
    
class Comments(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    operation = models.ForeignKey(Operations, on_delete=models.CASCADE, verbose_name="Комментарий к операции")
    description = models.CharField(max_length=255)
    sended_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.description