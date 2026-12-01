
from django.urls import path
from .views import (
    WarehouseMapView,
    LoadPalletView,
    UnloadPalletView,
    ShuttleStatusView,
    WarehouseDashboardView,
    WarehouseActivityListView,
)

urlpatterns = [
    path("map/", WarehouseMapView.as_view(), name="warehouse-map"),
    path("pallets/load/", LoadPalletView.as_view(), name="load-pallet"),
    path("pallets/unload/", UnloadPalletView.as_view(), name="unload-pallet"),
    path("shuttle/status/", ShuttleStatusView.as_view(), name="shuttle-status"),
    path("dashboard/", WarehouseDashboardView.as_view(), name="warehouse-dashboard"),
    path("activities/", WarehouseActivityListView.as_view(), name="warehouse-activities"),
]
