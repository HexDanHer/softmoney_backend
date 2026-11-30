from django.contrib.auth import get_user_model
from django.db import transaction

from inventory.models import Category, Product, StockMovement, Supplier

from .models import Employee, LeaveRequest

User = get_user_model()


def _create_attendance_year(year: int, employee_index: int, month_count: int) -> dict:
    months = []
    for month in range(1, month_count + 1):
        working_days = 20 + ((month + employee_index) % 3)
        missed_days = 1 if (month + employee_index) % 7 == 0 else 0
        sick_days = 2 if (month * 2 + employee_index) % 11 == 0 else 0
        vacation_days = 2 if (month + employee_index * 3) % 5 == 0 else 0
        other_leave_days = 1 if (month + employee_index) % 9 == 0 else 0
        worked_days = max(
            0, working_days - missed_days - sick_days - vacation_days - other_leave_days
        )
        months.append(
            {
                "month": month,
                "workingDays": working_days,
                "workedDays": worked_days,
                "missedDays": missed_days,
                "sickDays": sick_days,
                "vacationDays": vacation_days,
                "otherLeaveDays": other_leave_days,
            }
        )
    return {"year": year, "months": months}


@transaction.atomic
def run_seed():
    demo_user, created = User.objects.get_or_create(
        username="demo",
        defaults={
            "email": "demo@softmoney.local",
            "first_name": "Administrador",
            "last_name": "SoftMoney",
            "is_staff": True,
        },
    )
    if created:
        demo_user.set_password("presentacion")
        demo_user.save()

    admin_user, admin_created = User.objects.get_or_create(
        username="admin",
        defaults={
            "email": "admin@softmoney.local",
            "first_name": "Admin",
            "last_name": "SoftMoney",
            "is_staff": True,
            "is_superuser": True,
        },
    )
    if admin_created:
        admin_user.set_password("SoftMoney2026!")
        admin_user.save()

    # Seed Inventory if empty
    if Category.objects.count() == 0 and Product.objects.count() == 0:
        cat_tech = Category.objects.create(
            name="Tecnología", description="Equipos y accesorios"
        )
        cat_paper = Category.objects.create(
            name="Papelería", description="Útiles de oficina"
        )
        cat_furniture = Category.objects.create(
            name="Mobiliario", description="Muebles y espacios"
        )

        sup_norte = Supplier.objects.create(
            name="Suministros del Norte",
            email="ventas@suministros.example",
            phone="+57 300 555 0101",
        )
        sup_andina = Supplier.objects.create(
            name="Comercial Andina",
            email="contacto@andina.example",
            phone="+57 300 555 0102",
        )

        p1 = Product.objects.create(
            name="Portátil empresarial",
            sku="TEC-001",
            description="Equipo para operación administrativa",
            category=cat_tech,
            supplier=sup_norte,
            price="2850000.00",
            stock=8,
            min_stock=3,
            is_active=True,
        )
        p2 = Product.objects.create(
            name="Monitor LED 24 pulgadas",
            sku="TEC-002",
            description="Monitor Full HD",
            category=cat_tech,
            supplier=sup_andina,
            price="690000.00",
            stock=2,
            min_stock=4,
            is_active=True,
        )
        p3 = Product.objects.create(
            name="Resma de papel carta",
            sku="PAP-001",
            description="Papel blanco tamaño carta",
            category=cat_paper,
            supplier=sup_norte,
            price="24000.00",
            stock=18,
            min_stock=8,
            is_active=True,
        )
        Product.objects.create(
            name="Silla ergonómica",
            sku="MOB-001",
            description="Silla ajustable para oficina",
            category=cat_furniture,
            supplier=sup_andina,
            price="520000.00",
            stock=1,
            min_stock=2,
            is_active=True,
        )

        StockMovement.objects.create(
            product=p1,
            movement_type="IN",
            quantity=8,
            reason="Carga inicial de inventario",
            created_by=demo_user,
        )
        StockMovement.objects.create(
            product=p2,
            movement_type="OUT",
            quantity=1,
            reason="Asignación a colaborador",
            created_by=demo_user,
        )
        StockMovement.objects.create(
            product=p3,
            movement_type="IN",
            quantity=18,
            reason="Compra de suministros",
            created_by=demo_user,
        )

    # Seed HR Employees if empty
    if Employee.objects.count() == 0:
        base_employees = [
            {
                "code": "AM-001",
                "nombre": "María Fernanda Rodríguez",
                "cargo": "Gerente General",
                "departamento": "Dirección",
                "fecha_ingreso": "2014-03-10",
                "estado": "Activo",
            },
            {
                "code": "AM-002",
                "nombre": "Carlos Andrés Pérez",
                "cargo": "Ingeniero Hidráulico",
                "departamento": "Operaciones",
                "fecha_ingreso": "2016-07-22",
                "estado": "Activo",
            },
            {
                "code": "AM-003",
                "nombre": "Luisa Fernanda Gómez",
                "cargo": "Analista de Talento Humano",
                "departamento": "Talento Humano",
                "fecha_ingreso": "2018-01-15",
                "estado": "Vacaciones",
            },
            {
                "code": "AM-004",
                "nombre": "Jorge Eliécer Martínez",
                "cargo": "Técnico de Redes",
                "departamento": "Mantenimiento",
                "fecha_ingreso": "2019-05-03",
                "estado": "Activo",
            },
            {
                "code": "AM-005",
                "nombre": "Ana Milena Castro",
                "cargo": "Contadora",
                "departamento": "Financiera",
                "fecha_ingreso": "2017-11-28",
                "estado": "Activo",
            },
        ]

        seed_personal = [
            {
                "fechaNacimiento": "1981-05-14",
                "tipoDocumento": "Cédula de ciudadanía",
                "numeroDocumento": "1045200001",
                "correoPersonal": "maria.rodriguez@example.invalid",
                "telefono": "3005550101",
                "direccion": "Calle 00 # 00-01, Malambo",
                "eps": "EPS Sura",
                "fondoPensionCesantias": "Protección S.A.",
                "contactoEmergencia": {
                    "nombre": "Elena Rodríguez",
                    "parentesco": "Hermana",
                    "telefono": "3005551101",
                },
            },
            {
                "fechaNacimiento": "1984-09-22",
                "tipoDocumento": "Cédula de ciudadanía",
                "numeroDocumento": "1045337922",
                "correoPersonal": "carlos.perez@example.invalid",
                "telefono": "3005550102",
                "direccion": "Carrera 00 # 00-02, Malambo",
                "eps": "Nueva EPS",
                "fondoPensionCesantias": "Porvenir S.A.",
                "contactoEmergencia": {
                    "nombre": "Julián Pérez",
                    "parentesco": "Hermano",
                    "telefono": "3005551102",
                },
            },
            {
                "fechaNacimiento": "1988-02-11",
                "tipoDocumento": "Cédula de ciudadanía",
                "numeroDocumento": "1045475843",
                "correoPersonal": "luisa.gomez@example.invalid",
                "telefono": "3005550103",
                "direccion": "Calle 00 # 00-03, Malambo",
                "eps": "EPS Sanitas",
                "fondoPensionCesantias": "Colfondos S.A.",
                "contactoEmergencia": {
                    "nombre": "Diana Gómez",
                    "parentesco": "Madre",
                    "telefono": "3005551103",
                },
            },
            {
                "fechaNacimiento": "1983-07-30",
                "tipoDocumento": "Cédula de ciudadanía",
                "numeroDocumento": "1045613764",
                "correoPersonal": "jorge.martinez@example.invalid",
                "telefono": "3005550104",
                "direccion": "Carrera 00 # 00-04, Malambo",
                "eps": "Salud Total EPS",
                "fondoPensionCesantias": "Skandia Pensiones y Cesantías",
                "contactoEmergencia": {
                    "nombre": "Marta Martínez",
                    "parentesco": "Madre",
                    "telefono": "3005551104",
                },
            },
            {
                "fechaNacimiento": "1986-12-03",
                "tipoDocumento": "Cédula de ciudadanía",
                "numeroDocumento": "1045751685",
                "correoPersonal": "ana.castro@example.invalid",
                "telefono": "3005550105",
                "direccion": "Calle 00 # 00-05, Malambo",
                "eps": "Famisanar EPS",
                "fondoPensionCesantias": "Protección S.A.",
                "contactoEmergencia": {
                    "nombre": "Sofía Castro",
                    "parentesco": "Hermana",
                    "telefono": "3005551105",
                },
            },
        ]

        seed_salaries = [8_500_000, 6_200_000, 4_100_000, 3_600_000, 4_800_000]
        seed_languages = ["B2", "B1", "B2", "A2", "B1"]
        seed_education = [
            ("Universidad del Atlántico", "Administración de Empresas", "Pregrado"),
            ("Universidad del Norte", "Ingeniería Civil", "Pregrado"),
            ("Universidad Autónoma del Caribe", "Psicología", "Pregrado"),
            ("SENA", "Tecnología en Redes", "Tecnólogo"),
            ("Universidad Libre", "Contaduría Pública", "Pregrado"),
        ]
        cert_names = [
            "Liderazgo y gestión estratégica",
            "Seguridad industrial y trabajo seguro",
            "Gestión del talento humano",
            "Seguridad en redes y cableado estructurado",
            "NIIF para PYMES",
        ]
        banks = [
            "Bancolombia",
            "Banco de Bogotá",
            "Davivienda",
            "BBVA Colombia",
            "Banco de Occidente",
        ]
        prev_roles = [
            "Coordinadora administrativa",
            "Ingeniero auxiliar",
            "Analista de selección",
            "Técnico de soporte",
            "Auxiliar contable",
        ]
        kpi_names = [
            "Cumplimiento de metas",
            "Ejecución de proyectos",
            "Cobertura de vacantes",
            "Disponibilidad de red",
            "Cierre contable oportuno",
        ]
        skill_sets = [
            [
                {
                    "id": "skill-AM-001-leadership",
                    "name": "Liderazgo estratégico",
                    "category": "Soft Skill",
                    "level": "Experto",
                    "validatedByManager": True,
                },
                {
                    "id": "skill-AM-001-projects",
                    "name": "Gestión de proyectos",
                    "category": "Técnica",
                    "level": "Avanzado",
                    "validatedByManager": True,
                    "certification": {
                        "name": "Project Management Foundations",
                        "issuer": "Centro de Formación Empresarial",
                        "expiresAt": "2027-06-30",
                    },
                },
                {
                    "id": "skill-AM-001-english",
                    "name": "Inglés",
                    "category": "Idioma",
                    "level": "Intermedio",
                    "validatedByManager": False,
                },
            ],
            [
                {
                    "id": "skill-AM-002-hydraulics",
                    "name": "Diseño hidráulico",
                    "category": "Técnica",
                    "level": "Experto",
                    "validatedByManager": True,
                },
                {
                    "id": "skill-AM-002-projects",
                    "name": "Gestión de proyectos",
                    "category": "Técnica",
                    "level": "Avanzado",
                    "validatedByManager": True,
                },
                {
                    "id": "skill-AM-002-teamwork",
                    "name": "Trabajo en equipo",
                    "category": "Soft Skill",
                    "level": "Avanzado",
                    "validatedByManager": True,
                },
            ],
            [
                {
                    "id": "skill-AM-003-recruitment",
                    "name": "Selección de personal",
                    "category": "Técnica",
                    "level": "Avanzado",
                    "validatedByManager": True,
                    "certification": {
                        "name": "Entrevista por competencias",
                        "issuer": "Centro de Formación Empresarial",
                    },
                },
                {
                    "id": "skill-AM-003-communication",
                    "name": "Comunicación efectiva",
                    "category": "Soft Skill",
                    "level": "Experto",
                    "validatedByManager": True,
                },
                {
                    "id": "skill-AM-003-english",
                    "name": "Inglés",
                    "category": "Idioma",
                    "level": "Intermedio",
                    "validatedByManager": False,
                },
            ],
            [
                {
                    "id": "skill-AM-004-networks",
                    "name": "Administración de redes",
                    "category": "Técnica",
                    "level": "Avanzado",
                    "validatedByManager": True,
                    "certification": {
                        "name": "Redes y conectividad",
                        "issuer": "SENA",
                        "expiresAt": "2027-09-30",
                    },
                },
                {
                    "id": "skill-AM-004-security",
                    "name": "Ciberseguridad",
                    "category": "Técnica",
                    "level": "Intermedio",
                    "validatedByManager": False,
                },
                {
                    "id": "skill-AM-004-service",
                    "name": "Orientación al servicio",
                    "category": "Soft Skill",
                    "level": "Avanzado",
                    "validatedByManager": True,
                },
            ],
            [
                {
                    "id": "skill-AM-005-accounting",
                    "name": "Contabilidad financiera",
                    "category": "Técnica",
                    "level": "Experto",
                    "validatedByManager": True,
                    "certification": {
                        "name": "NIIF para PYMES",
                        "issuer": "Centro de Formación Empresarial",
                    },
                },
                {
                    "id": "skill-AM-005-excel",
                    "name": "Microsoft Excel",
                    "category": "Técnica",
                    "level": "Avanzado",
                    "validatedByManager": True,
                },
                {
                    "id": "skill-AM-005-detail",
                    "name": "Atención al detalle",
                    "category": "Soft Skill",
                    "level": "Avanzado",
                    "validatedByManager": True,
                },
            ],
        ]

        for index, base in enumerate(base_employees):
            code = base["code"]
            start_year = int(base["fecha_ingreso"][:4])
            institution, title, level = seed_education[index]
            salary = seed_salaries[index]
            raise_salary = round(salary * 1.12)

            history_meta = {}
            if code == "AM-001":
                history_meta["contrato"] = {
                    "numero": f"CT-{code}-2024",
                    "tipo": "Término indefinido",
                    "fechaFirma": base["fecha_ingreso"],
                    "tieneOtroSi": True,
                    "fechaOtroSi": "2024-01-15",
                    "detalleOtroSi": "Actualización de funciones y asignación salarial según acuerdo de las partes.",
                }
            if code == "AM-005":
                history_meta["contrato"] = {
                    "numero": f"CT-{code}-2024",
                    "tipo": "Término indefinido",
                    "fechaFirma": base["fecha_ingreso"],
                    "tieneOtroSi": True,
                    "fechaOtroSi": "2024-01-15",
                    "detalleOtroSi": "Actualización de funciones y asignación salarial según acuerdo de las partes.",
                }

            employee = Employee.objects.create(
                code=code,
                nombre=base["nombre"],
                cargo=base["cargo"],
                departamento=base["departamento"],
                fecha_ingreso=base["fecha_ingreso"],
                estado=base["estado"],
                is_retired=False,
                fecha_reingreso="2019-02-11" if code == "AM-001" else None,
                personal=seed_personal[index],
                employment={
                    "modality": "Híbrida" if index == 1 else "Presencial",
                    "workplace": "Sede administrativa SoftMoney",
                    "area": base["departamento"],
                    "department": base["departamento"],
                    **({"managerId": "AM-001"} if index > 0 else {}),
                    "managerName": (
                        "Junta Directiva" if index == 0 else "María Fernanda Rodríguez"
                    ),
                    "hierarchyPath": [
                        "Gerencia General",
                        base["departamento"],
                        base["cargo"],
                    ],
                    "schedule": {
                        "description": "Lunes a viernes, jornada diurna",
                        "hoursPerWeek": 44,
                        "workDays": [
                            "Lunes",
                            "Martes",
                            "Miércoles",
                            "Jueves",
                            "Viernes",
                        ],
                        "shift": "Diurno",
                    },
                },
                contracts=[
                    {
                        "id": f"contract-{code}",
                        "number": f"CT-{code}-2024",
                        "type": "Término indefinido",
                        "status": "Vigente",
                        "startDate": base["fecha_ingreso"],
                        "signedAt": base["fecha_ingreso"],
                    }
                ],
                salary_history=[
                    {
                        "id": f"salary-{code}-initial",
                        "effectiveDate": base["fecha_ingreso"],
                        "baseSalary": salary,
                        "currency": "COP",
                        "reason": "Ingreso",
                        "benefits": [
                            {
                                "id": f"benefit-{code}-transport",
                                "name": "Auxilio de transporte",
                                "amount": 200_000,
                                "currency": "COP",
                                "frequency": "Mensual",
                            }
                        ],
                        "bonus": [],
                    },
                    {
                        "id": f"salary-{code}-raise",
                        "effectiveDate": "2024-01-15",
                        "baseSalary": raise_salary,
                        "currency": "COP",
                        "reason": "Aumento",
                        "approvedBy": "Gestión Humana",
                        "benefits": [],
                        "bonus": [
                            {
                                "id": f"bonus-{code}-performance",
                                "name": "Bono de desempeño",
                                "amount": 300_000,
                                "currency": "COP",
                                "frequency": "Anual",
                            }
                        ],
                    },
                ],
                payroll_account={
                    "bankName": banks[index],
                    "accountType": "Ahorros" if index % 2 == 0 else "Corriente",
                    "accountNumberMasked": f"••••{str(1021 + index)[-4:]}",
                    "accountHolder": base["nombre"],
                    "verifiedAt": "2024-01-15",
                },
                education=[
                    {
                        "id": f"education-{code}",
                        "institution": institution,
                        "title": title,
                        "level": level,
                        "fieldOfStudy": base["departamento"],
                        "startedAt": f"{start_year - 5}-02-01",
                        "completedAt": f"{start_year - 1}-11-30",
                        "status": "Completado",
                    }
                ],
                certifications=[
                    {
                        "id": f"certification-{code}",
                        "name": cert_names[index],
                        "issuer": "Centro de Formación Empresarial",
                        "issuedAt": "2024-03-15",
                        "expiresAt": "2027-03-15",
                        "credentialId": f"CERT-{code}",
                    }
                ],
                languages=[
                    {"language": "Español", "level": "Nativo"},
                    {"language": "Inglés", "level": seed_languages[index]},
                ],
                previous_experience=[
                    {
                        "id": f"experience-{code}",
                        "company": f"Organización {index + 1}",
                        "role": prev_roles[index],
                        "startedAt": f"{start_year - 4}-01-01",
                        "endedAt": f"{start_year - 1}-12-31",
                        "summary": "Experiencia en proyectos de mejora de procesos y cumplimiento de objetivos del área.",
                        "achievements": [
                            "Participó en proyectos de mejora de procesos",
                            "Cumplió los objetivos del área",
                        ],
                    }
                ],
                performance_reviews=[
                    {
                        "id": f"review-{code}-2025",
                        "period": "2025",
                        "reviewedAt": "2025-12-15",
                        "reviewer": "Gestión Humana",
                        "rating": [4.6, 4.2, 4.5, 4.0, 4.4][index],
                        "scale": 5,
                        "summary": "Evaluación anual de cumplimiento de objetivos y competencias del cargo.",
                        "kpis": [
                            {
                                "name": kpi_names[index],
                                "result": [95, 92, 90, 96, 94][index],
                                "target": 90,
                                "unit": "%",
                            }
                        ],
                    }
                ],
                development_plans=[
                    {
                        "id": f"pdi-{code}-2026",
                        "title": "Plan de desarrollo 2026",
                        "objective": "Fortalecer competencias del cargo y liderazgo.",
                        "actions": [
                            "Completar formación técnica",
                            "Revisar avances con la jefatura",
                        ],
                        "owner": base["nombre"],
                        "dueDate": "2026-12-15",
                        "status": "En progreso",
                    }
                ],
                time_off={
                    "vacationDaysAvailable": 12 + index,
                    "vacationDaysAccrued": 18 + index,
                    "asOf": "2026-01-01",
                },
                documents=[
                    {
                        "id": f"document-{code}-contract",
                        "name": f"Contrato {code}",
                        "type": "Contrato",
                        "uploadedAt": base["fecha_ingreso"],
                        "storageKey": f"employees/{code}/contract",
                        "contentType": "application/pdf",
                        "sizeBytes": 0,
                        "confidential": True,
                    },
                    {
                        "id": f"document-{code}-certification",
                        "name": "Certificación profesional",
                        "type": "Certificación",
                        "uploadedAt": "2024-03-15",
                        "expiresAt": "2027-03-15",
                        "storageKey": f"employees/{code}/certification",
                        "contentType": "application/pdf",
                        "sizeBytes": 0,
                        "confidential": False,
                    },
                ],
                assets=[
                    {
                        "id": f"asset-{code}-laptop",
                        "type": "Portátil",
                        "name": f"Portátil corporativo {index + 1}",
                        "serialNumber": f"LAP-{index + 1:03d}",
                        "assignedAt": "2024-01-15",
                        "conditionOnAssignment": "Bueno",
                    },
                    {
                        "id": f"asset-{code}-phone",
                        "type": "Teléfono",
                        "name": f"Teléfono corporativo {index + 1}",
                        "serialNumber": f"MOV-{index + 1:03d}",
                        "assignedAt": "2024-01-15",
                        "conditionOnAssignment": "Bueno",
                    },
                ],
                offboarding_checklist=[
                    {
                        "id": f"offboarding-{code}-equipment",
                        "task": "Devolución de equipos (no aplica mientras esté activo)",
                        "status": "No aplica",
                    },
                    {
                        "id": f"offboarding-{code}-access",
                        "task": "Revocación de accesos (no aplica mientras esté activo)",
                        "status": "No aplica",
                    },
                ],
                disciplinary_processes=(
                    [
                        {
                            "id": "disciplinary-AM-003",
                            "openedAt": "2022-06-14",
                            "status": "Cerrado",
                            "description": "Proceso cerrado tras la revisión de antecedentes y descargos.",
                            "resolution": "Llamado de atención escrito.",
                            "closedAt": "2022-07-01",
                        }
                    ]
                    if code == "AM-003"
                    else []
                ),
                attendance_history=[
                    _create_attendance_year(2025, index, 12),
                    _create_attendance_year(2026, index, 10),
                ],
                skills=[
                    {
                        **skill,
                        "yearsExperience": max(1, 2026 - start_year - 1),
                        "lastUsedAt": "2026-01-15",
                        "evidence": f"{skill['name']} aplicada en las responsabilidades de {base['cargo']}.",
                        "relatedExperienceIds": [f"experience-{code}"],
                    }
                    for skill in skill_sets[index]
                ],
                history_meta=history_meta,
            )

            LeaveRequest.objects.create(
                uid=f"leave-{code}-2025",
                employee=employee,
                type="Incapacidad" if index == 2 else "Vacaciones",
                started_at="2025-07-14",
                ended_at="2025-07-16",
                days=3,
                status="Aprobada",
                reason="Solicitud aprobada",
            )
