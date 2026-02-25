from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from products.models import Product, Category
from accounts.models import Profile
from orders.models import Order


# ─── Widgets helpers ───────────────────────────────────────
FORM_INPUT = {'class': 'admin-form-input'}
FORM_INPUT_PHONE = {'class': 'admin-form-input', 'placeholder': 'XX XX XX XX', 'inputmode': 'tel'}
FORM_SELECT = {'class': 'admin-form-select'}
FORM_TEXTAREA = {'class': 'admin-form-textarea', 'rows': 3}
FORM_CHECK = {'class': 'admin-form-check'}
FORM_FILE = {'class': 'admin-form-file'}


def _normalize_phone(raw):
    phone = raw.strip().replace(' ', '')
    if not phone:
        return phone
    if not phone.startswith('+'):
        phone = '+223' + phone
    return phone


# ═══════════════════════════════════════════════════════════
#  PRODUITS
# ═══════════════════════════════════════════════════════════

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category', 'name', 'slug', 'description', 'price', 'old_price',
            'image', 'image2', 'image3', 'stock', 'available', 'featured',
        ]
        widgets = {
            'category': forms.Select(attrs=FORM_SELECT),
            'name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Nom du produit'}),
            'slug': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'slug-du-produit'}),
            'description': forms.Textarea(attrs={**FORM_TEXTAREA, 'placeholder': 'Description du produit'}),
            'price': forms.NumberInput(attrs={**FORM_INPUT, 'placeholder': 'Prix en FCFA'}),
            'old_price': forms.NumberInput(attrs={**FORM_INPUT, 'placeholder': 'Ancien prix (optionnel)'}),
            'image': forms.ClearableFileInput(attrs=FORM_FILE),
            'image2': forms.ClearableFileInput(attrs=FORM_FILE),
            'image3': forms.ClearableFileInput(attrs=FORM_FILE),
            'stock': forms.NumberInput(attrs={**FORM_INPUT, 'min': 0}),
            'available': forms.CheckboxInput(attrs=FORM_CHECK),
            'featured': forms.CheckboxInput(attrs=FORM_CHECK),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False
        self.fields['old_price'].required = False
        self.fields['image2'].required = False
        self.fields['image3'].required = False


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'description', 'image', 'icon_class']
        widgets = {
            'name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Nom de la catégorie'}),
            'slug': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'slug-categorie'}),
            'description': forms.Textarea(attrs={**FORM_TEXTAREA, 'placeholder': 'Description'}),
            'image': forms.ClearableFileInput(attrs=FORM_FILE),
            'icon_class': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'ex: fas fa-couch'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False


# ═══════════════════════════════════════════════════════════
#  UTILISATEURS (Clients)
# ═══════════════════════════════════════════════════════════

class UserCreateForm(UserCreationForm):
    """Formulaire de création d'un utilisateur (client ou admin)."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={**FORM_INPUT, 'placeholder': 'Email'})
    )
    role = forms.ChoiceField(
        choices=Profile.ROLE_CHOICES,
        widget=forms.Select(attrs=FORM_SELECT),
        initial='client',
        label='Rôle'
    )
    phone = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs=FORM_INPUT_PHONE)
    )
    is_staff = forms.BooleanField(
        required=False, label='Staff (accès admin)',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    is_active = forms.BooleanField(
        required=False, initial=True, label='Compte actif',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': "Nom d'utilisateur"}),
            'first_name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Nom'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({**FORM_INPUT, 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({**FORM_INPUT, 'placeholder': 'Confirmer le mot de passe'})

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            return _normalize_phone(phone)
        return phone


class UserEditForm(forms.ModelForm):
    """Formulaire de modification d'un utilisateur."""
    role = forms.ChoiceField(
        choices=Profile.ROLE_CHOICES,
        widget=forms.Select(attrs=FORM_SELECT),
        label='Rôle'
    )
    phone = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs=FORM_INPUT_PHONE)
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={**FORM_TEXTAREA, 'placeholder': 'Adresse'})
    )
    commune = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Commune'})
    )
    quartier = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Quartier'})
    )
    city = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Ville'})
    )
    is_staff = forms.BooleanField(
        required=False, label='Staff (accès admin)',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    is_active = forms.BooleanField(
        required=False, label='Compte actif',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff']
        widgets = {
            'username': forms.TextInput(attrs=FORM_INPUT),
            'email': forms.EmailInput(attrs=FORM_INPUT),
            'first_name': forms.TextInput(attrs=FORM_INPUT),
            'last_name': forms.TextInput(attrs=FORM_INPUT),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            return _normalize_phone(phone)
        return phone


# ═══════════════════════════════════════════════════════════
#  PERSONNEL (Livreurs)
# ═══════════════════════════════════════════════════════════

class PersonnelCreateForm(UserCreationForm):
    """Formulaire de création d'un livreur."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={**FORM_INPUT, 'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=20, required=True,
        widget=forms.TextInput(attrs=FORM_INPUT_PHONE),
        label='Téléphone'
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={**FORM_TEXTAREA, 'placeholder': 'Adresse du livreur'}),
        label='Adresse'
    )
    commune = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Commune'}),
        label='Commune'
    )
    city = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Ville'}),
        label='Ville'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': "Nom d'utilisateur"}),
            'first_name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={**FORM_INPUT, 'placeholder': 'Nom'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({**FORM_INPUT, 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({**FORM_INPUT, 'placeholder': 'Confirmer le mot de passe'})

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            return _normalize_phone(phone)
        return phone


class PersonnelEditForm(forms.ModelForm):
    """Formulaire de modification d'un livreur."""
    phone = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs=FORM_INPUT_PHONE),
        label='Téléphone'
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs=FORM_TEXTAREA),
        label='Adresse'
    )
    commune = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs=FORM_INPUT),
        label='Commune'
    )
    city = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs=FORM_INPUT),
        label='Ville'
    )
    is_active = forms.BooleanField(
        required=False, label='Compte actif',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs=FORM_INPUT),
            'email': forms.EmailInput(attrs=FORM_INPUT),
            'first_name': forms.TextInput(attrs=FORM_INPUT),
            'last_name': forms.TextInput(attrs=FORM_INPUT),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            return _normalize_phone(phone)
        return phone


# ═══════════════════════════════════════════════════════════
#  COMMANDES
# ═══════════════════════════════════════════════════════════

class OrderAssignForm(forms.Form):
    """Assigner une commande à un livreur."""
    delivery_person = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role='livreur', is_active=True),
        widget=forms.Select(attrs=FORM_SELECT),
        label='Livreur',
        empty_label='-- Choisir un livreur --'
    )


class OrderStatusForm(forms.Form):
    """Modifier le statut d'une commande."""
    status = forms.ChoiceField(
        choices=Order.STATUS_CHOICES,
        widget=forms.Select(attrs=FORM_SELECT),
        label='Statut'
    )


class OrderCommercialValidateForm(forms.Form):
    """Commercial : valider, choisir le magasinier, et envoyer au magasin (facture, bon)."""
    facture_ok = forms.BooleanField(
        required=False, label='Facture OK',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    bon_ok = forms.BooleanField(
        required=False, label='Bon OK',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    assigned_magasinier = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role='magasinier', is_active=True),
        required=True,
        widget=forms.Select(attrs=FORM_SELECT),
        label='Assigner au magasinier',
        empty_label='-- Choisir un magasinier --'
    )


class OrderCommercialCancelForm(forms.Form):
    """Commercial : annuler la commande avec motif."""
    cancel_reason = forms.CharField(
        required=True, label='Motif d\'annulation',
        widget=forms.Textarea(attrs={**FORM_TEXTAREA, 'placeholder': 'Indiquez le motif (ex: produit indisponible)...'})
    )


class OrderMagasinierForm(forms.Form):
    """Magasinier : cocher facture/bon (sa propre case), fourni, puis assigner ou mettre sur page livreur."""
    facture_ok_magasinier = forms.BooleanField(
        required=False, label='Facture OK',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    bon_ok_magasinier = forms.BooleanField(
        required=False, label='Bon OK',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    fourni_ok = forms.BooleanField(
        required=False, label='Fourni par le magasin',
        widget=forms.CheckboxInput(attrs=FORM_CHECK)
    )
    action = forms.ChoiceField(
        choices=[
            ('', '-- Choisir une action --'),
            ('assign', 'Assigner à un livreur'),
            ('ready', 'Mettre sur la page livreur (disponible pour tous)'),
        ],
        required=False,
        widget=forms.Select(attrs=FORM_SELECT),
        label='Ensuite'
    )
    delivery_person = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role='livreur', is_active=True),
        required=False,
        widget=forms.Select(attrs=FORM_SELECT),
        label='Livreur',
        empty_label='-- Choisir un livreur --'
    )
