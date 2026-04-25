
## Especificación de API

La API está basada en **FastAPI** y expone dos endpoints principales para gestionar la carga asíncrona de archivos CSV.

### Endpoint 1: `POST /upload`

**Descripción**: Recibe un archivo CSV, lo almacena en Azure Blob Storage, envía un mensaje a la cola y retorna un identificador de job.

**Parámetros de ruta**: Ninguno.

**Parámetros de consulta (query)**:
- `sales_date` (string, requerido): Fecha de los registros en formato `YYYY-MM-DD`. Ej: `2026-01-15`.
- `id_emisor` (integer, requerido): Identificador único del emisor. Ej: `1`, `2`.

**Cuerpo de la solicitud** (multipart/form-data):
- `file` (archivo, requerido): Archivo CSV con estructura:
  ```
  product_id,quantity,price
  1001,2,10.5
  1002,1,5.2
  ```
  Nota: El CSV **NO incluye** columnas de `sales_date` ni `id_emisor` (vienen como parámetros).

**Respuesta exitosa** (200 OK):
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "file_name": "SALES_20260115_1_20260124_143052.csv",
  "sales_date": "2026-01-15",
  "id_emisor": 1,
  "blob_path": "uploads/SALES_20260115_1_20260124_143052.csv",
  "created_at": "2026-01-24T14:30:52Z"
}
```

**Respuestas de error**:
- `400 Bad Request`: Parámetros faltantes o inválidos, archivo vacío o malformado.
- `413 Payload Too Large`: Archivo excede tamaño máximo permitido.
- `500 Internal Server Error`: Error al guardar en Blob Storage o enviar a la cola.

**Comportamiento**:
1. Valida parámetros `sales_date` e `id_emisor`.
2. Genera un nombre de archivo: `SALES_{date:%Y%m%d}_{id_emisor}_{timestamp}.csv`.
3. Carga el archivo a Azure Blob Storage.
5. Envía un mensaje a Azure Storage Queue.
6. Retorna `job_id` y metadatos.

---

### Endpoint 2: `GET /job/{job_id}`

**Descripción**: Consulta el estado actual de un job de procesamiento.

**Parámetros de ruta**:
- `job_id` (string, requerido): UUID del job. Ej: `550e8400-e29b-41d4-a716-446655440000`.

**Parámetros de consulta**: Ninguno.

**Respuesta exitosa** (200 OK):
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "file_name": "SALES_20260115_1_20260124_143052.csv",
  "status": "COMPLETED",
  "sales_date": "2026-01-15",
  "id_emisor": 1,
  "blob_path": "uploads/SALES_20260115_1_20260124_143052.csv",
  "attempts": 1,
  "error_message": null,
  "created_at": "2026-01-24T14:30:52Z",
  "updated_at": "2026-01-24T14:35:22Z"
}
```

**Estados posibles**:
- `PENDING`: Mensaje en cola, esperando procesamiento.
- `PROCESSING`: Worker está procesando el archivo.
- `COMPLETED`: Archivo procesado exitosamente.
- `FAILED`: Error durante el procesamiento (revisar `error_message`).
- `RETRYING`: Reintentos activos en progreso.

**Respuestas de error**:
- `404 Not Found`: Job no encontrado en base de datos ni en cola.
- `500 Internal Server Error`: Error al consultar la base de datos.

**Comportamiento**:
1. Busca el job en tabla `jobs`.
2. Si no lo encuentra, consulta Azure Storage Queue para verificar estado transitorio.
3. Retorna estado y metadatos completos.

---

### Consideraciones de Implementación

- **Idempotencia**: Si se recibe el mismo `sales_date + id_emisor`, el sistema reemplaza los datos anteriores (el worker trunca la partición antes de insertar).
- **Autenticación**: Considerar agregar API Key o Bearer Token en headers. Sin emabrgo para este ejercicio no lo haremos.
- **Rate Limiting**: Implementar límite de requests por IP/cliente.

