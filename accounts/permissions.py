from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrEncarregadoReadOnly(BasePermission):
    """
    - Administradores ('admin'): Podem fazer tudo (CRUD completo) na sua empresa.
    - Encarregados ('ActiveUser'): Podem listar/ver detalhes, mas só atualizam o que for deles.
    """
    
    def has_permission(self, request, view):
        if request.user.is_superuser:
            return True
        
        # Garante que o usuário esteja logado na API
        if not request.user.is_authenticated:
            return False
        
        if request.user.is_superuser:
            return True
        
        # verificando se faz parte dos grupos permitidos no sistema
        user_groups = request.user.groups.values_list('name', flat=True)
        return 'admin' in user_groups or 'ActiveUser' in user_groups
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        
        # Verifica se existe um obj chamado "company". Se sim, verifica se o usuário logado não pertence aquela empresa
        if hasattr(obj, 'company') and obj.company != request.user.company:
            return False
        
        user_groups = request.user.groups.values_list('name', flat=True)
        print(user_groups)
        
        # Se for admin, tem passe livre no sistema
        if 'admin' in user_groups:
            return True
        
        if 'ActiveUser' in user_groups:
            # métodos de leitura segura (GET, HEAD, OPTIONS)
            if request.method in SAFE_METHODS:
                return True
            
            if hasattr(obj, 'encarregado'):
                return obj.encarregado == request.user
            
        return False