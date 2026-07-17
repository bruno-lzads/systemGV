from rest_framework.permissions import BasePermission, SAFE_METHODS

from .roles import Roles
from .utils import get_user_groups, is_same_company, is_owner


class IsAdminOrOwner(BasePermission):
    """
    - Administradores ('admin'): Podem fazer tudo (CRUD completo) na sua empresa.
    - Encarregados ('ActiveUser'): Podem listar/ver detalhes, mas só atualizam o que for deles.
    """
    
    message = "Você não possui permissão."
    
    def has_permission(self, request, view):
        
        user = request.user
        
        if user.is_superuser:
            return True
        
        # Garante que o usuário esteja logado na API
        if not user.is_authenticated:
            return False
        
        # verificando se faz parte dos grupos permitidos no sistema
        user_groups = get_user_groups(user)
        return Roles.ADMIN in user_groups or Roles.ACTIVE_USER in user_groups or Roles.CLIENTE in user_groups
    
    def has_object_permission(self, request, view, obj):
        
        user = request.user
        
        if self._is_superuser(user):
            return True
        
        if not self._same_company(user, obj):
            return False
        
        groups = get_user_groups(user)
        
        if self._is_admin(groups):
            return True
        
        if self._is_active_user(groups):
            return self._active_user_permission(request, user, obj)
        
        return False
    
    def _is_superuser(self, user):
        return user.is_superuser
    
    def _same_company(self, user, obj):
        return is_same_company(user, obj)
    
    def _is_admin(self, groups):
        return Roles.ADMIN in groups
    
    def _is_active_user(self, groups):
        return Roles.ACTIVE_USER in groups
    
    def _active_user_permission(self, request, user, obj):

        if request.method in SAFE_METHODS:
            return True

        return is_owner(user, obj)


class IsCompanyAdmin(BasePermission):
    """
    Permite a ação apenas para administradores da empresa (grupo 'admin') ou superusuários.
    Usado em operações sensíveis, como o cadastro de novos usuários.
    """

    message = "Apenas administradores podem realizar esta ação."

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return Roles.ADMIN in get_user_groups(user)