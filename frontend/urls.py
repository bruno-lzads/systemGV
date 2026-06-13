from django.urls import path
from .views import *


app_name = 'frontend'


urlpatterns = [
    path('', login_view, name='login'),
    path('home-admin/', home_admin, name='home_admin'),
]