from django.urls import path

from .views.web_views import login_view, home_admin, edit_profile, create_user


app_name = 'frontend'


urlpatterns = [
    path('', login_view, name='login'),
    path('home-admin/', home_admin, name='home_admin'),
    path('edit-profile/', edit_profile, name='edit_profile'),
    path('usuarios/criar/', create_user, name='create_user'),
]