from django.db import models
from users.models import User
from tranzactions.models import Operations

class History(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    operation = models.ForeignKey(Operations, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    number = models.IntegerField()

    def __str__(self):
        return f"{self.user.fname} | {self.operation.summ} {self.operation.currency.code} | Number operation: {self.number}"