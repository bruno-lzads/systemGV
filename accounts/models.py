import hashlib
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """
        Cria e salva um usuário comum com o e-mail e senha informados.
        """
        if not email:
            raise ValueError('O e-mail é obrigatório para cadastrar um usuário.')
        
        # Normaliza o e-mail (transforma o domínio em minúsculas)
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password) # Criptografa a senha
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Cria e salva um Superuser com o e-mail e senha informados.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser precisa ter is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser precisa ter is_superuser=True.')

        return self.create_user(email, password, **extra_fields)    


class CustomUser(AbstractUser):
    company = models.ForeignKey('Company', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    username = None
    email = models.EmailField(unique=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    
    def __str__(self):
        return f"{self.email} - {self.company.name_company if self.company else 'No Company'}"


class Company(models.Model):
    name_company = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)
    logo_company = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    trade_name = models.CharField(max_length=255, blank=True)
    email_company = models.EmailField(blank=True)
    phone_company = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name_company


class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    photo = models.ImageField(upload_to='user_photos/', blank=True, null=True)
    job_title = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    department = models.CharField(max_length=230, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return self.full_name
    
    
    @property
    def avatar(self):
        if self.photo:
            return bool(self.photo)
        return None
    
    @property
    def initials(self):
        if not self.full_name:
            return "?"

        names = self.full_name.strip().split()

        if len(names) == 1:
            return names[0][0].upper()

        return f"{names[0][0]}{names[-1][0]}".upper()
    
    @property
    def avatar_color(self):
        colors = [
            "#2563EB",
            "#059669",
            "#DC2626",
            "#EA580C",
            "#7C3AED",
            "#0891B2",
            "#BE123C",
            "#CA8A04",
        ]

        name = self.full_name or "User"

        h = hashlib.md5(name.encode()).hexdigest()

        return colors[int(h, 16) % len(colors)]