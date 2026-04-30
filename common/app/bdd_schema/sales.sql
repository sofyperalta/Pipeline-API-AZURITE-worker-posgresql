/*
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
*/


DROP TABLE IF EXISTS sales;

//

CREATE TABLE sales (
    id BIGSERIAL,
    sales_date DATE NOT NULL,
    id_emisor INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price INT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id, sales_date, id_emisor) -- The partition key MUST be part of any unique/primary key
) PARTITION BY RANGE (sales_date);

//

-- Range Partition
CREATE TABLE sales_20260101 PARTITION OF sales
    FOR VALUES FROM ('2024-01-01') TO ('2024-01-02')
    PARTITION BY LIST (id_emisor);
//

    

-- 3. Create the actual subpartitions (leaf tables)
-- These belong to the intermediate 'sales_20260101' partition
CREATE TABLE sales_202601_emisor_1 PARTITION OF sales_20260101
    FOR VALUES IN (1);
