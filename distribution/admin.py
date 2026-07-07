from django.contrib import admin
from .models import Income, ExpenseDistribution, Category

@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'source', 'wallet', 'amount', 'currency', 'date')
    list_filter = ('source', 'currency', 'date')
    search_fields = ('user__fname', 'wallet__name')
    date_hierarchy = 'date'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'coef')

@admin.register(ExpenseDistribution)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'category', 'wallet', 'amount')
    list_filter = ('category', 'wallet')
    search_fields = ('user__fname', 'user__lname')