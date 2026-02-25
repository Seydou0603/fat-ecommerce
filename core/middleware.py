import logging
from django.db import OperationalError, InterfaceError
from django.shortcuts import render

logger = logging.getLogger(__name__)


class DatabaseConnectionMiddleware:
    """
    Intercepte les erreurs de connexion à la base de données
    et affiche une page 503 au lieu d'une erreur 500 brute.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.get_response(request)
            return response
        except (OperationalError, InterfaceError) as e:
            logger.error('Erreur de connexion à la base de données : %s', e)
            return render(request, '503.html', status=503)

    def process_exception(self, request, exception):
        if isinstance(exception, (OperationalError, InterfaceError)):
            logger.error('Erreur DB interceptée : %s', exception)
            return render(request, '503.html', status=503)
        return None
