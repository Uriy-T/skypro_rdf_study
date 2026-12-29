from pathlib import Path
import json
from typing import Any

from django.core.management.base import BaseCommand
from django.db import connection
from configuration import COURSES_FIXTURE

from courses.models import CourseModel


def fixture_reader(path_to_fixture: Path) -> dict[str:Any]:
    with open(path_to_fixture, "r", encoding="utf-8") as fixture:
        records = json.load(fixture)
    return records


class Command(BaseCommand):
    help = "Очищает таблицу courses_coursemodel и заполняет стартовым набором тестовых данных"

    def handle(self, *args, **kwargs):
        CourseModel.objects.all().delete()

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE courses_coursemodel RESTART IDENTITY CASCADE;")

        for course in fixture_reader(COURSES_FIXTURE):
            pk = course["pk"]
            fields = course["fields"]

            new_course, created = CourseModel.objects.update_or_create(
                id=pk,
                defaults={
                    "course_title": fields["course_title"],
                    "course_preview": fields.get("course_preview", ""),
                    "description": fields.get("description", ""),
                    "price": fields.get("price", ""),
                },
            )

            action = "создан" if created else "обновлён"
            self.stdout.write(self.style.SUCCESS(f'Курс "{new_course.course_title}" (id={new_course.pk}) {action}.'))
