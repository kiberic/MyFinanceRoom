from django.shortcuts import render, redirect
from .models import User, Profile
from tranzactions.models import Wallet
from .forms import RegisterForm, EditForm
from django.contrib import messages
from django.contrib.auth.hashers import check_password


from django.shortcuts import render, redirect
from .models import User, Profile
from tranzactions.models import Wallet
from .forms import RegisterForm, EditForm
from django.contrib import messages
from django.contrib.auth.hashers import check_password


def register_view(request):
    if request.session.get("user_id"):
        return redirect("profile")
    
    if request.method == "POST":
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            phone = form.cleaned_data["phone"]
            
            if not (phone.startswith("+7") or phone.startswith("8")):
                messages.error(request, "Некорректный номер. Номер должен начинаться с +7 или с 8.")
                return render(request, "register.html", {"form": form})
                
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()

            avatar = request.FILES.get("avatar")
            Profile.objects.create(bio=user, avatar=avatar)
            
            messages.success(request, "Регистрация прошла успешно!")
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form" : form})


def edit_profile(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = User.objects.get(id=user_id)
    profile = Profile.objects.filter(bio=user).first()

    if request.method == "POST":
        form = EditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            fname = form.cleaned_data["fname"]
            lname = form.cleaned_data["lname"]
            phone = form.cleaned_data["phone"]
            age = form.cleaned_data["age"]

            if not fname.isalpha() or not lname.isalpha():
                messages.error(request, "Некорректное имя и фамилия. Разрешены только буквы.")
                return render(request, "edit.html", {"form": form})

            if not (phone.startswith("+7") or phone.startswith("8")):
                messages.error(request, "Некорректный номер телефона. Телефон начинается с +7 или с 8.")
                return render(request, "edit.html", {"form": form})

            if age <= 0 or age > 99:
                messages.error(request, "Возраст некорректный. Допустимый диапазон от 1 до 99 лет.")
                return render(request, "edit.html", {"form": form})

            user = form.save(commit=False)

            pwd = form.cleaned_data.get("password")
            if pwd:
                user.set_password(pwd)
            user.save()

            avatar = request.FILES.get("avatar")
            if profile:
                if avatar:
                    profile.avatar = avatar
                profile.save()
            else:
                Profile.objects.create(bio=user, avatar=avatar)

            messages.success(request, "Редактирование прошло успешно!")
            return redirect("profile")
    else:
        form = EditForm(instance=user)

    return render(request, "edit.html", {"form": form})


def login_view(request):
    if request.session.get("user_id"):
        return redirect("profile")
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        try: 
            user = User.objects.get(email=email)
            if check_password(password, user.password):
                request.session["is_auth"] = True
                request.session["email"] = user.email
                request.session["user_id"] = user.id
                return redirect("profile")
            
            messages.error(request, "Неверный пароль")
        except User.DoesNotExist:
            messages.error(request, "Пользователь не найден")
    return render(request, "login.html")

def account(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    try: 
        user = User.objects.get(id=user_id)
        wallet = Wallet.objects.filter(user=user).first()
    except User.DoesNotExist:
        request.session.flush()
        return redirect("register")
    except Exception as e:
        print(f"Ошибка в профиле: {e}")
        wallet = None

    return render(request, "profile.html", {
        "user": user, 
        "profile": user.profile,
        "wallet" : wallet
    })

def logout(request):
    request.session.flush()
    return redirect("login")

def delete_account(request):
    email = request.session.get("email")
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        messages.error(request, "Пользователь не найден")
        return redirect("login")
    request.session.flush()
    user.delete()
    return redirect("register")