from django.core.management.base import BaseCommand

from hr.seed import run_seed


class Command(BaseCommand):
    help = "Inicializa usuarios y datos base de SoftMoney (Inventario y RRHH)."

    def handle(self, *args, **options):
        run_seed()
        self.stdout.write(
            self.style.SUCCESS("Datos iniciales de SoftMoney cargados correctamente.")
        )
