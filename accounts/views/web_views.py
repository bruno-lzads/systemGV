from django.shortcuts import render

from ..forms import CreateCompanyForm


def create_company(request):
    form = CreateCompanyForm()
    
    return render(request, 'pages/create_company.html', {'form': form})

