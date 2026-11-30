from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from hr.views import EmployeeViewSet, LeaveRequestViewSet, UserHrProfileView
from inventory.views import (
    CategoryViewSet,
    ProductViewSet,
    StockMovementViewSet,
    SupplierViewSet,
)
from users.views import LoginView, MeView, RegisterView

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("suppliers", SupplierViewSet)
router.register("products", ProductViewSet)
router.register("stock-movements", StockMovementViewSet)
router.register("hr/employees", EmployeeViewSet, basename="hr-employee")
router.register("hr/leave-requests", LeaveRequestViewSet, basename="hr-leave-request")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/me/", MeView.as_view(), name="me"),
    path("api/hr/profile/", UserHrProfileView.as_view(), name="hr-profile"),
    path("api/", include(router.urls)),
]
