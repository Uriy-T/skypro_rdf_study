from pathlib import Path
import json
from typing import Any

from django.core.management.base import BaseCommand
from django.db import connection
from configuration import SUBSCRIPTION_FIXTURE
from users.models import Subscription


def fixture_reader(path_to_fixture: Path) -> dict[str: Any]:
    with open(path_to_fixture, 'r', encoding='utf-8') as fixture:
        records = json.load(fixture)
    return records


class Command(BaseCommand):
    help = 'Очищает таблицу users_subscription и заполняет стартовым набором тестовых данных'

    def handle(self, *args, **kwargs):
        Subscription.objects.all().delete()

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE users_subscription RESTART IDENTITY CASCADE;")

        subscriptions_data = [subscription['fields'] for subscription in fixture_reader(SUBSCRIPTION_FIXTURE)]

        for subscription in subscriptions_data:
            new_subscription = Subscription.objects.create(
                user_id=subscription.get['user'],
                course_id=subscription.get['course']
            )

            self.stdout.write(self.style.SUCCESS(f'Подписка "{new_subscription.pk}" создана.'))
