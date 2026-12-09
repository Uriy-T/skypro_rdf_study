from rest_framework import generics, status
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import AllowAny
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from users.models import MainUser, Payments, Subscription
from users.serializers import (UsersRetrieveSerializer,
                               UsersCreateSerializer,
                               UsersUpdateSerializer,
                               PaymentsSerializer,
                               PaymentInitSerializer,
                               SubscriptionSerializer)

from users.services import pay_for_course


# Users CRUD________________
class CreateUserAPIView(generics.CreateAPIView):
    """
    Создание пользователя (регистрация).
    """

    serializer_class = UsersCreateSerializer
    queryset = MainUser.objects.all()
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={
            status.HTTP_201_CREATED: UsersCreateSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации данных',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера',
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ListUserAPIView(generics.ListAPIView):
    """
    Получение списка всех имеющихся пользователей и их данных.
    """

    serializer_class = UsersRetrieveSerializer
    queryset = MainUser.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: UsersRetrieveSerializer(many=True),
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SingleUserAPIView(generics.RetrieveAPIView):
    """
    Получение данных о конкретном пользователе.
    """

    serializer_class = UsersRetrieveSerializer
    queryset = MainUser.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: UsersRetrieveSerializer,
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Пользователь не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UpdateUserAPIView(generics.UpdateAPIView):
    """
    Обновление данных о конкретном пользователе.
    """

    serializer_class = UsersUpdateSerializer
    queryset = MainUser.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: UsersUpdateSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Пользователь не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def put(self, request, *args, **kwargs):  # Для PATCH продублируй для def patch
        return super().put(request, *args, **kwargs)


class DeleteUserAPIView(generics.DestroyAPIView):
    """
    Удаление конкретного пользователя.
    """

    queryset = MainUser.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_204_NO_CONTENT: 'Пользователь успешно удален',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Пользователь не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


# Payments CRUD ________________
class CreatePaymentAPIView(generics.CreateAPIView):
    """
    Регистрация платежа.
    """

    serializer_class = PaymentInitSerializer

    @swagger_auto_schema(
        responses={
            status.HTTP_201_CREATED: openapi.Response(
                description="Ссылка на оплату успешно создана",
                examples={"application/json": {"checkout_url": "https://checkout.stripe.com/..."}}
            ),
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course_id = serializer.validated_data.get('course_id')

        payment_url = pay_for_course(request.user, course_id)

        return Response({'payment_url': payment_url}, status=status.HTTP_201_CREATED)


class UserPaymentsListAPI(generics.ListAPIView):
    """
    Получение истории платежей
    - фильтруется по платежам за курс/урок курса и по типу средства платежа;
    - сортировка по дате платежа.
    """

    serializer_class = PaymentsSerializer
    queryset = Payments.objects.all()

    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ('payed_course', 'payed_lesson', 'payment_type')
    ordering_fields = ('payment_date',)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('payed_course', openapi.IN_QUERY, description="ID курса", type=openapi.TYPE_INTEGER),
            openapi.Parameter('payed_lesson', openapi.IN_QUERY, description="ID урока", type=openapi.TYPE_INTEGER),
            openapi.Parameter('payment_type', openapi.IN_QUERY, description="Тип оплаты (transfer, cash)",
                              type=openapi.TYPE_STRING),
            openapi.Parameter('ordering', openapi.IN_QUERY, description="Сортировка (например, -payment_date)",
                              type=openapi.TYPE_STRING),
        ],
        responses={
            status.HTTP_200_OK: PaymentsSerializer(many=True),
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SinglePaymentsAPI(generics.RetrieveAPIView):
    """
    Получение данных о конкретном платеже.
    """

    serializer_class = PaymentsSerializer
    queryset = Payments.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: PaymentsSerializer,
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Платеж не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UpdatePaymentAPIView(generics.UpdateAPIView):
    """
    Изменение данных о платеже.
    """

    serializer_class = PaymentsSerializer
    queryset = Payments.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: PaymentsSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации (например, неверная сумма)',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Платеж не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)


class DeletePaymentAPIView(generics.DestroyAPIView):
    """
    Удаление платежа.
    """

    queryset = Payments.objects.all()

    @swagger_auto_schema(
        responses={
            status.HTTP_204_NO_CONTENT: 'Платеж успешно удален',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Платеж не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


# Subscription CRUD________________

class CreateSubscriptionAPIView(generics.CreateAPIView):
    """
    Установка подписки на курс
    """
    serializer_class = SubscriptionSerializer
    queryset = Subscription.objects.all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @swagger_auto_schema(
        responses={
            status.HTTP_201_CREATED: SubscriptionSerializer,
            status.HTTP_400_BAD_REQUEST: 'Вы уже подписаны на этот курс или переданы неверные данные',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class DeleteSubscriptionAPIView(generics.DestroyAPIView):
    """
    Снятие подписки на курс
    """
    queryset = Subscription.objects.all()

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)

    @swagger_auto_schema(
        responses={
            status.HTTP_204_NO_CONTENT: 'Подписка успешно отменена',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Подписка не найдена (или принадлежит другому пользователю)',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
