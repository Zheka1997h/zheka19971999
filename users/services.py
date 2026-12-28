"""
Сервисные функции для работы со Stripe API.
"""
import stripe
from django.conf import settings


stripe.api_key = settings.STRIPE_SECRET_KEY


def create_stripe_product(name: str, description: str = '') -> str:
    """Создаёт продукт в Stripe. Возвращает ID продукта."""
    product = stripe.Product.create(name=name, description=description)
    return product.id


def create_stripe_price(product_id: str, amount_kopecks: int, currency: str = 'rub') -> str:
    """Создаёт цену в Stripe. amount_kopecks — сумма в копейках."""
    price = stripe.Price.create(
        product=product_id,
        unit_amount=amount_kopecks,
        currency=currency,
    )
    return price.id


def create_checkout_session(price_id: str, success_url: str, cancel_url: str, metadata: dict = None) -> dict:
    """Создаёт Checkout Session. Возвращает dict с id и url."""
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='payment',
        success_url=success_url,
        cancel_url=cancel_url,
        metadata=metadata or {},
    )
    return {'id': session.id, 'url': session.url}


def retrieve_checkout_session(session_id: str) -> dict:
    """Получает данные о сессии по ID."""
    session = stripe.checkout.Session.retrieve(session_id)
    return {
        'id': session.id,
        'status': session.payment_status,
        'amount_total': session.amount_total,
        'currency': session.currency,
    }


def create_payment_in_stripe(product_name: str, amount_rubles, success_url: str, cancel_url: str, metadata: dict = None) -> dict:
    """Высокоуровневая функция: продукт → цена → сессия."""
    amount_kopecks = int(float(amount_rubles) * 100)

    product_id = create_stripe_product(name=product_name, description=f'Оплата на сумму {amount_rubles} руб.')
    price_id = create_stripe_price(product_id=product_id, amount_kopecks=amount_kopecks)
    session_data = create_checkout_session(
        price_id=price_id,
        success_url=success_url,
        cancel_url=cancel_url,
        metadata=metadata,
    )

    return {
        'stripe_product_id': product_id,
        'stripe_price_id': price_id,
        'stripe_session_id': session_data['id'],
        'payment_link': session_data['url'],
    }

############python manage.py test lms