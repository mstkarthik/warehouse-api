
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from warehouse.models import (
    WarehouseDailySnapshot,
    WarehouseLocation,
    Pallet,
)


class Command(BaseCommand):
    help = "Creates reproducible seven-day warehouse occupancy history."

    def handle(self, *args, **options):
        today = timezone.localdate()

        total_locations = WarehouseLocation.objects.filter(
            is_transfer_point=False
        ).count()

        # Illustrative occupied counts for the previous six days.
        # These are sample history, not actual reconstructed activity.
        sample_occupied_counts = [6, 8, 7, 9, 10, 8]

        for days_ago, occupied in zip(
            range(6, 0, -1),
            sample_occupied_counts,
        ):
            snapshot_date = today - timedelta(days=days_ago)

            WarehouseDailySnapshot.objects.get_or_create(
                snapshot_date=snapshot_date,
                defaults={
                    "occupied_count": occupied,
                    "free_count": total_locations - occupied,
                },
            )

        # Today's snapshot is calculated from the actual database.
        current_occupied = Pallet.objects.filter(
            status=Pallet.Status.LOADED,
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        current_free = total_locations - current_occupied

        WarehouseDailySnapshot.objects.update_or_create(
            snapshot_date=today,
            defaults={
                "occupied_count": current_occupied,
                "free_count": current_free,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Seven days of occupancy history created successfully."
            )
        )
