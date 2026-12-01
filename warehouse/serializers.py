
from rest_framework import serializers
from .models import WarehouseLocation
from .models import Pallet
from .models import WarehouseActivity

class WarehouseLocationSerializer(serializers.ModelSerializer):
    status = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = WarehouseLocation
        fields = [
            "id",
            "location_code",
            "row_number",
            "column_letter",
            "is_transfer_point",
            "status",
            "pallet",
        ]

    def get_status(self, obj):
        if obj.is_transfer_point:
            return "TRANSFER_POINT"

        try:
            pallet = obj.pallet
            if pallet.status == "LOADED":
                return "OCCUPIED"
        except Exception:
            pass

        return "FREE"

    def get_pallet(self, obj):
        try:
            pallet = obj.pallet

            if pallet.status != "LOADED":
                return None

            return {
                "id": pallet.id,
                "pallet_number": pallet.pallet_number,
                "barcode": pallet.barcode,
                "product_name": pallet.product_name,
                "quantity": pallet.quantity,
                "destination": pallet.destination,
            }
        except Exception:
            return None

class PalletLoadSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    product_name = serializers.CharField(max_length=150)
    quantity = serializers.IntegerField(min_value=1)
    destination = serializers.CharField(max_length=150)

    def validate_pallet_number(self, value):
        if Pallet.objects.filter(pallet_number=value).exists():
            raise serializers.ValidationError(
                "This pallet number already exists."
            )
        return value

    def validate_barcode(self, value):
        if Pallet.objects.filter(barcode=value).exists():
            raise serializers.ValidationError(
                "This barcode already exists."
            )
        return value

class PalletUnloadSerializer(serializers.Serializer):
    location_code = serializers.CharField(max_length=2)


from .models import Shuttle


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = [
            "id",
            "shuttle_identifier",
            "status",
            "battery_percentage",
            "updated_at",
        ]

class WarehouseActivitySerializer(serializers.ModelSerializer):
    pallet_number = serializers.CharField(
        source="pallet.pallet_number",
        read_only=True
    )

    location_code = serializers.CharField(
        source="location.location_code",
        read_only=True
    )

    performed_by_username = serializers.CharField(
        source="performed_by.username",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = WarehouseActivity
        fields = [
            "id",
            "action",
            "pallet_number",
            "location_code",
            "performed_by_username",
            "performed_at",
        ]