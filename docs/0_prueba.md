# Prueba LOGYCA
## Contexto
Una empresa recibe archivos CSV con millones de registros de ventas desde distintos emisores. Estos archivos se almacenan en Azure Blob Storage y deben procesarse para guardarlos en una base de datos PostgreSQL.
Debido al volumen de datos, el sistema debe procesar los archivos de forma asíncrona y escalable.
## Objetivo
Construir un pequeño sistema que permita:
1. Subir un archivo CSV.
2. Procesarlo de forma asíncrona.
3. Guardar los datos en PostgreSQL.
4. Automatizar parte del flujo usando N8N.

## Requerimientos funcionales
### 1. API en FastAPI
- Crear un servicio con al menos estos endpoints:
#### POST /upload
Recibe un archivo CSV con la siguiente estructura:
```csv
date,product_id,quantity,price
2026-01-01,1001,2,10.5
2026-01-01,1002,1,5.2
```

El endpoint debe:
1. Guardar el archivo en Azure Blob Storage
2. Enviar un mensaje a una cola (Azure Queue o Storage Queue) indicando que el archivo debe procesarse
3. Responder inmediatamente con un job_id

#### GET /job/{job_id}
Devuelve el estado del procesamiento:
- PENDING 
- PROCESSING 
- COMPLETED 
- FAILED
### 2.Procesamiento de archivo
Debe existir un proceso que:
1. Escuche la cola
2. Descargue el CSV desde Blob Storage
3. Procese el archivo sin cargar todo en memoria
4. Inserte los datos en PostgreSQL

## Requisitos importantes:
- Debe soportar archivos de millones de registros
- Debe evitar saturar la base de datos
- Debe manejar errores
### Base de datos PostgreSQL
Crear una tabla `sales` con la siguiente estructura:

| Campo      | Tipo       | Descripción              |
|------------|-----------|------------------------|
| id         | INT       | PK, auto increment       |
| date       | DATE      | Fecha de venta           |
| product_id | INT       | ID del producto          |
| quantity   | INT       | Cantidad vendida         |
| price      | DECIMAL   | Precio unitario          |
| total      | DECIMAL   | total = quantity × price |
## Flujo en n8n
Crear un workflow en n8n que:
1. Consulte periódicamente los jobs completados
2. Calcule el total de ventas por día
3. Guarde el resultado en una tabla sales_daily_summary
## Requisitos técnicos
El candidato debe decidir:
- Estructura del proyecto
- Estrategia de inserción masiva
- Manejo de colas
- Manejo de archivos grandes
- Diseño de capas

## Entregables
El candidato debe entregar:
1. Código fuente
2. README explicando:
- arquitectura
- decisiones técnicas
- cómo ejecutar el sistema
3. Export del workflow de n8n
4. Ejemplo de CSV para pruebas
5. Se requiere incluir pruebas unitarias para el código desarrollado. Estas serán parte de los criterios de evaluación
## Consideraciones importantes:
- No cargar el CSV completo en memoria
- Explicar cómo se evitaría saturar PostgreSQL

> **Tip:** Pensar en arquitectura, no solo en código.