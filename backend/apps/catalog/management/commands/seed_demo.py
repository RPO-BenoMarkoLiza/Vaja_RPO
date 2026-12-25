"""Fill an empty development database with ESport demo data.

    python manage.py seed_demo            # categories, products, stores
    python manage.py seed_demo --users    # + demo customer, reviews, orders and (with DEBUG) a staff account

Safe to run repeatedly: rows are matched by slug/name and updated in place. Stock, passwords
and demo orders are only set the first time.
"""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q
from django.utils import timezone, translation

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Category, Product, Review
from apps.orders.models import Order, Payment
from apps.orders.services import advance_order, cancel_order, pay_order, place_order
from apps.stores.models import Store

# slug: (sl, en, es)
CATEGORIES = {
    'nogomet': ('Nogomet', 'Football', 'Fútbol'),
    'kosarka': ('Košarka', 'Basketball', 'Baloncesto'),
    'fitnes': ('Fitnes', 'Fitness', 'Fitness'),
    'tek': ('Tek', 'Running', 'Correr'),
    'pohodnistvo': ('Pohodništvo', 'Hiking', 'Senderismo'),
    'kolesarjenje': ('Kolesarjenje', 'Cycling', 'Ciclismo'),
}

# (category, sl name, en name, es name, sl description, en description, es description, image, price, stock)
# image: file name in frontend/slike/izdelki/
PRODUCTS = [
    ('nogomet', 'Nogometna žoga Pro', 'Pro football', 'Balón de fútbol Pro',
     'Žoga velikosti 5 za trening in tekme na travnatih igriščih.',
     'Size 5 ball for training and matches on grass pitches.',
     'Balón de talla 5 para entrenar y jugar partidos en campos de césped.', 'nogometna-zoga-pro.svg', '24.99', 40),
    ('nogomet', 'Nogometni čevlji Strike', 'Strike football boots', 'Botas de fútbol Strike',
     'Lahki čevlji s čepi za naravno travo.', 'Lightweight boots with studs for natural grass.',
     'Botas ligeras con tacos para césped natural.', 'nogometni-cevlji-strike.svg', '89.99', 15),
    ('nogomet', 'Vratarske rokavice Grip', 'Grip goalkeeper gloves', 'Guantes de portero Grip',
     'Rokavice z lateks dlanjo za zanesljiv oprijem.', 'Latex palm gloves for a secure grip.',
     'Guantes con palma de látex para un agarre seguro.', 'vratarske-rokavice-grip.svg', '29.99', 25),
    ('kosarka', 'Košarkarska žoga Street', 'Street basketball', 'Balón de baloncesto Street',
     'Vzdržljiva žoga za igro na prostem.', 'Durable ball for outdoor play.',
     'Balón resistente para jugar al aire libre.', 'kosarkarska-zoga-street.svg', '27.99', 30),
    ('kosarka', 'Košarkarski copati Jump', 'Jump basketball shoes', 'Zapatillas de baloncesto Jump',
     'Visoki copati z blažilnim podplatom.', 'High-top shoes with a cushioned sole.',
     'Zapatillas de caña alta con suela amortiguada.', 'kosarkarski-copati-jump.svg', '109.99', 12),
    ('kosarka', 'Košarkarski koš Home', 'Home basketball hoop', 'Canasta Home',
     'Nastavljiv koš za dvorišče.', 'Adjustable hoop for the backyard.',
     'Canasta ajustable para el patio.', 'kosarkarski-kos-home.svg', '149.00', 5),
    ('fitnes', 'Nastavljive uteži 20 kg', 'Adjustable dumbbells 20 kg', 'Mancuernas ajustables 20 kg',
     'Par uteži z nastavljivo težo od 2 do 20 kg.', 'Pair of dumbbells adjustable from 2 to 20 kg.',
     'Par de mancuernas con peso ajustable de 2 a 20 kg.', 'nastavljive-utezi-20-kg.svg', '119.99', 10),
    ('fitnes', 'Podloga za jogo', 'Yoga mat', 'Esterilla de yoga',
     'Nedrseča podloga debeline 6 mm.', 'Non-slip 6 mm mat.',
     'Esterilla antideslizante de 6 mm de grosor.', 'podloga-za-jogo.svg', '24.99', 50),
    ('fitnes', 'Elastični trakovi (set)', 'Resistance bands (set)', 'Bandas elásticas (set)',
     'Pet trakov različnih jakosti.', 'Five bands of different strengths.',
     'Cinco bandas de distinta resistencia.', 'elasticni-trakovi-set.svg', '19.99', 60),
    ('tek', 'Tekaški copati Air', 'Air running shoes', 'Zapatillas de running Air',
     'Udobni copati za vsakodnevni tek.', 'Comfortable shoes for daily runs.',
     'Zapatillas cómodas para correr a diario.', 'tekaski-copati-air.svg', '69.99', 35),
    ('tek', 'Tekaška majica DryFit', 'DryFit running shirt', 'Camiseta de running DryFit',
     'Zračna majica, ki hitro odvaja znoj.', 'Breathable shirt that wicks sweat.',
     'Camiseta transpirable que evacua rápidamente el sudor.', 'tekaska-majica-dryfit.svg', '22.99', 45),
    ('tek', 'Športna ura Pace', 'Pace sports watch', 'Reloj deportivo Pace',
     'Ura z GPS in merilnikom srčnega utripa.', 'Watch with GPS and heart-rate monitor.',
     'Reloj con GPS y pulsómetro.', 'sportna-ura-pace.svg', '179.00', 8),
    ('pohodnistvo', 'Pohodni nahrbtnik 30 l', 'Hiking backpack 30 l', 'Mochila de senderismo 30 l',
     'Nahrbtnik z dežno prevleko in hrbtnim sistemom.', 'Backpack with rain cover and back system.',
     'Mochila con funda para la lluvia y sistema de espalda.', 'pohodni-nahrbtnik-30-l.svg', '64.99', 20),
    ('pohodnistvo', 'Pohodni čevlji Trail', 'Trail hiking boots', 'Botas de senderismo Trail',
     'Vodoodporni čevlji za gorske poti.', 'Waterproof boots for mountain trails.',
     'Botas impermeables para senderos de montaña.', 'pohodni-cevlji-trail.svg', '129.99', 14),
    ('pohodnistvo', 'Pohodne palice', 'Trekking poles', 'Bastones de trekking',
     'Lahke aluminijaste palice, nastavljive dolžine.', 'Light adjustable aluminium poles.',
     'Bastones ligeros de aluminio de longitud ajustable.', 'pohodne-palice.svg', '39.99', 22),
    ('kolesarjenje', 'Kolesarska čelada Aero', 'Aero cycling helmet', 'Casco de ciclismo Aero',
     'Lahka čelada s prezračevanjem.', 'Lightweight ventilated helmet.',
     'Casco ligero con ventilación.', 'kolesarska-celada-aero.svg', '59.99', 18),
    ('kolesarjenje', 'Kolesarske rokavice', 'Cycling gloves', 'Guantes de ciclismo',
     'Rokavice z gelnimi blazinicami.', 'Gloves with gel padding.',
     'Guantes con almohadillas de gel.', 'kolesarske-rokavice.svg', '17.99', 40),
    ('kolesarjenje', 'Kolesarska luč LED', 'LED bike light', 'Luz LED para bicicleta',
     'Polnilni komplet sprednje in zadnje luči.', 'Rechargeable front and rear light set.',
     'Juego recargable de luz delantera y trasera.', 'kolesarska-luc-led.svg', '29.99', 33),
]

STORES = [
    ('ESport Novo mesto', 'Glavni trg 12', '8000', 'Novo mesto', '07 332 10 10',
     'Pon–Pet 8–20, Sob 8–14', '45.803500', '15.168900'),
    ('ESport Ljubljana BTC', 'Šmartinska cesta 152', '1000', 'Ljubljana', '01 585 20 20',
     'Pon–Sob 9–21', '46.066900', '14.543600'),
    ('ESport Maribor', 'Gosposka ulica 5', '2000', 'Maribor', '02 250 30 30',
     'Pon–Pet 8–19, Sob 8–13', '46.558000', '15.645700'),
]

DEMO_REVIEWS = [
    ('Nogometna žoga Pro', 5, 'Odlična žoga, drži obliko tudi po več treningih.'),
    ('Tekaški copati Air', 4, 'Zelo udobni, malo ožji v prstih.'),
    ('Pohodni nahrbtnik 30 l', 5, 'Prava velikost za enodnevne ture.'),
]

DEMO_ADDRESS = {'address': 'Ljubljanska cesta 15', 'postal_code': '8000', 'city': 'Novo mesto'}


def days_ago(days, hour, minute):
    return timezone.localtime().replace(hour=hour, minute=minute, second=0, microsecond=0) - timedelta(days=days)


def place_demo_order(user, payment_method, products):
    for name, quantity in products:
        CartItem.objects.create(user=user, product=Product.objects.get(name=name), quantity=quantity)
    # The order keeps the product names in the language of the customer.
    with translation.override('sl'):
        return place_order(user, {'full_name': 'Ana Novak', 'country': 'Slovenija', **DEMO_ADDRESS}, payment_method)


def set_past_times(order, *times):
    """Move the order into the past. `times` holds one time for each event in its history."""
    for event, time in zip(order.history.all(), times, strict=True):
        event.created_at = time
        event.save(update_fields=['created_at'])
    order.created_at = times[0]
    if order.cancelled_at:
        order.cancelled_at = times[-1]
    order.save(update_fields=['created_at', 'cancelled_at'])
    # Cash on delivery and a refund belong to the last step, a card is charged just after checkout.
    order.payments.update(created_at=times[-1])
    if order.payment_method == Order.PaymentMethod.CARD:
        order.payments.filter(status=Payment.Status.SUCCEEDED).update(created_at=times[0] + timedelta(minutes=4))


def create_demo_orders(user, staff):
    """Create one order for each stage that the demo shows, the oldest first."""
    card, cash = Order.PaymentMethod.CARD, Order.PaymentMethod.CASH_ON_DELIVERY

    # The customer has reviewed the products of the delivered order.
    delivered = place_demo_order(user, cash, [(name, 1) for name, _, _ in DEMO_REVIEWS])
    for status in (Order.Status.PROCESSING, Order.Status.SHIPPED, Order.Status.DELIVERED):
        advance_order(delivered, status, staff)
    set_past_times(delivered, days_ago(14, 18, 12), days_ago(13, 8, 40), days_ago(13, 14, 5), days_ago(11, 10, 26))

    cancelled = place_demo_order(user, card, [('Kolesarska luč LED', 1)])
    pay_order(cancelled, '4242424242424242')
    cancel_order(cancelled)
    set_past_times(cancelled, days_ago(8, 20, 31), days_ago(7, 7, 15))

    shipped = place_demo_order(user, card, [('Podloga za jogo', 1), ('Elastični trakovi (set)', 2)])
    pay_order(shipped, '4242424242424242')
    for status in (Order.Status.PROCESSING, Order.Status.SHIPPED):
        advance_order(shipped, status, staff)
    set_past_times(shipped, days_ago(3, 16, 48), days_ago(2, 9, 10), days_ago(1, 13, 35))

    placed = place_demo_order(user, card, [('Tekaška majica DryFit', 2)])
    set_past_times(placed, days_ago(1, 19, 22))


class Command(BaseCommand):
    help = 'Load ESport demo categories, products and stores (and optionally demo users, reviews and orders).'

    def add_arguments(self, parser):
        parser.add_argument('--users', action='store_true',
                            help='Also create the demo customer demo@esport.si with sample reviews and orders, '
                                 'and the staff account admin@esport.si when DEBUG is on.')

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for slug, (sl, en, es) in CATEGORIES.items():
            category, _ = Category.objects.update_or_create(slug=slug, defaults={
                'name': sl, 'name_sl': sl, 'name_en': en, 'name_es': es,
                'image': f'/marko-slike/{slug}.jpg'})
            categories[slug] = category

        for slug, sl, en, es, desc_sl, desc_en, desc_es, image, price, stock in PRODUCTS:
            values = {
                'category': categories[slug], 'name_sl': sl, 'name_en': en, 'name_es': es,
                'description': desc_sl, 'description_sl': desc_sl, 'description_en': desc_en,
                'description_es': desc_es, 'price': Decimal(price), 'is_active': True,
                'image': f'/slike/izdelki/{image}'}
            # An existing product keeps its stock, because orders have changed it.
            Product.objects.update_or_create(name=sl, defaults=values, create_defaults={**values, 'stock': stock})

        for name, address, postal_code, city, phone, hours, lat, lng in STORES:
            Store.objects.update_or_create(name=name, defaults={
                'address': address, 'postal_code': postal_code, 'city': city, 'phone': phone,
                'email': 'esport@gmail.com', 'opening_hours': hours,
                'latitude': Decimal(lat), 'longitude': Decimal(lng)})

        if options['users']:
            user, created = User.objects.get_or_create(username='demo@esport.si', defaults={
                'email': 'demo@esport.si', 'first_name': 'Ana', 'last_name': 'Novak',
                'phone': '040123456', **DEMO_ADDRESS})
            if created:
                user.set_password('DemoEsport2026!')
                user.save()
            for product_name, rating, comment in DEMO_REVIEWS:
                Review.objects.update_or_create(product=Product.objects.get(name=product_name), user=user,
                                                defaults={'rating': rating, 'comment': comment})
            staff = None
            no_staff_reason = 'DEBUG is off'
            if settings.DEBUG:
                staff_email = 'admin@esport.si'
                staff = User.objects.filter(Q(username=staff_email) | Q(email__iexact=staff_email)).first()
                if staff is None:
                    staff = User.objects.create_superuser(staff_email, staff_email, 'AdminEsport2026!')
                elif not staff.is_staff:
                    staff = None
                    no_staff_reason = f'the address {staff_email} is taken by another account'
            keep_as_is = user.cart_items.exists() or user.orders.exists()
            if not keep_as_is:
                create_demo_orders(user, staff)

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {len(CATEGORIES)} categories, {len(PRODUCTS)} products and {len(STORES)} stores.'))
        if options['users']:
            self.stdout.write(f'Demo customer: {user.username}, {len(DEMO_REVIEWS)} reviews.')
            if staff:
                self.stdout.write(f'Staff account: {staff.username}')
            else:
                self.stdout.write(self.style.WARNING(
                    f'Warning: {no_staff_reason}, so no staff account was created.'))
            if keep_as_is:
                self.stdout.write(f'Demo orders skipped: {user.username} already has cart items or orders.')
            else:
                self.stdout.write(f'Created {user.orders.count()} demo orders for {user.username}.')
