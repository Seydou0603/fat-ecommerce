"""
Script to seed the database with demo categories and products.
Run: python manage.py shell < seed_data.py
Or:  python seed_data.py  (with Django setup)
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fat_project.settings')

# Add the project directory to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

django.setup()

from products.models import Category, Product

print("Création des catégories...")

categories_data = [
    {
        'name': 'Mobilier',
        'slug': 'mobilier',
        'description': 'Canapés, tables, chaises, armoires et tout le mobilier pour votre intérieur.',
        'icon_class': 'fas fa-couch',
    },
    {
        'name': 'Accessoires',
        'slug': 'accessoires',
        'description': 'Coussins, miroirs, cadres, vases et objets décoratifs.',
        'icon_class': 'fas fa-gem',
    },
    {
        'name': 'Textiles',
        'slug': 'textiles',
        'description': 'Rideaux, tapis, nappes, draps et linge de maison.',
        'icon_class': 'fas fa-scroll',
    },
    {
        'name': 'Électroménager',
        'slug': 'electromenager',
        'description': 'Réfrigérateurs, machines à laver, climatiseurs et plus.',
        'icon_class': 'fas fa-blender',
    },
]

for cat_data in categories_data:
    cat, created = Category.objects.get_or_create(
        slug=cat_data['slug'],
        defaults=cat_data,
    )
    status = "Créée" if created else "Existante"
    print(f"  {status}: {cat.name}")

# Get categories
mobilier = Category.objects.get(slug='mobilier')
accessoires = Category.objects.get(slug='accessoires')
textiles = Category.objects.get(slug='textiles')
electro = Category.objects.get(slug='electromenager')

print("\nCréation des produits...")

products_data = [
    # Mobilier
    {
        'category': mobilier,
        'name': 'Canapé 3 places Luxe',
        'slug': 'canape-3-places-luxe',
        'description': 'Canapé 3 places en tissu premium avec coussins moelleux. Design moderne et confortable, parfait pour votre salon. Structure en bois massif, revêtement en tissu résistant.',
        'price': 450000,
        'old_price': 550000,
        'featured': True,
    },
    {
        'category': mobilier,
        'name': 'Table à manger en bois massif',
        'slug': 'table-manger-bois-massif',
        'description': 'Table à manger rectangulaire en bois massif d\'acajou. Finition vernie. Peut accueillir 6 à 8 personnes. Élégante et robuste.',
        'price': 280000,
        'old_price': 350000,
        'featured': True,
    },
    {
        'category': mobilier,
        'name': 'Armoire 3 portes avec miroir',
        'slug': 'armoire-3-portes-miroir',
        'description': 'Armoire spacieuse avec 3 portes dont une avec miroir intégré. Nombreux rangements intérieurs : étagères, tiroirs et penderie.',
        'price': 320000,
        'featured': True,
    },
    {
        'category': mobilier,
        'name': 'Lit Queen Size Modern',
        'slug': 'lit-queen-size-modern',
        'description': 'Lit queen size au design moderne avec tête de lit rembourrée en simili cuir. Sommier à lattes inclus. Dimensions : 160x200 cm.',
        'price': 380000,
        'old_price': 450000,
        'featured': True,
    },
    {
        'category': mobilier,
        'name': 'Chaise de bureau ergonomique',
        'slug': 'chaise-bureau-ergonomique',
        'description': 'Chaise de bureau ergonomique avec accoudoirs réglables, support lombaire et appui-tête. Roulettes silencieuses. Idéale pour le télétravail.',
        'price': 95000,
        'old_price': 120000,
        'featured': False,
    },
    {
        'category': mobilier,
        'name': 'Meuble TV design',
        'slug': 'meuble-tv-design',
        'description': 'Meuble TV moderne avec rangements fermés et ouverts. Finition bois et blanc laqué. Longueur 180cm. Passage des câbles intégré.',
        'price': 175000,
        'featured': True,
    },
    # Accessoires
    {
        'category': accessoires,
        'name': 'Miroir décoratif doré',
        'slug': 'miroir-decoratif-dore',
        'description': 'Grand miroir mural avec cadre doré au design élégant. Diamètre 80cm. Parfait pour agrandir visuellement votre pièce.',
        'price': 65000,
        'old_price': 85000,
        'featured': True,
    },
    {
        'category': accessoires,
        'name': 'Lot de 3 vases modernes',
        'slug': 'lot-3-vases-modernes',
        'description': 'Set de 3 vases en céramique de différentes tailles. Design minimaliste et épuré. Coloris blanc mat. Parfaits pour vos fleurs ou comme décoration.',
        'price': 35000,
        'featured': False,
    },
    {
        'category': accessoires,
        'name': 'Horloge murale industrielle',
        'slug': 'horloge-murale-industrielle',
        'description': 'Horloge murale au style industriel. Cadran en métal avec chiffres romains. Diamètre 60cm. Mouvement silencieux.',
        'price': 28000,
        'featured': False,
    },
    {
        'category': accessoires,
        'name': 'Ensemble cadres photos',
        'slug': 'ensemble-cadres-photos',
        'description': 'Set de 8 cadres photos de différentes tailles pour créer un mur galerie. Cadres en bois noir et naturel. Fixations murales incluses.',
        'price': 42000,
        'old_price': 55000,
        'featured': True,
    },
    # Textiles
    {
        'category': textiles,
        'name': 'Rideaux occultants velours',
        'slug': 'rideaux-occultants-velours',
        'description': 'Paire de rideaux occultants en velours. Dimensions : 140x260cm chacun. Bloque 95% de la lumière. Disponible en plusieurs coloris.',
        'price': 55000,
        'old_price': 70000,
        'featured': True,
    },
    {
        'category': textiles,
        'name': 'Tapis berbère tissé main',
        'slug': 'tapis-berbere-tisse-main',
        'description': 'Magnifique tapis berbère tissé à la main avec motifs traditionnels. 100% coton naturel. Dimensions : 200x300cm.',
        'price': 125000,
        'featured': True,
    },
    {
        'category': textiles,
        'name': 'Lot de coussins décoratifs',
        'slug': 'lot-coussins-decoratifs',
        'description': 'Set de 4 coussins décoratifs 45x45cm avec housses amovibles. Motifs géométriques tendance. Garnissage moelleux inclus.',
        'price': 32000,
        'featured': False,
    },
    {
        'category': textiles,
        'name': 'Parure de lit complète',
        'slug': 'parure-lit-complete',
        'description': 'Parure de lit complète pour lit 2 personnes : housse de couette, drap, 2 taies d\'oreiller. Coton 200 fils. Lavable en machine.',
        'price': 48000,
        'old_price': 62000,
        'featured': False,
    },
    # Électroménager
    {
        'category': electro,
        'name': 'Réfrigérateur 2 portes',
        'slug': 'refrigerateur-2-portes',
        'description': 'Réfrigérateur 2 portes avec congélateur. Capacité 320L. Classe énergétique A+. Froid ventilé. Silencieux et économique.',
        'price': 385000,
        'old_price': 450000,
        'featured': True,
    },
    {
        'category': electro,
        'name': 'Machine à laver automatique 8kg',
        'slug': 'machine-laver-8kg',
        'description': 'Machine à laver automatique 8kg avec 15 programmes de lavage. Essorage 1200 tours/min. Écran LED. Départ différé.',
        'price': 275000,
        'featured': True,
    },
    {
        'category': electro,
        'name': 'Climatiseur Split 12000 BTU',
        'slug': 'climatiseur-split-12000',
        'description': 'Climatiseur split inverter 12000 BTU. Froid et chaud. Télécommande incluse. Silencieux (19dB). Idéal pour pièces de 20-30m².',
        'price': 225000,
        'old_price': 280000,
        'featured': False,
    },
    {
        'category': electro,
        'name': 'Mixeur blender professionnel',
        'slug': 'mixeur-blender-professionnel',
        'description': 'Blender professionnel 1500W avec bol en verre 2L. 6 lames en acier inoxydable. 5 vitesses + fonction pulse.',
        'price': 45000,
        'featured': False,
    },
]

for prod_data in products_data:
    product, created = Product.objects.get_or_create(
        slug=prod_data['slug'],
        defaults=prod_data,
    )
    status = "Créé" if created else "Existant"
    print(f"  {status}: {product.name}")

print(f"\nTerminé ! {Category.objects.count()} catégories et {Product.objects.count()} produits en base.")
