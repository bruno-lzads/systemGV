from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.conf import settings

from ..permissions import IsAdminOrOwner, IsCompanyAdmin
from ..serializers import (
    CreateCompanySerializer,
    CreateUserSerializer,
    CustomTokenObtainPairSerializer,
    CookieTokenRefreshSerializer,
    UserProfileSerializer,
)


class CreateCompanyViewSet(CreateAPIView):
    serializer_class = CreateCompanySerializer
    permission_classes = [AllowAny]  # Permite acesso a qualquer usuário, autenticado ou não


class CreateUserViewSet(CreateAPIView):
    serializer_class = CreateUserSerializer
    permission_classes = [IsCompanyAdmin]  # Somente administradores da empresa podem cadastrar novos usuários


class LoginCookieView(TokenObtainPairView):
    """
    Recebe as credenciais, gera os tokens, injeta-os em HTTP-only cookies 
    e responde com os dados públicos do usuário no JSON.
    """
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]  # Permite acesso a qualquer usuário, autenticado ou não
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            acess_token = response.data.get('access')
            refresh_token = response.data.get('refresh')
            
            # Remove os tokens do corpo da resposta para não expô-los no JSON
            response.data.pop('access', None)
            response.data.pop('refresh', None)
            
            # Injeta os tokens em cookies HTTP-only
            response.set_cookie(
                key=settings.SIMPLE_JWT['AUTH_COOKIE'],
                value=acess_token,
                expires=settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'],
                secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
                httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
                samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
            )
            
            # Opcionalmente, você pode também definir o cookie de refresh token
            response.set_cookie(
                key=settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH'],
                value=refresh_token,
                expires=settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'],
                secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
                httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
                samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
            )   
        
        return response


class CookieTokenRefreshView(TokenRefreshView):
    serializer_class = CookieTokenRefreshSerializer
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            acess_token = response.data.get('access')
            refresh_token = response.data.get('refresh')
            
            # Remove os tokens do corpo da resposta para não expô-los no JSON
            # response.data.pop('access', None)
            # response.data.pop('refresh', None)
            
            # Injeta os tokens em cookies HTTP-only
            response.set_cookie(
                key=settings.SIMPLE_JWT['AUTH_COOKIE'],
                value=acess_token,
                expires=settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'],
                secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
                httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
                samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
            )
            
            if refresh_token:
                response.set_cookie(
                    key=settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH'],
                    value=refresh_token,
                    expires=settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'],
                    secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
                    httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
                    samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
                )
            
            response.data = {
                "detail": "Token renovado com sucesso."
            }
        
        return response


class LogoutCookieView(APIView):
    """
    Pega o Refresh token do cookie, joga na Blacklist do banco de dados
    e deleta os cookies de acesso e refresh do usuário.
    """
    permission_classes = [IsAuthenticated]  # Somente usuários autenticados podem acessar esta view
    
    def post(self, request, *args, **kwargs):
        # Recupera o refresh token do guardado no cookie
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH'])
        
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()  # Adiciona o token à blacklist do banco de dados (Invalidação real no servidor)
            except TokenError:
                pass # Caso o token seja inválido ou já tenha sido invalidado, apenas ignore
            
        # Prepara a resposta de logout e limpa os cookies do navegador
        response = Response({"detail": "Logout bem-sucedido."}, status=status.HTTP_200_OK)
        response.delete_cookie(settings.SIMPLE_JWT['AUTH_COOKIE'])
        response.delete_cookie(settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH'])
        
        return response


class HomeAdminView(APIView):
    permission_classes = [IsAdminOrOwner]
    
    def get(self, request, *args, **kwargs):
        user = request.user
        return Response({
            "message": f"Bem-vindo à área administrativa, {user.email}!",
            "company": user.company.name_company if user.company else None,
            "groups": list(user.groups.values_list('name', flat=True)),
        }, status=status.HTTP_200_OK)


class UserProfileView(RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        user = self.request.user
        return user.profile
