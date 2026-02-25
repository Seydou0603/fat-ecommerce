from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User


def _normalize_phone(raw):
    """Normalise un numéro : supprime les espaces, ajoute +223 si absent."""
    phone = (raw or '').strip().replace(' ', '')
    if not phone:
        return phone
    if not phone.startswith('+'):
        phone = '+223' + phone
    return phone


class PhoneAuthBackend(ModelBackend):
    """
    Backend d'authentification par numéro de téléphone.
    Le client se connecte avec son téléphone + mot de passe.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        phone = username
        if phone is None:
            return None

        phone = _normalize_phone(phone)

        try:
            from .models import Profile
            profiles = Profile.objects.all()
            user = None
            for profile in profiles:
                if _normalize_phone(profile.phone) == phone:
                    user = profile.user
                    break

            if user is None:
                return None

            if user.check_password(password) and self.user_can_authenticate(user):
                return user

        except Exception:
            return None

        return None
