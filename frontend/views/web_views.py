from django.shortcuts import render, redirect
from accounts.forms import ProfileForms, CreateUserForm


def login_view(request):
    return render(request, 'pages/login.html')

def home_admin(request):
    return render(request, 'pages/home_admin.html', {'page_title': 'Dashboard'})

def edit_profile(request):
    form = ProfileForms()
    return render(request, 'pages/edit_profile.html', {'form': form, 'page_title': 'Meu Perfil'})

def create_user(request):
    form = CreateUserForm()
    return render(request, 'pages/create_user.html', {'form': form, 'page_title': 'Cadastrar Usuário'})

