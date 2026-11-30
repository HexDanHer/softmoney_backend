from django.contrib import admin

from .models import Employee, LeaveRequest, UserHrProfile


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("code", "nombre", "cargo", "departamento", "estado", "is_retired")
    list_filter = ("estado", "is_retired", "departamento")
    search_fields = ("code", "nombre", "cargo", "departamento")


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ("uid", "employee", "type", "started_at", "ended_at", "days", "status")
    list_filter = ("type", "status")
    search_fields = ("uid", "employee__nombre", "employee__code", "reason")


@admin.register(UserHrProfile)
class UserHrProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "document_type", "document_number", "phone", "updated_at")
    search_fields = ("user__username", "user__email", "document_number")
