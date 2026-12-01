
from django.db import transaction
from django.utils import timezone

from warehouse.models import (
    WarehouseLocation,
    Pallet,
    WarehouseActivity,
)


class NoAvailableLocation(Exception):
    pass


@transaction.atomic
def load_pallet(*, validated_data, performed_by):

    # Find the first available storage location.
    location = (
        WarehouseLocation.objects
        .filter(
            is_transfer_point=False,
            pallet__isnull=True
        )
        .order_by("row_number", "column_letter")
        .first()
    )

    if location is None:
        raise NoAvailableLocation(
            "No storage locations are available."
        )

    # Create the pallet and assign its location.
    pallet = Pallet.objects.create(
        **validated_data,
        location=location,
        status=Pallet.Status.LOADED,
        loaded_at=timezone.now(),
    )

    # Record who performed the operation.
    WarehouseActivity.objects.create(
        pallet=pallet,
        location=location,
        action=WarehouseActivity.Action.LOAD,
        performed_by=performed_by,
    )

    return pallet


class LocationNotFound(Exception):
    pass


class LocationNotOccupied(Exception):
    pass


@transaction.atomic
def unload_pallet(*, location_code, performed_by):
    try:
        location = (
            WarehouseLocation.objects
            .select_for_update()
            .get(location_code=location_code)
        )
    except WarehouseLocation.DoesNotExist:
        raise LocationNotFound(
            f"Location {location_code} does not exist."
        )

    if location.is_transfer_point:
        raise LocationNotOccupied(
            "The transfer point cannot be used for unloading."
        )

    try:
        pallet = location.pallet
    except Pallet.DoesNotExist:
        raise LocationNotOccupied(
            f"Location {location_code} is already empty."
        )

    if pallet.status != Pallet.Status.LOADED:
        raise LocationNotOccupied(
            f"Location {location_code} has no loaded pallet."
        )

    # Record the unloading activity before freeing the location.
    WarehouseActivity.objects.create(
        pallet=pallet,
        location=location,
        action=WarehouseActivity.Action.UNLOAD,
        performed_by=performed_by,
    )

    pallet.status = Pallet.Status.UNLOADED
    pallet.location = None
    pallet.unloaded_at = timezone.now()

    pallet.save(
        update_fields=[
            "status",
            "location",
            "unloaded_at",
            "updated_at",
        ]
    )

    return pallet