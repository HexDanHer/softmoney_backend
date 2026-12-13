from datetime import date

from rest_framework import generics, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Employee, LeaveRequest, UserHrProfile
from .serializers import (
    EmployeeSerializer,
    LeaveRequestSerializer,
    UserHrProfileSerializer,
)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.prefetch_related("leave_requests").all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "code"
    filterset_fields = ["is_retired", "estado", "departamento"]
    search_fields = ["code", "nombre", "cargo", "departamento"]
    pagination_class = None

    @action(detail=True, methods=["post"])
    def retire(self, request, code=None):
        employee = self.get_object()
        today = date.today()
        retired_at = today.isoformat()
        employee.estado = Employee.Status.INACTIVO
        employee.is_retired = True
        employee.fecha_retiro = today
        timeline = list(employee.timeline or [])
        timeline.append(
            {
                "id": f"retirement-{employee.code}-{retired_at}",
                "date": retired_at,
                "type": "Retiro",
                "title": "Retiro de la organización",
            }
        )
        employee.timeline = timeline
        employee.save()
        return Response(self.get_serializer(employee).data)

    @action(detail=True, methods=["post"])
    def reenter(self, request, code=None):
        employee = self.get_object()
        role = (request.data.get("role") or employee.cargo).strip()
        department = (request.data.get("department") or employee.departamento).strip()
        try:
            reentry_day = (
                date.fromisoformat(request.data["date"])
                if request.data.get("date")
                else date.today()
            )
        except (TypeError, ValueError):
            return Response(
                {"detail": "La fecha de reingreso debe tener el formato AAAA-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reentry_date = reentry_day.isoformat()
        contract = request.data.get("contract")

        if not contract or not isinstance(contract, dict):
            return Response(
                {"detail": "Se requieren los datos del nuevo contrato para el reingreso."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        employee.cargo = role
        employee.departamento = department
        employee.estado = Employee.Status.ACTIVO
        employee.is_retired = False
        employee.fecha_retiro = None
        employee.fecha_reingreso = reentry_day

        contracts = list(employee.contracts or [])
        contracts.append(contract)
        employee.contracts = contracts

        timeline = list(employee.timeline or [])
        timeline.append(
            {
                "id": f"reentry-{employee.code}-{reentry_date}",
                "date": reentry_date,
                "type": "Reingreso",
                "title": "Reingreso a la organización",
                "description": f"{role} · {department}",
            }
        )
        employee.timeline = timeline

        meta = dict(employee.history_meta or {})
        meta["contrato"] = {
            **meta.get("contrato", {}),
            "numero": contract.get("number", f"CT-{employee.code}-{reentry_date[:4]}"),
            "tipo": contract.get("type", "Término indefinido"),
            "fechaFirma": contract.get("signedAt") or reentry_date,
            "tieneOtroSi": meta.get("contrato", {}).get("tieneOtroSi", False),
        }
        employee.history_meta = meta
        employee.save()

        return Response(self.get_serializer(employee).data)


class LeaveRequestViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    # Solo se expone el código del empleado: no se leen sus columnas JSON.
    queryset = LeaveRequest.objects.select_related("employee").only(
        *(field.attname for field in LeaveRequest._meta.concrete_fields),
        "employee__code",
    )
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "uid"
    filterset_fields = ["type", "status", "employee__code"]
    pagination_class = None


class UserHrProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserHrProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, _ = UserHrProfile.objects.get_or_create(user=self.request.user)
        return profile
