from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test

from ..forms import CreateCompanyForm


def create_company(request):
    form = CreateCompanyForm()
    
    return render(request, 'pages/create_company.html', {'form': form})

