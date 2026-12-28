from pathlib import Path
import json
from typing import Any

from django.core.management.base import BaseCommand
from django.db import connection
from configuration import USES_FIXTURE
from users.models import MainUser


def fixture_reader(path_to_fixture: Path) -> dict[str:Any]:
    with open(path_to_fixture, "r", encoding="utf-8") as fixture:
        records = json.load(fixture)
    return records


class Command(BaseCommand):
    help = "Очищает таблицу users_mainuser и заполняет стартовым набором тестовых данных"

    def handle(self, *args, **kwargs):
        MainUser.objects.all().delete()

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE users_mainuser RESTART IDENTITY CASCADE;")

        for user in fixture_reader(USES_FIXTURE):
            pk = user["pk"]
            fields = user["fields"]

            new_user, created = MainUser.objects.update_or_create(
                id=pk,
                defaults={
                    "username": fields["username"],
                    "email": fields.get("email", ""),
                    "is_active": fields.get("is_active", True),
                    "is_staff": fields.get("is_staff", False),
                    "is_superuser": fields.get("is_superuser", False),
                },
            )

            if created:
                new_user.set_password(fields.get("password", "test_password"))
                new_user.save()

            action = "создан" if created else "обновлён"
            self.stdout.write(self.style.SUCCESS(f'Пользователь "{new_user.username}" (id={new_user.pk}) {action}.'))
