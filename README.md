# FAT – E-commerce Django

Projet e-commerce Django (FAT) : boutique en ligne, panier, commandes, livraison, back-office commercial et magasinier.

## Prérequis

- Python 3.10+
- pip

## Installation

```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Structure

- **core** : page d’accueil, contact, paramètres du site
- **accounts** : inscription, connexion, profils (client, livreur, commercial, magasinier)
- **products** : catalogue, recherche, favoris
- **cart** : panier
- **orders** : commandes
- **delivery** : espace livreur
- **administration** : back-office commercial et magasinier

## Licence

Projet personnel / formation.
