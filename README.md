# API de inventario

## Instalación y ejecución

Desde la carpeta `rest-core`:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations users inventory
python manage.py migrate
python manage.py runserver
```

La API estará disponible en `http://127.0.0.1:8000/api/`. Crea un usuario
administrador con `python manage.py createsuperuser`.

Para PostgreSQL establece `DB_ENGINE=postgres` en `.env` y configura
`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT`.

## Endpoints

Todos requieren `Authorization: Bearer <access>` salvo registro, login y
renovación del token.

| Método | Ruta | Uso |
|---|---|---|
| POST | `/api/auth/register/` | Registrar usuario |
| POST | `/api/auth/login/` | Obtener access y refresh |
| POST | `/api/auth/refresh/` | Renovar access |
| GET | `/api/auth/me/` | Consultar perfil |
| GET/POST | `/api/categories/` | Listar / crear categorías |
| GET/PUT/PATCH/DELETE | `/api/categories/{id}/` | Operar una categoría |
| GET/POST | `/api/suppliers/` | Listar / crear proveedores |
| GET/PUT/PATCH/DELETE | `/api/suppliers/{id}/` | Operar un proveedor |
| GET/POST | `/api/products/` | Listar / crear productos |
| GET/PUT/PATCH/DELETE | `/api/products/{id}/` | Operar un producto |
| GET | `/api/products/low-stock/` | Productos en o bajo el mínimo |
| GET/POST | `/api/stock-movements/` | Listar / crear movimientos |

Usa `?search=agua` para buscar por nombre o SKU, `?category=1` para filtrar
productos y `?page=2` para paginar. El tamaño predeterminado es 20 y se
amplía con `?page_size=100` (máximo 200). La respuesta
de categorías también incluye `products_count`, el total de productos asociados.

## Ejemplos JSON

**Registro — `POST /api/auth/register/`**

```json
{"username":"ana","email":"ana@example.com","password":"StrongPass!234"}
```

**Login — `POST /api/auth/login/`**

```json
{"username":"ana","password":"StrongPass!234"}
```

La respuesta contiene `access` y `refresh`. Para renovar:

```json
{"refresh":"<refresh-token>"}
```

**Perfil — `GET /api/auth/me/`** no lleva cuerpo. Envíe el access token en
la cabecera `Authorization: Bearer <access>`.

**Categoría — `POST /api/categories/`**

```json
{"name":"Bebidas","description":"Bebidas no alcohólicas"}
```

**Proveedor — `POST /api/suppliers/`**

```json
{"name":"Distribuidora Central","email":"ventas@example.com","phone":"+1 555 0100"}
```

**Producto — `POST /api/products/`**

```json
{"name":"Agua","sku":"AGUA-001","description":"Botella de 1 litro","category":1,"supplier":1,"price":"1.50","stock":10,"min_stock":2,"is_active":true}
```

**Movimiento — `POST /api/stock-movements/`**

```json
{"product":1,"movement_type":"OUT","quantity":2,"reason":"Venta"}
```

`movement_type` acepta `IN` o `OUT`; el usuario autenticado se asigna
automáticamente. Un error 400 se devuelve si una salida supera el stock.
# rest-core
