
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class WarehouseLocation(models.Model):

    class Column(models.TextChoices):
        A = "A", "A"
        B = "B", "B"
        C = "C", "C"
        D = "D", "D"
        E = "E", "E"

    location_code = models.CharField(max_length=2, unique=True)
    row_number = models.PositiveSmallIntegerField()
    column_letter = models.CharField(max_length=1, choices=Column.choices)

    is_transfer_point = models.BooleanField(default=False)

    class Meta:
        ordering = ["row_number", "column_letter"]
        constraints = [
            models.UniqueConstraint(
                fields=["row_number", "column_letter"],
                name="unique_warehouse_grid_position",
            ),
            models.CheckConstraint(
                condition=models.Q(row_number__gte=1) &
                          models.Q(row_number__lte=5),
                name="valid_warehouse_row",
            ),
        ]

    def __str__(self):
        return self.location_code


class Pallet(models.Model):

    class Status(models.TextChoices):
        LOADED = "LOADED", "Loaded"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)

    product_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    destination = models.CharField(max_length=150)

    # One location can have at most one pallet.
    # Setting this to NULL when unloaded frees the location.
    location = models.OneToOneField(
        WarehouseLocation,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pallet",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.LOADED,
    )

    loaded_at = models.DateTimeField(null=True, blank=True)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.pallet_number} - {self.product_name}"


class Shuttle(models.Model):

    class Status(models.TextChoices):
        IDLE = "IDLE", "Idle"
        BUSY = "BUSY", "Busy"
        MAINTENANCE = "MAINTENANCE", "Maintenance"

    shuttle_identifier = models.CharField(max_length=50, unique=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDLE,
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.shuttle_identifier


class WarehouseActivity(models.Model):

    class Action(models.TextChoices):
        LOAD = "LOAD", "Load"
        UNLOAD = "UNLOAD", "Unload"

    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="activities",
    )

    location = models.ForeignKey(
        WarehouseLocation,
        on_delete=models.PROTECT,
        related_name="activities",
    )

    action = models.CharField(
        max_length=10,
        choices=Action.choices,
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="warehouse_activities",
    )

    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-performed_at"]

    def __str__(self):
        return f"{self.action} - {self.pallet.pallet_number}"

class WarehouseDailySnapshot(models.Model):
    snapshot_date = models.DateField(unique=True)
    occupied_count = models.PositiveSmallIntegerField()
    free_count = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["snapshot_date"]

    def __str__(self):
        return (
            f"{self.snapshot_date}: "
            f"{self.occupied_count} occupied, "
            f"{self.free_count} free"
        )