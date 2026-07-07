from django.urls import path
from distribution import views

urlpatterns = [
    path('', views.home_view, name="home"),
    path('about/', views.about, name="about"),
    path('distribution/', views.distribution_view, name="distribution"),
    path('add_income/', views.add_income_view, name="add_income"),
    path('income_list/', views.income_list_view, name="income_list"),
    path('delete/<int:income_id>/', views.delete_income_view, name="delete")
]