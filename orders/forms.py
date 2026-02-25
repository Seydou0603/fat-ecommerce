from django import forms
from .models import Order


def _normalize_phone(raw):
    phone = raw.strip().replace(' ', '')
    if not phone:
        return phone
    if not phone.startswith('+'):
        phone = '+223' + phone
    return phone


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'email', 'address', 'quartier',
                  'commune', 'city', 'additional_info']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Nom complet'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'XX XX XX XX',
                'inputmode': 'tel',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input', 'placeholder': 'votre@email.com (facultatif)'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-input', 'placeholder': 'Adresse complète de livraison',
                'rows': 2
            }),
            'quartier': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Quartier'
            }),
            'commune': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Commune'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Ville'
            }),
            'additional_info': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Instructions spéciales, repères pour la livraison... (optionnel)',
                'rows': 2
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = False
        self.fields['phone'].required = True
        if self.instance and self.instance.pk and self.instance.phone:
            phone = self.instance.phone.strip()
            if phone.startswith('+223'):
                self.initial['phone'] = phone[4:].strip()

    def clean_phone(self):
        return _normalize_phone(self.cleaned_data.get('phone', ''))
