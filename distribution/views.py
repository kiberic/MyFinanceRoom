from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from .models import Category, ExpenseDistribution, Income
from tranzactions.models import Currency
from users.models import User
from tranzactions.models import Wallet
from .forms import IncomeForm
from decimal import Decimal

def home_view(request):
    user_id = request.session.get("user_id")
    try:
        user = User.objects.get(id=user_id)
        wallet = Wallet.objects.get(user=user)
    except User.DoesNotExist:
        messages.error(request, "Кошелёк не найден")
        return redirect("add_wallet")
    return render(request, "home.html", {"wallet" : wallet})

def about(request):
    return render(request, "about.html")

def income_list_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    incomes = Income.objects.filter(user_id=user_id)
    total_income = incomes.aggregate(total=Sum("amount"))["total"] or 0
    context = {
        "incomes" : incomes,
        "total_income" : total_income
    }
    return render(request, "income_list.html", context)

def add_income_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    try:
        user = User.objects.get(id=user_id)
        wallet = Wallet.objects.get(user=user)
    except Wallet.DoesNotExist:
        messages.error(request, "Кошелёк не найден")
        return redirect("add_income")
    
    if request.method == "POST":
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = user
            income.wallet = wallet
            currency = form.cleaned_data["currency"]

            if currency and currency != wallet.currency:
                messages.error(request, "Эта валюта не совпадает с валютой кошелька!")
                return redirect("add_income")
            
            income.save()
            messages.success(request, "Доход успешно добавлен")
            return redirect("income_list")
    else:
        form = IncomeForm()
    return render(request, "add_income.html", {"form" : form}) 

def delete_income_view(request, income_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    try:
        income = Income.objects.get(id=income_id, user_id=user_id)
    except Income.DoesNotExist:
        messages.error(request, "Доход не найден")
        return redirect("income_list")
    income.delete()
    messages.success(request, "Данные о доходе удалены!")
    return redirect("income_list")


def distribution_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
        
    try: 
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Пользователь не найден.")
        return redirect("login")
    
    try:
        cat_req = Category.objects.get(name="required")
    except Category.DoesNotExist:
        cat_req = Category.objects.create(name="required", coef=0.5)

    try:
        cat_var = Category.objects.get(name="variable")
    except Category.DoesNotExist:
        cat_var = Category.objects.create(name="variable", coef=0.3)

    try:
        cat_imp = Category.objects.get(name="impulsive")
    except Category.DoesNotExist:
        cat_imp = Category.objects.create(name="impulsive", coef=0.2)

    wallet = Wallet.objects.filter(user=user).first()
    distribution = []

    total_amount = float(wallet.balance) if wallet else 0.0
    months_count = 1

    if request.method == "POST":
        if not wallet:
            messages.error(request, "Ошибка. У вас нет кошелька, сначала добавьте его.")
            return redirect("distribution")

        try:
            req_amount = request.POST.get("amount", "").strip()
            if not req_amount:
                total_amount = float(wallet.balance) if wallet else 0.0
            else:
                total_amount = float(req_amount)

            req_months = request.POST.get("months_count", "").strip()
            months_count = int(req_months) if req_months else 1

            coef_required = int(request.POST.get("coef_required", 0))
            coef_variable = int(request.POST.get("coef_variable", 0))
            coef_impulsive = int(request.POST.get("coef_impulsive", 0))

            if months_count < 1 or months_count > 12:
                messages.error(request, "Минимальный срок - 1 месяц / Максимальный срок - 12 месяцев")
                total_amount = None
            elif coef_required + coef_variable + coef_impulsive != 100:
                messages.error(request, "Ошибка при введении процентов: сумма должна быть равна 100%!")
                total_amount = None
            else:
                cat_req.coef = coef_required / 100.0
                cat_var.coef = coef_variable / 100.0
                cat_imp.coef = coef_impulsive / 100.0
                cat_req.save()
                cat_var.save()
                cat_imp.save()

                categories = [cat_req, cat_var, cat_imp]
                for category in categories:
                    allocated = total_amount * category.coef
                    try:
                        expense = ExpenseDistribution.objects.get(user=user, category=category, wallet=wallet)
                        expense.amount = Decimal(str(round(allocated, 1)))
                        expense.months = months_count
                        expense.save()
                    except ExpenseDistribution.DoesNotExist:
                        ExpenseDistribution.objects.create(
                            user=user, 
                            wallet=wallet,
                            category=category,
                            amount=Decimal(str(round(allocated, 1))),
                            months=months_count
                        )

                messages.success(request, "Успешное распределение бюджета!")
        except (ValueError, TypeError):
            messages.error(request, "Введённые данные некорректны.")
            total_amount = None

    if total_amount is not None and total_amount > 0:
        categories = [cat_req, cat_var, cat_imp]
        for category in categories:
            allocated = total_amount * category.coef
            distribution.append({
                "name": category.get_name_display(),
                "coef": int(category.coef * 100),
                "allocated": round(allocated, 2)
            })

    context = {
        "total_amount": total_amount,
        "months_count": months_count,
        "coef_required": int(cat_req.coef * 100),
        "coef_variable": int(cat_var.coef * 100),
        "coef_impulsive": int(cat_imp.coef * 100),
        "balance_wallet": wallet.balance if wallet else 0,
        "distribution": distribution
    }
    return render(request, "distribution.html", context=context)