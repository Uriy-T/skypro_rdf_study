from rest_framework.serializers import ModelSerializer, SerializerMethodField
from courses.models import CourseModel, LessonModel
from courses.validators import VideoLinkValidator


class LessonSerializer(ModelSerializer):
    class Meta:
        model = LessonModel
        fields = '__all__'
        validators = [VideoLinkValidator(field='video_link')]


class CourseSerializer(ModelSerializer):
    lessons_count = SerializerMethodField(label='Количество уроков')
    subscription_status = SerializerMethodField(label='Статус подписки')
    lessons_list = LessonSerializer(
        many=True,
        read_only=True,
        source='lessons',
        label='Список уроков, входящих в курс'
    )

    class Meta:
        model = CourseModel
        fields = ['id',
                  'course_title',
                  'course_preview',
                  'description',
                  'subscription_status',
                  'lessons_count',
                  'lessons_list']

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_subscription_status(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False

        return obj.subscribers.filter(user_id=request.user.id).exists()
