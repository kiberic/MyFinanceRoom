from django.urls import path
from history_tranzactions import views

urlpatterns = [
    path('all/', views.all_history, name="all_history"),
    path('detail/<int:number>/', views.history_detail, name="detail"),
    path('clear/', views.clear_history, name="clear")
]