from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Employee(models.Model):
    class Status(models.TextChoices):
        ACTIVO = "Activo", "Activo"
        VACACIONES = "Vacaciones", "Vacaciones"
        INCAPACIDAD = "Incapacidad", "Incapacidad"
        INCAPACITADO = "Incapacitado", "Incapacitado"
        DE_PERMISO = "De permiso", "De permiso"
        SUSPENDIDO = "Suspendido", "Suspendido"
        INACTIVO = "Inactivo", "Inactivo"

    code = models.CharField(max_length=24, unique=True)
    nombre = models.CharField(max_length=180)
    cargo = models.CharField(max_length=150)
    departamento = models.CharField(max_length=120)
    fecha_ingreso = models.DateField()
    estado = models.CharField(
        max_length=24, choices=Status.choices, default=Status.ACTIVO
    )
    is_retired = models.BooleanField(default=False)
    fecha_retiro = models.DateField(null=True, blank=True)
    fecha_reingreso = models.DateField(null=True, blank=True)

    personal = models.JSONField(default=dict, blank=True)
    employment = models.JSONField(default=dict, blank=True)
    contracts = models.JSONField(default=list, blank=True)
    salary_history = models.JSONField(default=list, blank=True)
    payroll_account = models.JSONField(default=dict, blank=True)
    education = models.JSONField(default=list, blank=True)
    certifications = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)
    previous_experience = models.JSONField(default=list, blank=True)
    performance_reviews = models.JSONField(default=list, blank=True)
    development_plans = models.JSONField(default=list, blank=True)
    time_off = models.JSONField(default=dict, blank=True)
    documents = models.JSONField(default=list, blank=True)
    assets = models.JSONField(default=list, blank=True)
    offboarding_checklist = models.JSONField(default=list, blank=True)
    disciplinary_processes = models.JSONField(default=list, blank=True)
    timeline = models.JSONField(default=list, blank=True)
    attendance_history = models.JSONField(default=list, blank=True)
    skills = models.JSONField(default=list, blank=True)
    history_meta = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.nombre}"


class LeaveRequest(models.Model):
    class RequestType(models.TextChoices):
        VACACIONES = "Vacaciones", "Vacaciones"
        INCAPACIDAD = "Incapacidad", "Incapacidad"
        PERMISO = "Permiso", "Permiso"
        LICENCIA = "Licencia", "Licencia"

    class Status(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        APROBADA = "Aprobada", "Aprobada"
        RECHAZADA = "Rechazada", "Rechazada"

    uid = models.CharField(max_length=64, unique=True)
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="leave_requests"
    )
    type = models.CharField(max_length=24, choices=RequestType.choices)
    started_at = models.DateField()
    ended_at = models.DateField()
    days = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDIENTE
    )
    reason = models.TextField(blank=True)
    origin = models.CharField(max_length=32, blank=True)
    certificate_number = models.CharField(max_length=80, blank=True)
    issuer = models.CharField(max_length=150, blank=True)
    permission_category = models.CharField(max_length=60, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-started_at", "-created_at"]
        indexes = [
            models.Index(
                fields=["-started_at", "-created_at"], name="leave_recent_idx"
            ),
        ]

    def __str__(self):
        return f"{self.type} ({self.employee.code}) - {self.status}"


class UserHrProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hr_profile",
    )
    birth_date = models.CharField(max_length=20, blank=True)
    document_type = models.CharField(max_length=60, blank=True)
    document_number = models.CharField(max_length=40, blank=True)
    personal_email = models.CharField(max_length=254, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.CharField(max_length=255, blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_relationship = models.CharField(max_length=80, blank=True)
    emergency_contact_phone = models.CharField(max_length=40, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Perfil RRHH de {self.user.username}"
