from django.urls import path
from users.apps import UsersConfig
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)
from users.views import (
    # USERS CBV
    CreateUserAPIView,
    ListUserAPIView,
    SingleUserAPIView,
    UpdateUserAPIView,
    DeleteUserAPIView,
    # PAYMENTS CBV
    CreatePaymentAPIView,
    SinglePaymentsAPI,
    UserPaymentsListAPI,
    UpdatePaymentAPIView,
    DeletePaymentAPIView,
    # SUBSCRIPTIONS CBV
    CreateSubscriptionAPIView,
    DeleteSubscriptionAPIView)
from users.webhooks import StripeWebhookView

app_name = UsersConfig.name

urlpatterns = [
    # User operations
    path('user/create', CreateUserAPIView.as_view(), name='create_user'),
    path('users/list/', ListUserAPIView.as_view(), name='list_users'),
    path('user/<int:pk>/', SingleUserAPIView.as_view(), name='single_user'),
    path('user/update/<int:pk>/', UpdateUserAPIView.as_view(), name='update_user'),
    path('user/delete/<int:pk>/', DeleteUserAPIView.as_view(), name='delete_user'),

    # Payments operations
    path('payment/create/', CreatePaymentAPIView.as_view(), name='create_payments'),
    path('payment/<int:pk>/', SinglePaymentsAPI.as_view(), name='single_payment'),
    path('payment/list/', UserPaymentsListAPI.as_view(), name='list_payments'),
    path('payment/update/<int:pk>/', UpdatePaymentAPIView.as_view(), name='update_payments'),
    path('payment/delete/<int:pk>/', DeletePaymentAPIView.as_view(), name='delete_payments'),

    # Tokens operations
    path('token/', TokenObtainPairView.as_view(), name='receive_token'),
    path('token/refresh', TokenRefreshView.as_view(), name='refresh_token'),

    # Subscription operations
    path('subscription/create', CreateSubscriptionAPIView.as_view(), name='create_subscription'),
    path('subscription/delete', DeleteSubscriptionAPIView.as_view(), name='delete_subscription'),

    # WebHook URL's
    path('webhooks/stripe/', StripeWebhookView.as_view(), name='stripe_webhook')

]
