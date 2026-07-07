from django.contrib import admin
from .models import Currency, Operations, Wallet, Comments

@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'rate', 'updated_at')
    search_fields = ('code', 'title')

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'balance', 'currency')
    list_filter = ('currency',)
    search_fields = ('user__fname', 'user__lname', 'name')

@admin.register(Operations)
class OperationsAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'summ', 'currency', 'type', 'date')
    list_filter = ('type', 'currency', 'date')
    search_fields = ('user__fname', 'user__lname', 'description')
    date_hierarchy = 'date'

@admin.register(Comments)
class CommentsAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'operation', 'description', 'sended_at')
    search_fields = ('description', 'user__fname', 'operation__description')
    list_filter = ('sended_at',)