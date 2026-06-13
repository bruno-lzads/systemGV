from rest_framework_simplejwt.authentication import JWTAuthentication
from django.conf import settings


class CustomJWTAuthentication(JWTAuthentication):
    """
    Customiza a autenticação JWT para usar cookies em vez de cabeçalhos de autorização.
    """
    def authenticate(self, request):
        header = self.get_header(request)
        
        if header is None:
            # Se não houver um token no cabeçalho, tente obter do cookie
            raw_token = request.COOKIES.get(settings.SIMPLE_JWT['AUTH_COOKIE'])
        else: 
            raw_token = self.get_raw_token(header)
        
        if raw_token is None:
            return None
        
        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token
