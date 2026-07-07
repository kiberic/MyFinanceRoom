from django.contrib import admin
from .models import History

@admin.register(History)
class HistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "get_operation_summ", "number", "date")
    search_fields = ("user__fname", "user__lname", "number")
    list_filter = ("date",)
    date_hierarchy = "date"
    readonly_fields = ("date",)

    def get_operation_summ(self, obj):
        return f"{obj.operation.summ} {obj.operation.currency.code}"
    
    get_operation_summ.short_desciption = "Сумма операции"