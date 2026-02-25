from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile


def _normalize_phone(raw):
    """Normalise un numéro : ajoute +223 si absent, supprime les espaces."""
    phone = raw.strip().replace(' ', '')
    if not phone:
        return phone
    if not phone.startswith('+'):
        phone = '+223' + phone
    return phone


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email (facultatif)'})
    )
    phone = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'XX XX XX XX',
            'inputmode': 'tel',
        }),
        label='Téléphone'
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'email', 'password1', 'password2']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Confirmer le mot de passe'})
        if 'username' in self.fields:
            del self.fields['username']

    def clean_phone(self):
        phone = _normalize_phone(self.cleaned_data.get('phone', ''))
        if not phone:
            raise forms.ValidationError('Le numéro de téléphone est obligatoire.')
        if Profile.objects.filter(phone=phone).exists():
            raise forms.ValidationError('Ce numéro de téléphone est déjà associé à un compte.')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        phone = _normalize_phone(self.cleaned_data.get('phone', ''))
        user.username = phone.replace('+', '')
        user.email = self.cleaned_data.get('email', '') or ''
        if commit:
            user.save()
            if hasattr(user, 'profile'):
                user.profile.phone = phone
                user.profile.save()
        return user


class LoginForm(forms.Form):
    """Formulaire de connexion par téléphone + mot de passe."""
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'XX XX XX XX',
            'autocomplete': 'tel',
            'inputmode': 'tel',
        }),
        label='Numéro de téléphone'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Mot de passe',
        }),
        label='Mot de passe'
    )

    def clean_phone(self):
        return _normalize_phone(self.cleaned_data.get('phone', ''))


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Prénom'})
    )
    last_name = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email (facultatif)'})
    )

    class Meta:
        model = Profile
        fields = ['phone', 'address', 'quartier', 'commune', 'city']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'XX XX XX XX',
                'inputmode': 'tel',
            }),
            'address': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Adresse', 'rows': 2}),
            'quartier': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Quartier'}),
            'commune': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Commune'}),
            'city': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ville'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.phone:
            phone = self.instance.phone.strip()
            if phone.startswith('+223'):
                self.initial['phone'] = phone[4:].strip()

    def clean_phone(self):
        return _normalize_phone(self.cleaned_data.get('phone', ''))
