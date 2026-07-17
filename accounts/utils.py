from django.contrib.auth.models import Group


def get_user_groups(user):
    """
    Retorna todos os grupos do usuário como um set.
    """
    
    return set(user.groups.values_list('name', flat=True))

def is_same_company(user, obj):
    """
    Verificando se o objeto pertence à mesma empresa do usuário
    Caso o model não possua o atributo company, considera permitido
    """
    
    company = getattr(obj, "company", None)
    
    if company is None:
        return True
    
    return company == user.company

def is_owner(user, obj, owner_field="encarregado"):
    """
    Verificando se o usuário é dono do objeto
    """
    owner = getattr(obj, owner_field, None)
    
    if owner is None:
        return False
    
    return owner == user