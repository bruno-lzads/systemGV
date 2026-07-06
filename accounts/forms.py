from .models import CustomUser, Company
from django import forms


class CreateCompanyForm(forms.ModelForm):
    # first_name = forms.CharField(max_length=150, required=True, label="Nome")
    # last_name = forms.CharField(max_length=150, required=True, label="Sobrenome")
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
            if name == 'name_company' or name == 'first_name' or name == 'last_name':
                field.widget.attrs['class'] = 'form-control text-capitalize'
            else:
                field.widget.attrs['class'] = 'form-control'
    