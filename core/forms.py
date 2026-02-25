from django import forms
from .models import ContactMessage


def _normalize_phone(raw):
    phone = raw.strip().replace(' ', '')
    if not phone:
        return phone
    if not phone.startswith('+'):
        phone = '+223' + phone
    return phone


class ContactForm(forms.ModelForm):
    """Formulaire de contact avec validation et widgets stylés."""

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Votre nom complet',
                'autocomplete': 'name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'votre@email.com',
                'autocomplete': 'email',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'XX XX XX XX',
                'autocomplete': 'tel',
                'inputmode': 'tel',
            }),
            'subject': forms.Select(attrs={
                'class': 'form-input',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Décrivez votre demande en quelques mots...',
                'rows': 5,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['phone'].required = False
        self.fields['subject'].required = False
        for field in self.fields:
            if self.fields[field].required:
                self.fields[field].label = f"{self.fields[field].label} *"

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            return _normalize_phone(phone)
        return phone
