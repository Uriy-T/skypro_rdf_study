from rest_framework.viewsets import ModelViewSet
from rest_framework import generics, status
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator
from drf_yasg import openapi

from courses.models import CourseModel, LessonModel
from courses.paginators import CoursesPagination, LessonsPagination
from courses.serializers import CourseSerializer, LessonSerializer
from users.permissions import StudyMaterialsPermission
from courses.tasks import send_update_notification


# Courses CRUD
class CoursesViewSet(ModelViewSet):
    """
    CRUD операции для работы с курсами
    """
    serializer_class = CourseSerializer
    queryset = CourseModel.objects.all()
    permission_classes = [StudyMaterialsPermission]
    pagination_class = CoursesPagination

    pagination_params = [
        openapi.Parameter('page', openapi.IN_QUERY, description='Номер страницы', type=openapi.TYPE_INTEGER),
        openapi.Parameter('page_size', openapi.IN_QUERY, description='Количество объектов на страницу',
                          type=openapi.TYPE_INTEGER)
    ]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        course = serializer.save()
        subscribers = course.subscribers.select_related('user').all()
        emails = [subscriber.user.email for subscriber in subscribers if subscriber.user.email]

        if emails:
            send_update_notification.delay(
                course_title=course.course_title,
                subscribers_emails=emails
            )

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return CourseModel.objects.none()

        groups = user.groups.values_list('name', flat=True)

        if 'Модератор' in groups:
            return CourseModel.objects.all()
        if 'Преподаватель' in groups:
            return CourseModel.objects.filter(owner=user)
        return CourseModel.objects.none()

    @swagger_auto_schema(
        responses={
            status.HTTP_201_CREATED: CourseSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации данных',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        manual_parameters=pagination_params,
        responses={
            status.HTTP_200_OK: CourseSerializer(many=True),
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен (нет прав)',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: CourseSerializer,
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Курс не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: CourseSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации данных',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Курс не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        responses={
            status.HTTP_204_NO_CONTENT: 'Курс успешно удален',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Курс не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


# Lessons CRUD
class CreateLessonsAPIView(generics.CreateAPIView):
    """
    Создание урока
    """
    serializer_class = LessonSerializer
    queryset = LessonModel.objects.all()
    permission_classes = [StudyMaterialsPermission]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @swagger_auto_schema(
        responses={
            status.HTTP_201_CREATED: LessonSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@method_decorator(name='get', decorator=swagger_auto_schema(tags=['lesson']))
class ListLessonsAPIView(generics.ListAPIView):
    """
    Получение списка всех уроков с фильтрацией по курсу и по владельцу.
    """
    serializer_class = LessonSerializer
    permission_classes = [StudyMaterialsPermission]
    pagination_class = LessonsPagination

    def get_queryset(self):
        course_id = self.kwargs.get('pk')
        queryset = LessonModel.objects.filter(course_bind=course_id)

        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()

        groups = set(user.groups.values_list('name', flat=True))

        if 'Модератор' in groups:
            return queryset

        if 'Преподаватель' in groups:
            return queryset.filter(owner=user)

        return queryset.none()

    @swagger_auto_schema(
        tags=['lesson'],  # Твой кастомный тег для группировки
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Номер страницы", type=openapi.TYPE_INTEGER),
            openapi.Parameter('page_size', openapi.IN_QUERY, description="Количество объектов на страницу", type=openapi.TYPE_INTEGER),
        ],
        responses={
            status.HTTP_200_OK: LessonSerializer(many=True),
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Курс не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SingleLessonAPIView(generics.RetrieveAPIView):
    """
    Получение конкретного урока
    """
    serializer_class = LessonSerializer
    queryset = LessonModel.objects.all()
    permission_classes = [StudyMaterialsPermission]

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: LessonSerializer,
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен',
            status.HTTP_404_NOT_FOUND: 'Урок не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UpdateLessonAPIView(generics.UpdateAPIView):
    """
    Обновление конкретного урока
    """
    serializer_class = LessonSerializer
    queryset = LessonModel.objects.all()
    permission_classes = [StudyMaterialsPermission]

    @swagger_auto_schema(
        responses={
            status.HTTP_200_OK: LessonSerializer,
            status.HTTP_400_BAD_REQUEST: 'Ошибка валидации данных',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен (вы не автор)',
            status.HTTP_404_NOT_FOUND: 'Урок не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def put(self, request, *args, **kwargs):  # Или patch
        return super().put(request, *args, **kwargs)


class DeleteLessonAPIView(generics.DestroyAPIView):
    """
    Удаление конкретного урока
    """
    queryset = LessonModel.objects.all()
    permission_classes = [StudyMaterialsPermission]

    @swagger_auto_schema(
        responses={
            status.HTTP_204_NO_CONTENT: 'Урок успешно удален',
            status.HTTP_401_UNAUTHORIZED: 'Неавторизованный доступ',
            status.HTTP_403_FORBIDDEN: 'Доступ запрещен (вы не автор)',
            status.HTTP_404_NOT_FOUND: 'Урок не найден',
            status.HTTP_500_INTERNAL_SERVER_ERROR: 'Внутренняя ошибка сервера'
        }
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
