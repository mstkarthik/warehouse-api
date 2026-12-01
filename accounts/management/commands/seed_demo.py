
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Seed the complete warehouse evaluation environment"

    def handle(self, *args, **options):
        self.stdout.write("Seeding warehouse locations and shuttle...")
        call_command("seed_warehouse")

        self.stdout.write("Creating demo users...")
        call_command("seed_users")

        self.stdout.write("Creating occupancy history...")
        call_command("seed_occupancy_history")

        self.stdout.write(
            self.style.SUCCESS("Warehouse demo environment is ready.")
        )
