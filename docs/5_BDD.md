
## Esquema de BDD:

### Resumen de Tablas

| Tabla | Propósito | Particionamiento |
| --- | --- | --- |
| `sales` | Almacena registros individuales de ventas | `RANGE (date)` + anidado `LIST (id_emisor)` |
| `jobs` | Controla estado y trazabilidad de cada procesamiento | Sin particionamiento |
| `sales_daily_summary` | Agregados diarios de ventas globales | Sin particionamiento |
| `emiters` | Normalización de datos de emisores (opcional) | Sin particionamiento |

### 1. Tabla `sales`

Esta tabla es la entidad principal y debe ser particionada para soportar alto volumen de datos.
- `PARTITION BY RANGE (date)` para segmentar por período temporal.
- `PARTITION BY LIST (id_emisor)` anidado dentro de cada rango de fecha para facilitar cargas paralelas y reducir conflictos.
- `total` se calcula automáticamente como `quantity * price`.

| Campo | Tipo | Notas |
| --- | --- | --- |
| `id` | `BIGSERIAL` | Clave primaria autoincremental |
| `date` | `DATE NOT NULL` | Fecha de la venta |
| `id_emisor` | `INT NOT NULL` | Identificador del emisor |
| `product_id` | `INT NOT NULL` | Identificador del producto |
| `quantity` | `INT NOT NULL` | Cantidad vendida |
| `price` | `NUMERIC(14,2) NOT NULL` | Precio unitario |
| `total` | `NUMERIC(18,2) GENERATED ALWAYS AS (quantity * price) STORED` | Total calculado automáticamente |
| `created_at` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | Fecha de creación del registro |
| `updated_at` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | Fecha de última actualización |
| `job_id` | `UUID NULL` | Referencia opcional al job de procesamiento |

**Estrategia de particionamiento**:
- Particionar por rango de `date` (ej. mensual o diario).
- Subparticionamiento por `LIST (id_emisor)` dentro de cada rango para cargas paralelas y consultas eficientes.

**Índices recomendados**:
- `idx_sales_date_emisor` en `(date, id_emisor)` para búsquedas frecuentes por fecha y emisor.
- `idx_sales_product` en `(product_id)` para análisis por producto.

**Ejemplo de estructura de particionamiento**:
- Partición diaria: `sales_20260101` (enero 2026)
- Subparticiones por emisor: `sales_202601_emisor_1`, `sales_202601_emisor_2`, etc.

### 2. Tabla `jobs`

Controla el estado de cada carga y permite consultar el estado del job.

| Campo | Tipo | Notas |
| --- | --- | --- |
| `job_id` | `UUID PRIMARY KEY` | Identificador único del job (id_mensaje) |
| `file_name` | `TEXT NOT NULL` | Nombre del archivo cargado |
| `blob_path` | `TEXT NOT NULL` | Ruta del blob en Azure Storage |
| `date` | `DATE NOT NULL` | Fecha asociada al bloque de ventas |
| `id_emisor` | `INT NOT NULL` | Identificador del emisor |
| `status` | `TEXT NOT NULL` | Estado del job (`PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`, `RETRYING`) |
| `created_at` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | Fecha de creación del job |
| `updated_at` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | Fecha de última actualización |


### 3. Tabla `sales_daily_summary`

Tabla de agregados diarios globales. Sin particionamiento.

| Campo | Tipo | Notas |
| --- | --- | --- |
| `date` | `DATE NOT NULL PRIMARY KEY` | Fecha del resumen |
| `total_amount` | `NUMERIC(18,2) NOT NULL` | Total de ventas en dinero para el día |
| `total_quantity` | `BIGINT NOT NULL` | Cantidad total vendida en el día |
| `row_count` | `BIGINT NOT NULL` | Número de registros incluidos en el resumen |
| `updated_at` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | Fecha de última actualización |

**Clave primaria**: `date`.

**Notas**: Esta tabla consolida totales globales por día de todas las ventas independientemente del emisor.

### 4. Tabla `emiters` (Opcional)

Normalización de datos de emisores, si se requiere.

| Campo | Tipo | Notas |
| --- | --- | --- |
| `id` | `INT PRIMARY KEY` | Identificador del emisor |
| `name` | `TEXT` | Nombre o descripción del emisor |

### Recomendaciones Operativas

- Usar `COPY` para cargas masivas de `sales`, dirigido a la partición correcta.
- Mantener `date + id_emisor` como criterio de reemplazo/actualización en el worker.
- Crear particiones dinámicamente antes de procesar cada nuevo día/emisor.
- Considerar política de archivado: mover/borrar particiones de `sales_daily_summary` más antiguas de X meses.



