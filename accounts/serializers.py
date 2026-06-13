from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from django.db import transaction # Para garantir a atomicidade da operação de criação do usuário e da empresa
from django.core.exceptions import ValidationError
from django.contrib.auth.models import Group

from .models import CustomUser, Company


class CreateCompanySerializer(serializers.ModelSerializer):
    # Validações adicionais para os campos
    name_company = serializers.CharField(write_only=True, required=True, 
                                        validators=[UniqueValidator(queryset=Company.objects.all(), 
                                                                    message="Este nome de empresa já está em uso.")])
    email = serializers.EmailField(required=True, validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="Este e-mail já está em uso.")])
    password_confirm = serializers.CharField(write_only=True, required=True,)

    class Meta:
        model = CustomUser
        fields = ['email', 'password', 'password_confirm', 'name_company']
        # extra_kwargs = {'password': {'write_only': True}}
        
    def validate(self, attrs):
        # Valida se as senhas coincidem
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "As senhas não coincidem."})
        
        # Valida se a senha é igual ao e-mail
        if attrs['password'] == attrs['email']:
            raise serializers.ValidationError({"password": "A senha não pode ser igual ao e-mail."})
        
        # Valida o comprimento mínimo da senha
        if len(attrs['password']) < 8:
            raise serializers.ValidationError({"password": "A senha deve conter pelo menos 8 caracteres."})
        
        # Valida a senha usando as validações do Django
        try:
            validate_password(attrs['password'])
        except ValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})
        
        return attrs
        
        
    @transaction.atomic # Garante que a criação do usuário e da empresa seja atômica, ou seja, ou ambos são criados com sucesso ou nenhum é criado em caso de erro    
    def create(self, validated_data):
        validated_data.pop('password_confirm')  # Remove o campo de confirmação de senha, pois não é necessário para criar o usuário
        created_company = validated_data.pop('name_company')
        
        new_company = Company.objects.create(name_company=created_company)
        
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            company=new_company
        )
        
        # Adiciona o usuário ao grupo "Company Users"
        group, created = Group.objects.get_or_create(name='admin')
        user.groups.add(group)
        
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod # Sobrescreve o método get_token para adicionar informações personalizadas ao token JWT
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Adiciona informações personalizadas ao token, se necessário
        token['email'] = user.email
        token['company_name'] = (
            user.company.name_company
            if user.company else None
        )
        token['groups'] = list(user.groups.values_list('name', flat=True))  # Adiciona os grupos do usuário ao token
        
        return token
    
    def validate(self, attrs):
        # Valida as credenciais (email e senha) do usuário e gera os tokens de acesso e atualização
        data = super().validate(attrs)
        
        # Adiciona informações personalizadas à resposta, se necessário
        data['user'] = {
            'email': self.user.email,
            'company_name': (
                self.user.company.name_company
                if self.user.company else None
            ),
            'groups': list(self.user.groups.values_list('name', flat=True)),  # Adiciona os grupos do usuário à resposta
        }
        
        return data