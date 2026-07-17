from django import forms
from django.contrib.auth.models import Group
from django.utils import timezone

from .models import CustomUser, UserProfile
from .roles import Roles


class CreateCompanyForm(forms.ModelForm):
    name_company = forms.CharField(max_length=255, required=True, label='Nome da Empresa', widget=forms.TextInput(attrs={'placeholder': 'Ex: Empresa XYZ'}))
    password_confirm = forms.CharField(
        label='Confirme a Senha',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Confirme sua senha'}), 
        required=True)

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'password', 'password_confirm', 'name_company']
        labels = {
            'email': 'E-mail',
            'password': 'Senha',
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
        }
        widgets = {
            'password': forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Digite sua senha'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'Digite seu e-mail'}),
            'first_name': forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': 'Ex: João'}),
            'last_name': forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': 'Ex: Silva'})
        }
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", "form-control")
            if name in ["name_company", "first_name", "last_name"]:
                field.widget.attrs["class"] += " text-capitalize"


class CreateUserForm(forms.ModelForm):
    # Somente exibição: preenchido via JS com a empresa do usuário logado
    # e mantido desabilitado, então nunca é enviado/aceito no submit.
    company = forms.CharField(
        label='Empresa',
        required=False,
        disabled=True,
        widget=forms.TextInput(attrs={'placeholder': 'Carregando...'}),
    )
    group = forms.ModelChoiceField(
        queryset=Group.objects.filter(name__in=[Roles.ADMIN, Roles.ACTIVE_USER, Roles.CLIENTE]),
        label='Perfil de Acesso',
        required=True,
        empty_label='Selecione um perfil...',
    )
    password_confirm = forms.CharField(
        label='Confirme a Senha',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Confirme a senha'}),
        required=True)

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'password', 'password_confirm', 'group', 'company']
        labels = {
            'email': 'E-mail',
            'password': 'Senha',
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
        }
        widgets = {
            'password': forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Digite a senha'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'Digite o e-mail'}),
            'first_name': forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': 'Ex: João'}),
            'last_name': forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': 'Ex: Silva'})
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['group'].label_from_instance = lambda obj: Roles.LABELS.get(obj.name, obj.name)

        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", "form-select" if name == "group" else "form-control")
            if name in ["first_name", "last_name"]:
                field.widget.attrs["class"] += " text-capitalize"


class ProfileForms(forms.ModelForm):

    class Meta:

        model = UserProfile
        fields = ["full_name","phone_number","birth_date","photo","bio","job_title","department",]
        labels = {
            "full_name": "Nome e Sobrenome",
            "phone_number": "Número de Contato",
            "job_title": "Cargo",
            "department": "Departamento",
            "birth_date": "Data de Nascimento"
        }
        widgets = {
            "photo": forms.FileInput(attrs={"hidden": True,"accept": "image/*"}),
            "phone_number": forms.TextInput(attrs={
                "placeholder": "(00) 00000-0000",
                "inputmode": "tel",
                "maxlength": "15",
            }),
            "birth_date": forms.DateInput(attrs={"type": "date"}),
            "bio": forms.Textarea(attrs={"rows": 4})
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Impede selecionar uma data de nascimento no futuro
        self.fields["birth_date"].widget.attrs["max"] = timezone.now().date().isoformat()

        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", "form-control")
            if name in ["full_name", "job_title", "department"]:
                field.widget.attrs["class"] += " text-capitalize"


