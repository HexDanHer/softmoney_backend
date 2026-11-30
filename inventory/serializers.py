from django.db import transaction
from rest_framework import serializers

from .models import Category, Product, StockMovement, Supplier


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ("id", "name", "description", "products_count")

    def get_products_count(self, obj):
        if hasattr(obj, "products_count"):
            return obj.products_count
        return obj.products.count()


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = ("created_at", "updated_at")

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("El precio no puede ser negativo.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        return value

    def validate_min_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("El stock mínimo no puede ser negativo.")
        return value


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = (
            "id",
            "product",
            "movement_type",
            "quantity",
            "reason",
            "created_by",
            "created_at",
        )
        read_only_fields = ("id", "created_by", "created_at")

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "La cantidad del movimiento debe ser mayor que cero."
            )
        return value

    def create(self, validated_data):
        # Bloquea el producto y registra el movimiento en la misma transacción.
        with transaction.atomic():
            product = (
                Product.objects.select_for_update()
                .get(pk=validated_data["product"].pk)
            )
            quantity = validated_data["quantity"]
            movement_type = validated_data["movement_type"]

            if (
                movement_type == StockMovement.MovementType.OUT
                and product.stock < quantity
            ):
                raise serializers.ValidationError(
                    {"quantity": "Stock insuficiente para realizar esta salida."}
                )

            if movement_type == StockMovement.MovementType.IN:
                product.stock += quantity
            else:
                product.stock -= quantity
            product.save(update_fields=["stock", "updated_at"])

            validated_data["product"] = product
            return StockMovement.objects.create(**validated_data)
