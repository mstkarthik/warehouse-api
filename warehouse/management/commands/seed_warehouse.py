
from django.core.management.base import BaseCommand
from warehouse.models import WarehouseLocation, Shuttle


class Command(BaseCommand):
    help = "Create the initial warehouse locations and shuttle"

    def handle(self, *args, **options):

        columns = ["A", "B", "C", "D", "E"]

        created_locations = 0

        for row in range(1, 6):
            for column in columns:

                location_code = f"{column}{row}"

                location, created = WarehouseLocation.objects.get_or_create(
                    location_code=location_code,
                    defaults={
                        "row_number": row,
                        "column_letter": column,
                        "is_transfer_point": location_code == "A1",
                    },
                )

                if created:
                    created_locations += 1

                # Ensure A1 is always identified as the transfer point.
                elif location.is_transfer_point != (location_code == "A1"):
                    location.is_transfer_point = location_code == "A1"
                    location.save(update_fields=["is_transfer_point"])

        shuttle, shuttle_created = Shuttle.objects.get_or_create(
            shuttle_identifier="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 100,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Warehouse seeding completed. "
                f"{created_locations} new locations created."
            )
        )

        if shuttle_created:
            self.stdout.write(
                self.style.SUCCESS("Initial shuttle created.")
            )
        else:
            self.stdout.write("Shuttle already exists; existing data preserved.")
