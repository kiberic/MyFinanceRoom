from django.urls import path
from tranzactions import views

urlpatterns = [
    path('transfer/', views.transfer_view, name="tranzaction_actions"),
    path('wallet/', views.wallet_view, name="wallet"),
    path('add_wallet/', views.add_wallet, name="add_wallet"),
    path('deposit/<int:wallet_id>/', views.deposit_wallet_view, name="deposit")
]