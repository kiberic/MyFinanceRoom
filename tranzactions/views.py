from django.shortcuts import render, redirect
from .models import Currency, Operations, Comments, Wallet
from history_tranzactions.models import History
from django.contrib import messages
from django.db import transaction
from decimal import Decimal, InvalidOperation, DecimalException
from django.core.exceptions import ValidationError
from users.models import User
from .forms import TransferForm
from django.utils import timezone

def wallet_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    try:
        user = User.objects.filter(id=user_id).first()
        wallet = Wallet.objects.get(user=user)
    except Wallet.DoesNotExist:
        messages.error(request, "Кошелёк не найден...")
        return redirect("add_wallet")
    
    return render(request, "wallet.html", {"wallet": wallet})

def add_wallet(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    if request.method == "POST":
        currency_code = request.POST.get("currency")
        name = request.POST.get("name")
        balance = request.POST.get("balance", "").strip().replace(",", ".")

        if not balance:
            messages.error(request, "Это поле не может быть пустым")
            return redirect("add_wallet")
        try:
            balance = Decimal(balance)
            user = User.objects.get(id=user_id)
            currency = Currency.objects.get(code=currency_code)
            
            Wallet.objects.create(
                user=user,
                name=name,
                balance=balance,
                currency=currency
            )
            messages.success(request, "Кошелёк успешно добавлен!")
            return redirect("wallet") 

        except (DecimalException, ValueError, TypeError, ValidationError):
            messages.error(request, "Некорректный формат суммы.")
            return redirect("add_wallet")
        except Currency.DoesNotExist:
            messages.error(request, f"Валюта {currency_code} не найдена.")
            return redirect("add_wallet")
        except Exception as e:
            messages.error(request, f"Ошибка при создании: {e}")
            return redirect("add_wallet")

    currencies = Currency.objects.all()
    return render(request, "add_wallet.html", {"currencies": currencies}) 


def edit_wallet(request, wallet_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    try:
        user = User.objects.get(id=user_id)
        wallet = Wallet.objects.get(id=wallet_id, user=user)
    except (User.DoesNotExist, Wallet.DoesNotExist):
        messages.error(request, "Кошелёк или пользователь не найден")
        return redirect("wallet")

    if request.method == "POST":
        currency_code = request.POST.get("currency")
        name = request.POST.get("name")

        try:
            currency = Currency.objects.get(code=currency_code)
            wallet.name = name
            wallet.currency = currency
            wallet.save()
            messages.success(request, "Кошелёк успешно отредактирован!")
            return redirect("wallet")
        except Currency.DoesNotExist:
            messages.error(request, "Данная валюта не поддерживается")

    currencies = Currency.objects.all()
    return render(request, "edit_wallet.html", {
        "wallet": wallet,
        "currencies": currencies
    })

def deposit_wallet_view(request, wallet_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    try: 
        wallet = Wallet.objects.get(id=wallet_id, user_id=user_id)
    except Wallet.DoesNotExist:
        messages.error(request, "Кошелёк не найден...")
        return redirect("wallet")
    
    if request.method == "POST":
        summ_dep = request.POST.get("summ")
        currency_code = request.POST.get("currency")

        try:
            summ_dep = Decimal(summ_dep)
            if summ_dep <= 0:
                messages.error(request, "Сумма должна быть больше нуля.")
                return redirect("deposit", wallet_id=wallet_id)
            if summ_dep > 300_000:
                messages.error(request, "Сумма не должна достигать больше 300 000")
                return redirect("deposit", wallet_id=wallet_id)

            if wallet.currency.code != currency_code:
                messages.error(request, "Валюта не совпадает с валютой кошелька")
                return redirect("deposit", wallet_id=wallet_id)
            
            wallet.balance += summ_dep
            wallet.save()

            messages.success(request, "Баланс пополнен!")
            return redirect("wallet")
        except InvalidOperation:
            messages.error(request, "Сумма некорректная.")
            return redirect("deposit")
    
    return render(request, "deposit.html", {"wallet": wallet})


def transfer_view(request):
    try:
        user_id = request.session.get("user_id")
        wallet = Wallet.objects.get(user_id=user_id)
    except Wallet.DoesNotExist:
        messages.error(request, "Кошелек не найден")
    
    sender = wallet.user
    if request.method == "POST":
        form = TransferForm(request.POST)
        if form.is_valid():
            summ = form.cleaned_data["summ"]
            phone = form.cleaned_data["phone"]
            fname = form.cleaned_data["fname"]
            currency = form.cleaned_data["currency"]
            comment = form.cleaned_data["comment"]

            with transaction.atomic():
                if wallet.balance < summ:
                    messages.error(request, "На кошельке не хватает средств для перевода")
                    return redirect("tranzaction_actions")
                if currency and currency != wallet.currency:
                    messages.warning(request, "Валюта не совпадает с валютой кошелька")
                    return redirect("tranzaction_actions")
                if not (phone.startswith("+7") or phone.startswith("8")):
                    messages.error(request, "Номер некорректный. Он начинается с +7 или же с 8")
                    return redirect("tranzaction_actions")
                if not fname.capitalize().isalpha():
                    messages.error(request, "Имя должно состоять только из букв.")
                    return redirect("tranzaction_actions")
                wallet.balance -= summ
                wallet.save()

                operation = Operations.objects.create(
                    user=sender,
                    summ=summ,
                    currency=currency,
                    description="Перевод",
                    type="transfer",
                    date=timezone.now().date()
                )

                History.objects.create(
                    user=sender,
                    operation=operation,
                    number=History.objects.filter(user=sender).count() + 1
                )

                if comment:
                    Comments.objects.create(
                        user=sender,
                        operation=operation,
                        description=comment
                    )

            messages.success(request, "Перевод прошел!")
            return redirect("wallet")
    else:
        form = TransferForm()

    return render(request, "tranzaction_actions.html", {"form": form})