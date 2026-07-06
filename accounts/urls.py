from django.urls import include, path

from accounts.views.web_views import *
from accounts.views.api_views import *


app_name = 'accounts'

urlpatterns = [
    # Web views
    path('create-company/', create_company, name='create_company'),
    

    # API endpoints
    path('api/v1/create-company/', CreateCompanyViewSet.as_view()),
    path('auth/login/', LoginCookieView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', CookieTokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', LogoutCookieView.as_view(), name='token_logout'),
    path('home-admin/', HomeAdminView.as_view(), name='home_api'),
]