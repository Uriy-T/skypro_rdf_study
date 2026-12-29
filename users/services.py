import os
from dotenv import load_dotenv
import stripe

from django.shortcuts import get_object_or_404
from courses.models import CourseModel

load_dotenv()
stripe.api_key = os.getenv("STRIPE_API_KEY")


def create_stripe_product(course_title):
    """Создаем продукт в сервисе stripe."""
    product = stripe.Product.create(name=course_title)
    return product.id


def create_stripe_price(product_id, price):
    """Создаем цену продукта в stripe."""
    price_obj = stripe.Price.create(product=product_id, unit_amount=int(price * 100), currency="RUB")
    return price_obj.id


def create_checkout_session(price_id: str, user_id: int, course_id: int) -> str:
    """Создаем сессию на оплату."""
    session = stripe.checkout.Session.create(
        allowed_payment_method_types=["card"],
        line_items=[
            {
                "price": price_id,
                "quantity": 1,
            }
        ],
        mode="payment",
        success_url="http://localhost:8000/swagger/",
        cancel_url="http://localhost:8000/cancel/",
        metadata={
            "user_id": str(user_id),
            "course_id": str(course_id),
        },
    )
    return session.url


def pay_for_course(user, course_id):
    """Конвейер вызовов для осуществления оплаты за курс"""

    course = get_object_or_404(CourseModel, id=course_id)

    product_id = create_stripe_product(course.course_title)
    price_id = create_stripe_price(product_id, float(course.price))
    checkout_url = create_checkout_session(price_id, user.id, course.id)

    return checkout_url
