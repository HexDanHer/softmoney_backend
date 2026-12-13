import re
import uuid

from rest_framework import serializers

from .models import Employee, LeaveRequest, UserHrProfile


class LeaveRequestSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="uid", required=False)
    employee = serializers.SlugRelatedField(
        slug_field="code", queryset=Employee.objects.all(), required=False
    )
    startedAt = serializers.DateField(source="started_at")
    endedAt = serializers.DateField(source="ended_at")
    certificateNumber = serializers.CharField(
        source="certificate_number", required=False, allow_blank=True, default=""
    )
    permissionCategory = serializers.CharField(
        source="permission_category", required=False, allow_blank=True, default=""
    )
    origin = serializers.CharField(required=False, allow_blank=True, default="")
    issuer = serializers.CharField(required=False, allow_blank=True, default="")
    reason = serializers.CharField(required=False, allow_blank=True, default="")

    class Meta:
        model = LeaveRequest
        fields = (
            "id",
            "employee",
            "type",
            "startedAt",
            "endedAt",
            "days",
            "status",
            "reason",
            "origin",
            "certificateNumber",
            "issuer",
            "permissionCategory",
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        for optional_key in (
            "reason",
            "origin",
            "certificateNumber",
            "issuer",
            "permissionCategory",
        ):
            if data.get(optional_key) == "":
                data.pop(optional_key, None)
        return data

    def create(self, validated_data):
        if not validated_data.get("uid"):
            validated_data["uid"] = f"leave-{uuid.uuid4().hex[:10]}"
        return super().create(validated_data)


def _next_employee_code() -> str:
    max_num = 0
    for code in Employee.objects.values_list("code", flat=True):
        match = re.search(r"(\d+)$", code or "")
        if match:
            max_num = max(max_num, int(match.group(1)))
    return f"SM-{max_num + 1:03d}"


class EmployeeSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", required=False)
    fechaIngreso = serializers.DateField(source="fecha_ingreso")
    isRetired = serializers.BooleanField(source="is_retired", required=False)
    salaryHistory = serializers.JSONField(source="salary_history", required=False)
    payrollAccount = serializers.JSONField(source="payroll_account", required=False)
    previousExperience = serializers.JSONField(
        source="previous_experience", required=False
    )
    performanceReviews = serializers.JSONField(
        source="performance_reviews", required=False
    )
    developmentPlans = serializers.JSONField(source="development_plans", required=False)
    timeOff = serializers.JSONField(source="time_off", required=False)
    leaveRequests = LeaveRequestSerializer(
        source="leave_requests", many=True, required=False
    )
    offboardingChecklist = serializers.JSONField(
        source="offboarding_checklist", required=False
    )
    disciplinaryProcesses = serializers.JSONField(
        source="disciplinary_processes", required=False
    )
    attendanceHistory = serializers.JSONField(
        source="attendance_history", required=False
    )
    history = serializers.JSONField(required=False)

    class Meta:
        model = Employee
        fields = (
            "id",
            "nombre",
            "cargo",
            "departamento",
            "fechaIngreso",
            "estado",
            "isRetired",
            "personal",
            "employment",
            "contracts",
            "salaryHistory",
            "payrollAccount",
            "education",
            "certifications",
            "languages",
            "previousExperience",
            "performanceReviews",
            "developmentPlans",
            "timeOff",
            "leaveRequests",
            "documents",
            "assets",
            "offboardingChecklist",
            "disciplinaryProcesses",
            "timeline",
            "attendanceHistory",
            "skills",
            "history",
        )

    def to_representation(self, instance):
        # Temporalmente quitamos history antes de super().to_representation porque no es campo directo
        data = super().to_representation(instance)
        personal = instance.personal or {}
        meta = instance.history_meta or {}
        contracts = instance.contracts or []
        latest_contract = contracts[-1] if contracts else {}
        disciplinary = instance.disciplinary_processes or []

        computed_history = {
            "fechaNacimiento": meta.get(
                "fechaNacimiento", personal.get("fechaNacimiento", "")
            ),
            "fechaRetiro": (
                instance.fecha_retiro.isoformat() if instance.fecha_retiro else None
            ),
            "fechaReingreso": (
                instance.fecha_reingreso.isoformat()
                if instance.fecha_reingreso
                else None
            ),
            "tipoDocumento": meta.get(
                "tipoDocumento", personal.get("tipoDocumento", "Cédula de ciudadanía")
            ),
            "numeroDocumento": meta.get(
                "numeroDocumento", personal.get("numeroDocumento", "")
            ),
            "eps": meta.get("eps", personal.get("eps", "")),
            "fondoPensionCesantias": meta.get(
                "fondoPensionCesantias", personal.get("fondoPensionCesantias", "")
            ),
            "procesoDisciplinario": meta.get(
                "procesoDisciplinario",
                {
                    "existe": True,
                    "fecha": disciplinary[0].get("openedAt"),
                    "estado": disciplinary[0].get("status"),
                    "descripcion": disciplinary[0].get("description"),
                }
                if disciplinary
                else {"existe": False},
            ),
            "contrato": meta.get(
                "contrato",
                {
                    "numero": latest_contract.get(
                        "number", f"CT-{instance.code}-2024"
                    ),
                    "tipo": latest_contract.get("type", "Término indefinido"),
                    "fechaFirma": latest_contract.get("signedAt")
                    or latest_contract.get("startDate")
                    or instance.fecha_ingreso.isoformat(),
                    "tieneOtroSi": False,
                },
            ),
        }
        data["history"] = computed_history
        return data

    def _apply_history_payload(self, instance: Employee, history_payload: dict):
        meta = dict(instance.history_meta or {})
        personal = dict(instance.personal or {})

        if "fechaRetiro" in history_payload:
            instance.fecha_retiro = history_payload["fechaRetiro"] or None
        if "fechaReingreso" in history_payload:
            instance.fecha_reingreso = history_payload["fechaReingreso"] or None

        for key in (
            "fechaNacimiento",
            "tipoDocumento",
            "numeroDocumento",
            "eps",
            "fondoPensionCesantias",
        ):
            if key in history_payload:
                meta[key] = history_payload[key]
                personal[key] = history_payload[key]

        for key in ("procesoDisciplinario", "contrato"):
            if key in history_payload:
                meta[key] = history_payload[key]

        instance.personal = personal
        instance.history_meta = meta

    def create(self, validated_data):
        leave_requests_data = validated_data.pop("leave_requests", [])
        history_payload = validated_data.pop("history", None)
        if not validated_data.get("code"):
            validated_data["code"] = _next_employee_code()

        employee = Employee(**validated_data)
        if history_payload and isinstance(history_payload, dict):
            self._apply_history_payload(employee, history_payload)
        employee.save()

        LeaveRequest.objects.bulk_create(
            LeaveRequest(
                uid=leave_data.pop("uid", None) or f"leave-{uuid.uuid4().hex[:10]}",
                employee=employee,
                **leave_data,
            )
            for leave_data in leave_requests_data
        )

        return employee

    def update(self, instance, validated_data):
        validated_data.pop("leave_requests", None)
        history_payload = validated_data.pop("history", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if history_payload and isinstance(history_payload, dict):
            self._apply_history_payload(instance, history_payload)

        instance.save()
        return instance


class UserHrProfileSerializer(serializers.ModelSerializer):
    birthDate = serializers.CharField(
        source="birth_date", required=False, allow_blank=True, default=""
    )
    documentType = serializers.CharField(
        source="document_type", required=False, allow_blank=True, default=""
    )
    documentNumber = serializers.CharField(
        source="document_number", required=False, allow_blank=True, default=""
    )
    personalEmail = serializers.CharField(
        source="personal_email", required=False, allow_blank=True, default=""
    )
    phone = serializers.CharField(required=False, allow_blank=True, default="")
    address = serializers.CharField(required=False, allow_blank=True, default="")
    emergencyContactName = serializers.CharField(
        source="emergency_contact_name", required=False, allow_blank=True, default=""
    )
    emergencyContactRelationship = serializers.CharField(
        source="emergency_contact_relationship",
        required=False,
        allow_blank=True,
        default="",
    )
    emergencyContactPhone = serializers.CharField(
        source="emergency_contact_phone", required=False, allow_blank=True, default=""
    )

    class Meta:
        model = UserHrProfile
        fields = (
            "birthDate",
            "documentType",
            "documentNumber",
            "personalEmail",
            "phone",
            "address",
            "emergencyContactName",
            "emergencyContactRelationship",
            "emergencyContactPhone",
        )
