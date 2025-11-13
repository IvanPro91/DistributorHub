from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from electronics_network.models import DistributorNode, Product
from electronics_network.serializer import (DistributorNodeCreateSerializer,
                                            DistributorNodeDetailSerializer,
                                            DistributorNodeListSerializer,
                                            ProductCreateSerializer,
                                            ProductSerializer)


class DistributorNodeViewSet(viewsets.ModelViewSet):
    """ViewSet для работы со звеньями сети"""

    queryset = DistributorNode.objects.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["country", "city", "level"]
    search_fields = ["name", "email", "city", "country"]
    ordering_fields = ["name", "city", "debt", "created_at"]

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия"""
        if self.action == "list":
            return DistributorNodeListSerializer
        elif self.action in ["create", "update", "partial_update"]:
            return DistributorNodeCreateSerializer
        elif self.action == "retrieve":
            return DistributorNodeDetailSerializer
        return DistributorNodeListSerializer

    def get_queryset(self):
        """Оптимизация запросов"""
        queryset = DistributorNode.objects.select_related("supplier").prefetch_related(
            "products"
        )

        # Фильтрация по стране через query parameter
        country = self.request.query_params.get("country")
        if country:
            queryset = queryset.filter(country__iexact=country)

        return queryset

    def update(self, request, *args, **kwargs):
        """Запрет обновления поля debt через API"""
        if "debt" in request.data:
            request.data.pop("debt")
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """Запрет частичного обновления поля debt через API"""
        if "debt" in request.data:
            request.data.pop("debt")
        return super().partial_update(request, *args, **kwargs)


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с продуктами"""

    queryset = Product.objects.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["network_node__country", "network_node__city"]
    search_fields = ["name", "model", "network_node__name"]
    ordering_fields = ["name", "model", "release_date"]

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return ProductCreateSerializer
        return ProductSerializer

    def get_queryset(self):
        return Product.objects.select_related("network_node")
