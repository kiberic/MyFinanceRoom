from django.db import models
from django.contrib.auth.hashers import make_password

class User(models.Model):
    lname = models.CharField(max_length=25)
    fname = models.CharField(max_length=25)
    age = models.PositiveIntegerField()
    phone = models.CharField(max_length=25, null=True, blank=True, verbose_name="Номер телефона")
    country = models.CharField(max_length=50)
    city = models.CharField(max_length=50)
    email = models.EmailField(max_length=75, unique=True)
    password = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.lname}, {self.age} years | {self.country} | Email: {self.email}"
    
    def set_password(self, pwd):
        self.password = make_password(pwd)
    
class Profile(models.Model):
    bio = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Биография пользователя")
    avatar = models.ImageField(upload_to="avatar/", verbose_name="Аватарка пользователя", null=True, blank=True)

    def __str__(self):
        return f"{self.bio.fname}"