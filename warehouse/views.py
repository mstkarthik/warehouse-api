from django.db import IntegrityError

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import WarehouseLocation
from .serializers import WarehouseLocationSerializer
from accounts.permissions import IsTechnicianOrAdmin

from .models import WarehouseLocation
from .serializers import (
    WarehouseLocationSerializer,
    PalletLoadSerializer,
    ShuttleSerializer,
)

from datetime import timedelta
from django.utils import timezone

from accounts.permissions import IsAuditorOrAdmin
from .models import WarehouseLocation, Pallet, WarehouseDailySnapshot

from .services.pallet_service import (
    load_pallet,
    NoAvailableLocation,
)

from .serializers import PalletUnloadSerializer
from .services.pallet_service import (
    load_pallet,
    unload_pallet,
    NoAvailableLocation,
    LocationNotFound,
    LocationNotOccupied,
)

from .models import WarehouseLocation, Shuttle
from .serializers import WarehouseActivitySerializer
from .models import WarehouseActivity

class WarehouseMapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = WarehouseLocation.objects.select_related(
            "pallet"
        ).all()

        serializer = WarehouseLocationSerializer(
            locations,
            many=True
        )

        return Response({
            "total_locations": locations.count(),
            "storage_locations": locations.exclude(
                is_transfer_point=True
            ).count(),
            "locations": serializer.data
        })


    class WarehouseMapView(APIView):
        permission_classes = [IsAuthenticated]

        def get(self, request):
            locations = WarehouseLocation.objects.select_related(
                "pallet"
            ).all()

            serializer = WarehouseLocationSerializer(
                locations,
                many=True
            )

            return Response({
                "total_locations": locations.count(),
                "storage_locations": locations.exclude(
                    is_transfer_point=True
                ).count(),
                "locations": serializer.data
            })


class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsTechnicianOrAdmin]

    def post(self, request):
        serializer = PalletLoadSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            pallet = load_pallet(
                validated_data=serializer.validated_data,
                performed_by=request.user,
            )

        except NoAvailableLocation as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_409_CONFLICT
            )

        except IntegrityError:
            return Response(
                {
                    "error": (
                        "Pallet number or barcode already exists, "
                        "or the selected location was allocated "
                        "concurrently. Refresh and retry."
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                "message": "Pallet loaded successfully.",
                "location": pallet.location.location_code,
                "pallet": {
                    "id": pallet.id,
                    "pallet_number": pallet.pallet_number,
                    "barcode": pallet.barcode,
                    "product_name": pallet.product_name,
                    "quantity": pallet.quantity,
                    "destination": pallet.destination,
                    "status": pallet.status,
                }
            },
            status=status.HTTP_201_CREATED
        )

class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsTechnicianOrAdmin]

    def post(self, request):
        serializer = PalletUnloadSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            pallet = unload_pallet(
                location_code=serializer.validated_data["location_code"],
                performed_by=request.user,
            )

        except LocationNotFound as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_404_NOT_FOUND
            )

        except LocationNotOccupied as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                "message": "Pallet unloaded successfully.",
                "location": serializer.validated_data["location_code"],
                "pallet": {
                    "id": pallet.id,
                    "pallet_number": pallet.pallet_number,
                    "product_name": pallet.product_name,
                    "status": pallet.status,
                }
            },
            status=status.HTTP_200_OK
        )

class ShuttleStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttle = Shuttle.objects.first()

        if shuttle is None:
            return Response(
                {"error": "No shuttle configured."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ShuttleSerializer(shuttle)

        return Response(serializer.data, status=status.HTTP_200_OK)


class WarehouseDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAuditorOrAdmin]

    def get(self, request):
        today = timezone.localdate()

        # Total storage locations; A1 is excluded.
        total_locations = WarehouseLocation.objects.filter(
            is_transfer_point=False
        ).count()

        # Count pallets currently occupying storage.
        occupied_locations = Pallet.objects.filter(
            status=Pallet.Status.LOADED,
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        free_locations = total_locations - occupied_locations

        occupancy_percentage = (
            round((occupied_locations / total_locations) * 100, 2)
            if total_locations > 0
            else 0
        )

        # Retrieve the latest seven calendar days, including today.
        history_start = today - timedelta(days=6)

        snapshots = WarehouseDailySnapshot.objects.filter(
            snapshot_date__gte=history_start,
            snapshot_date__lte=today,
        ).order_by("snapshot_date")

        history = [
            {
                "date": snapshot.snapshot_date,
                "occupied": snapshot.occupied_count,
                "free": snapshot.free_count,
            }
            for snapshot in snapshots
        ]

        return Response({
            "current": {
                "total_locations": total_locations,
                "occupied_locations": occupied_locations,
                "free_locations": free_locations,
                "occupancy_percentage": occupancy_percentage,
            },
            "history": history,
        }, status=status.HTTP_200_OK)

class WarehouseActivityListView(APIView):
    permission_classes = [IsAuthenticated, IsAuditorOrAdmin]

    def get(self, request):
        activities = (
            WarehouseActivity.objects
            .select_related("pallet", "location", "performed_by")
            .order_by("-performed_at")[:100]
        )

        serializer = WarehouseActivitySerializer(
            activities,
            many=True
        )

        return Response(
            {
                "count": len(serializer.data),
                "activities": serializer.data,
            },
            status=status.HTTP_200_OK
        )