from django.urls import include, path
from rest_framework.routers import DefaultRouter

from electronics_network.views import DistributorNodeViewSet, ProductViewSet

router = DefaultRouter()
router.register(r"network-nodes", DistributorNodeViewSet, basename="networknode")
router.register(r"products", ProductViewSet, basename="product")

urlpatterns = [
    path("", include(router.urls)),
]
