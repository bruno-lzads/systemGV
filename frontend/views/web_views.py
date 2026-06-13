from django.shortcuts import render, redirect


def login_view(request):
    return render(request, 'pages/login.html')

def home_admin(request):
    return render(request, 'pages/home_admin.html',)
