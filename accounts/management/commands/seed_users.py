
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create or update warehouse evaluation demo users"

    def handle(self, *args, **options):
        User = get_user_model()

        demo_users = [
            {
                "username_env": "EVAL_ADMIN_USERNAME",
                "password_env": "EVAL_ADMIN_PASSWORD",
                "default_username": "admin1",
                "email": "admin@example.com",
                "role": User.Role.ADMIN,
            },
            {
                "username_env": "EVAL_AUDITOR_USERNAME",
                "password_env": "EVAL_AUDITOR_PASSWORD",
                "default_username": "auditor1",
                "email": "auditor@example.com",
                "role": User.Role.AUDITOR,
            },
            {
                "username_env": "EVAL_TECHNICIAN_USERNAME",
                "password_env": "EVAL_TECHNICIAN_PASSWORD",
                "default_username": "technician1",
                "email": "technician@example.com",
                "role": User.Role.TECHNICIAN,
            },
        ]

        for item in demo_users:
            username = os.environ.get(
                item["username_env"],
                item["default_username"],
            )
            password = os.environ.get(item["password_env"])

            if not password:
                raise CommandError(
                    f"Missing environment variable: {item['password_env']}"
                )

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": item["email"],
                    "role": item["role"],
                    "is_active": True,
                },
            )

            user.email = item["email"]
            user.role = item["role"]
            user.is_active = True
            user.set_password(password)
            user.save()

            action = "Created" if created else "Updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{action}: {username} ({item['role']})"
                )
            )
