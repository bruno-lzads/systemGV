from .models import CustomUser, Company
from django import forms


class CreateCompanyForm(forms.ModelForm):
    name_company = forms.CharField(max_length=255, required=True, label='Nome da Empresa', widget=forms.TextInput(attrs={'placeholder': 'Ex: Empresa XYZ'}))
    password_confirm = forms.CharField(
        label='Confirme a Senha',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Confirme sua senha'}), 
        required=True)

    class Meta:
        model = CustomUser
        fields = ['email', 'password', 'password_confirm', 'name_company']
        labels = {
            'email': 'E-mail',
            'password': 'Senha',
        }
        widgets = {
            'password': forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': 'Digite sua senha'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'Digite seu e-mail'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for name, field in self.fields.items():
            if name == 'name_company':
                field.widget.attrs['class'] = 'form-control text-capitalize'
            else:
                field.widget.attrs['class'] = 'form-control'
    