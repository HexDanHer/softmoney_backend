from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Employee, LeaveRequest

User = get_user_model()


class HrApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="ana", email="ana@softmoney.local", password="StrongPass!234"
        )
        self.client.force_authenticate(self.user)

    def test_create_list_retire_and_reenter_employee(self):
        create_res = self.client.post(
            "/api/hr/employees/",
            {
                "nombre": "Laura Gómez",
                "cargo": "Analista Contable",
                "departamento": "Financiera",
                "fechaIngreso": "2024-02-01",
                "estado": "Activo",
                "personal": {"eps": "EPS Sura", "numeroDocumento": "1045999001"},
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, 201)
        code = create_res.data["id"]
        self.assertTrue(code.startswith("SM-"))

        retire_res = self.client.post(f"/api/hr/employees/{code}/retire/")
        self.assertEqual(retire_res.status_code, 200)
        self.assertEqual(retire_res.data["estado"], "Inactivo")
        self.assertTrue(retire_res.data["isRetired"])
        self.assertIsNotNone(retire_res.data["history"]["fechaRetiro"])

        reenter_res = self.client.post(
            f"/api/hr/employees/{code}/reenter/",
            {
                "role": "Contadora Senior",
                "department": "Financiera",
                "date": "2026-11-29",
                "contract": {
                    "id": f"contract-{code}-2",
                    "number": f"CT-{code}-2026",
                    "type": "Término indefinido",
                    "status": "Vigente",
                    "startDate": "2026-11-29",
                    "signedAt": "2026-11-29",
                },
            },
            format="json",
        )
        self.assertEqual(reenter_res.status_code, 200)
        self.assertEqual(reenter_res.data["estado"], "Activo")
        self.assertFalse(reenter_res.data["isRetired"])
        self.assertEqual(reenter_res.data["cargo"], "Contadora Senior")

    def test_reenter_rejects_invalid_date(self):
        Employee.objects.create(
            code="AM-009", nombre="Ana", cargo="Analista",
            departamento="Financiera", fecha_ingreso="2020-01-10",
        )
        res = self.client.post(
            "/api/hr/employees/AM-009/reenter/",
            {"date": "ayer", "contract": {"id": "c1"}},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    def test_leave_request_list_uses_one_query(self):
        employee = Employee.objects.create(
            code="AM-001", nombre="María", cargo="Gerente",
            departamento="Dirección", fecha_ingreso="2020-01-10",
        )
        for index in range(3):
            LeaveRequest.objects.create(
                uid=f"leave-{index}", employee=employee, type="Permiso",
                started_at="2026-12-01", ended_at="2026-12-02", days=2,
            )
        with self.assertNumQueries(1):
            res = self.client.get("/api/hr/leave-requests/")
        self.assertEqual([row["employee"] for row in res.data], ["AM-001"] * 3)

    def test_create_and_update_leave_request(self):
        employee = Employee.objects.create(
            code="AM-001",
            nombre="María Rodríguez",
            cargo="Gerente",
            departamento="Dirección",
            fecha_ingreso="2020-01-10",
            estado="Activo",
        )
        res = self.client.post(
            "/api/hr/leave-requests/",
            {
                "employee": employee.code,
                "type": "Permiso",
                "startedAt": "2026-12-01",
                "endedAt": "2026-12-02",
                "days": 2,
                "status": "Pendiente",
                "permissionCategory": "Cita médica",
                "reason": "Control médico",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        uid = res.data["id"]

        patch_res = self.client.patch(
            f"/api/hr/leave-requests/{uid}/",
            {"status": "Aprobada"},
            format="json",
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(LeaveRequest.objects.get(uid=uid).status, "Aprobada")

    def test_profile_retrieve_and_update(self):
        get_res = self.client.get("/api/hr/profile/")
        self.assertEqual(get_res.status_code, 200)

        patch_res = self.client.patch(
            "/api/hr/profile/",
            {"phone": "3001234567", "address": "Calle 10 # 20-30"},
            format="json",
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.data["phone"], "3001234567")
