import stripe
from django.conf import settings

# 32.2 передаем секретный API-ключ Stripe из настроек проекта
stripe.api_key = settings.STRIPE_API_KEY


# 32.2 сервисная функция создания продукта в системе Stripe
def create_stripe_product(product_name):
    product = stripe.Product.create(name=product_name)
    return product.id


# 32.2 сервисная функция создания цены в системе Stripe (сумма переводится в копейки умножением на 100)
def create_stripe_price(amount, product_id):
    price = stripe.Price.create(
        currency='rub',
        unit_amount=int(amount * 100),
        product=product_id,
    )
    return price.id


# 32.2 сервисная функция создания сессии оплаты в Stripe и получения ID сессии и ссылки на оплату
def create_stripe_session(price_id):
    session = stripe.checkout.Session.create(
        success_url='http://127.0.0',
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='payment',
    )
    return session.id, session.url


# 32.2 сервисная функция получения данных и статуса сессии оплаты по её идентификатору в Stripe (доп,задание)
def retrieve_stripe_session(session_id):
    session = stripe.checkout.Session.retrieve(session_id)
    return {
        'session_id': session.id,
        'status': session.status,
        'payment_status': session.payment_status,
        'amount_total': session.amount_total / 100 if session.amount_total else 0,
        'currency': session.currency,
    }
