from django.shortcuts import render, redirect
from tranzactions.models import Operations, Comments
from users.models import User
from django.contrib import messages

def all_history(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Пользователь не найден")
        return redirect("login")
    
    operations = Operations.objects.filter(user=user).order_by("-date")
    return render(request, "all_history.html", {"operations" : operations})

def history_detail(request, number):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    try:
        user = User.objects.get(id=user_id)
        operation = Operations.objects.get(id=number, user=user) 
        comments = Comments.objects.filter(operation=operation)
    except User.DoesNotExist:
        return redirect("login")
    except Operations.DoesNotExist:
        messages.error(request, "Операция не найдена")
        return redirect("all_history")

    return render(request, "detail.html", {
        "operation" : operation, 
        "comments" : comments,
        "number" : number
    })

def clear_history(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    if request.method == "POST":
        operations = Operations.objects.filter(user_id=user_id)

        if operations.exists():
            operations.delete()
            messages.success(request, "История успешно очищена!")
        else:
            messages.info(request, "Ваша история транзакций уже пустая")
        return redirect("wallet")
    
    return redirect("wallet")