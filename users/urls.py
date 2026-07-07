from django.urls import path
from users import views

urlpatterns = [
    path('register/', views.register_view, name="register"),
    path('login/', views.login_view, name="login"),
    path('profile/', views.account, name="profile"),
    path('logout/', views.logout, name="logout"),
    path('delete/', views.delete_account, name="delete"),
    path('edit/', views.edit_profile, name="edit")
]