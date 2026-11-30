from django.db import models
from django.db.models import Count
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Category, Product, StockMovement, Supplier
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    StockMovementSerializer,
    SupplierSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.annotate(
        products_count=Count("products")
    ).order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name"]


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all().order_by("name")
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name"]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category", "supplier").order_by("id")
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category"]
    search_fields = ["name", "sku"]

    @action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        products = self.filter_queryset(
            self.get_queryset().filter(stock__lte=models.F("min_stock"))
        )
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        return Response(self.get_serializer(products, many=True).data)


class StockMovementViewSet(
    mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet
):
    queryset = StockMovement.objects.select_related(
        "product", "created_by"
    ).all()
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["product", "movement_type"]
    search_fields = ["product__name", "product__sku"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

