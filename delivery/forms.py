from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class LivreurCreationForm(UserCreationForm):
    """Formulaire de création d'un livreur dans l'admin."""

    first_name = forms.CharField(
        label='Prénom', max_length=150, required=True,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    last_name = forms.CharField(
        label='Nom', max_length=150, required=True,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    email = forms.EmailField(
        label='Email', required=True,
        widget=forms.EmailInput(attrs={'class': 'vTextField'})
    )
    phone = forms.CharField(
        label='Téléphone', max_length=20, required=True,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    city = forms.CharField(
        label='Ville', max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    commune = forms.CharField(
        label='Commune', max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    quartier = forms.CharField(
        label='Quartier', max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    address = forms.CharField(
        label='Adresse', required=False,
        widget=forms.Textarea(attrs={'class': 'vLargeTextField', 'rows': 2})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email',
                  'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Le profil est créé automatiquement par le signal
            # On met à jour le rôle et les infos
            profile = user.profile
            profile.role = 'livreur'
            profile.phone = self.cleaned_data.get('phone', '')
            profile.city = self.cleaned_data.get('city', '')
            profile.commune = self.cleaned_data.get('commune', '')
            profile.quartier = self.cleaned_data.get('quartier', '')
            profile.address = self.cleaned_data.get('address', '')
            profile.save()
        return user
