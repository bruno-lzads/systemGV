from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import (TokenObtainPairSerializer, TokenRefreshSerializer)
from django.contrib.auth.password_validation import validate_password
from django.db import transaction # Para garantir a atomicidade da operação de criação do usuário e da empresa
from django.core.exceptions import ValidationError
from django.contrib.auth.models import Group
from django.conf import settings

from .models import CustomUser, Company, UserProfile
from .roles import Roles


class CreateCompanySerializer(serializers.ModelSerializer):
    # Validações adicionais para os campos
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)
    name_company = serializers.CharField(write_only=True, required=True, 
                                        validators=[UniqueValidator(queryset=Company.objects.all(), 
                                                                    message="Este nome de empresa já está em uso.")])
    email = serializers.EmailField(required=True, validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="Este e-mail já está em uso.")])
    password_confirm = serializers.CharField(write_only=True, required=True,)

    class Meta:
        model = CustomUser
        fields = ['email', 'password', 'password_confirm', 'name_company', 'first_name', 'last_name']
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
    
    def validate_first_name(self, value):
        return value.strip().title()
    
    def validate_last_name(self, value):
        return value.strip().title()
    
    def validate_name_company(self, value):
        return value.strip()
        
        
    @transaction.atomic # Garante que a criação do usuário e da empresa seja atômica, ou seja, ou ambos são criados com sucesso ou nenhum é criado em caso de erro    
    def create(self, validated_data):
        validated_data.pop('password_confirm')  # Remove o campo de confirmação de senha, pois não é necessário para criar o usuário
        created_company = validated_data.pop('name_company')
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')
        
        new_company = Company.objects.create(name_company=created_company)
        
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            company=new_company
        )
        
        UserProfile.objects.create(
            user=user,
            full_name=f'{first_name} {last_name}'
        )
        
        # Adiciona o usuário ao grupo "Company Users"
        group, created = Group.objects.get_or_create(name='admin')
        user.groups.add(group)
        
        return user


class CreateUserSerializer(serializers.ModelSerializer):
    # Validações adicionais para os campos
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=True, validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="Este e-mail já está em uso.")])
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True, required=True)
    # Restrito aos grupos de papéis conhecidos pelo sistema de permissões
    group = serializers.PrimaryKeyRelatedField(
        queryset=Group.objects.filter(name__in=[Roles.ADMIN, Roles.ACTIVE_USER, Roles.CLIENTE]),
        write_only=True,
    )

    class Meta:
        model = CustomUser
        fields = ['email', 'password', 'password_confirm', 'first_name', 'last_name', 'group']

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

    def validate_first_name(self, value):
        return value.strip().title()

    def validate_last_name(self, value):
        return value.strip().title()

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('password_confirm')  # Remove o campo de confirmação de senha, pois não é necessário para criar o usuário
        group = validated_data.pop('group')
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')

        # A empresa nunca vem do cliente: é sempre a do usuário autenticado que está cadastrando,
        # evitando que alguém associe o novo usuário a outra empresa manipulando o payload.
        company = self.context['request'].user.company

        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            company=company,
        )

        UserProfile.objects.create(
            user=user,
            full_name=f'{first_name} {last_name}'
        )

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


class CookieTokenRefreshSerializer(TokenRefreshSerializer):
    refresh = None
    
    def validate(self, attrs):
        attrs['refresh'] = self.context['request'].COOKIES.get(
            settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH']
        )

        return super().validate(attrs)


class UserProfileSerializer(serializers.ModelSerializer):
    
    email = serializers.EmailField(source="user.email", read_only=True)
    company = serializers.CharField(source="user.company.name_company", read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['full_name', 'phone_number', 'photo', 'job_title', 'bio', 'department', 'birth_date', 'email', 'company']
        
    def validate_full_name(self, value):
        return value.strip().title()