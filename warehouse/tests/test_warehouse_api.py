
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from warehouse.models import WarehouseLocation, Shuttle, Pallet


User = get_user_model()


class WarehouseAPITests(APITestCase):

    def setUp(self):
        self.technician = User.objects.create_user(
            username="test_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        for row in range(1, 6):
            for column in ["A", "B", "C", "D", "E"]:
                code = f"{column}{row}"
                WarehouseLocation.objects.get_or_create(
                    location_code=code,
                    defaults={
                        "row_number": row,
                        "column_letter": column,
                        "is_transfer_point": code == "A1",
                    },
                )

        Shuttle.objects.get_or_create(
            shuttle_identifier="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 100,
            },
        )

    def test_authenticated_user_can_view_warehouse_map(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get("/api/warehouse/map/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_technician_can_load_pallet(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/warehouse/pallets/load/",
            {
                "pallet_number": "TEST-PALLET-001",
                "barcode": "TEST-BARCODE-001",
                "product_name": "Test Product",
                "quantity": 10,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Pallet.objects.filter(
                pallet_number="TEST-PALLET-001",
                status=Pallet.Status.LOADED,
            ).exists()
        )

    def test_auditor_cannot_load_pallet(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.post(
            "/api/warehouse/pallets/load/",
            {
                "pallet_number": "AUDITOR-PALLET-001",
                "barcode": "AUDITOR-BARCODE-001",
                "product_name": "Test Product",
                "quantity": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_authenticated_user_can_view_shuttle_status(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get("/api/warehouse/shuttle/status/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from warehouse.models import WarehouseLocation, Shuttle, Pallet


User = get_user_model()


class WarehouseAPITests(APITestCase):

    def setUp(self):
        self.technician = User.objects.create_user(
            username="test_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        for row in range(1, 6):
            for column in ["A", "B", "C", "D", "E"]:
                code = f"{column}{row}"
                WarehouseLocation.objects.get_or_create(
                    location_code=code,
                    defaults={
                        "row_number": row,
                        "column_letter": column,
                        "is_transfer_point": code == "A1",
                    },
                )

        Shuttle.objects.get_or_create(
            shuttle_identifier="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 100,
            },
        )

    def test_authenticated_user_can_view_warehouse_map(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get("/api/warehouse/map/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_technician_can_load_pallet(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/warehouse/pallets/load/",
            {
                "pallet_number": "TEST-PALLET-001",
                "barcode": "TEST-BARCODE-001",
                "product_name": "Test Product",
                "quantity": 10,
                "destination": "Mumbai Distribution Centre",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Pallet.objects.filter(
                pallet_number="TEST-PALLET-001",
                status=Pallet.Status.LOADED,
            ).exists()
        )

    def test_auditor_cannot_load_pallet(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.post(
            "/api/warehouse/pallets/load/",
            {
                "pallet_number": "AUDITOR-PALLET-001",
                "barcode": "AUDITOR-BARCODE-001",
                "product_name": "Test Product",
                "quantity": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_authenticated_user_can_view_shuttle_status(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get("/api/warehouse/shuttle/status/")
        print("LOAD API RESPONSE:", response.data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
