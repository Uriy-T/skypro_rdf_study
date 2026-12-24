from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
import stripe
from django.conf import settings
from rest_framework.views import APIView
from django.contrib.auth import get_user_model

from courses.models import CourseModel
from users.models import Payments, Subscription


class StripeWebhookView(APIView):
    """Веб хук, который слушает интернет на предмет
     поступления запросов от сервиса Stripe"""

    authentication_classes = []
    permission_classes = []

    @csrf_exempt
    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        event = None

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return HttpResponse(status=400)
        except stripe.error.SignatureVerificationError:
            return HttpResponse(status=400)

        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']


            user_id = session['metadata']['user_id']
            course_id = session['metadata']['course_id']
            amount_total = session['amount_total'] / 100

            User = get_user_model()
            user = User.objects.get(id=user_id)
            course = CourseModel.objects.get(id=course_id)

            Payments.objects.create(
                user=user,
                payed_course=course,
                payed_sum=amount_total,
                payment_type=Payments.PaymentTypes.TRANSFER
            )

            Subscription.objects.get_or_create(user=user, course=course)

        return HttpResponse(status=200)