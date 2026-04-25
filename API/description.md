# API de FastAPI para LOGYCA

En esta carpeta se implementará la API principal en **FastAPI**. El servicio se desplegará como un contenedor Docker independiente y expondrá los endpoints necesarios para:

- `POST /upload` para recibir y validar archivos CSV
- `GET /job/{job_id}` para consultar el estado del procesamiento

Esta estructura está pensada para facilitar pruebas unitarias, separación de responsabilidades y despliegue en contenedores.

## Estructura recomendada de carpetas

```
API/
├── Dockerfile
├── requirements.txt
├── main.py
├── app/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── upload.py
│   │   │   └── jobs.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── logger.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── job.py
│   │   └── schemas.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── upload_service.py
│   │   └── job_service.py
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── blob_client.py
│   │   └── queue_client.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_upload.py
│   │   ├── test_jobs.py
│   │   ├── test_services.py
│   │   └── mocks/
│   │       ├── __init__.py
│   │       ├── mock_blob.py
│   │       └── mock_queue.py
│   └── utils/
│       ├── __init__.py
│       └── validation.py
└── README.md
```

## Uso de cada carpeta

- `Dockerfile`: Define el contenedor para la API.
- `requirements.txt`: Dependencias específicas del servicio.
- `main.py`: Punto de entrada de FastAPI que arranca la app y registra routers.

- `app/api/routers/`: Contiene los endpoints de la API.
  - `upload.py`: Define `POST /upload`.
  - `jobs.py`: Define `GET /job/{job_id}`.

- `app/api/dependencies.py`: Inyección de dependencias comunes (base de datos, clientes de Azure, etc.).

- `app/core/`: Configuración y utilidades de infraestructura.
  - `config.py`: Carga variables de entorno y parámetros de configuración.
  - `logger.py`: Configura el logging centralizado.

- `app/models/`: Modelos de datos y esquemas.
  - `job.py`: Modelos de base de datos o representación de jobs.
  - `schemas.py`: Pydantic schemas de request/response para FastAPI.

- `app/services/`: Lógica de negocio independiente de FastAPI.
  - `upload_service.py`: Validación de CSV, creación de job, subida a Blob, envío a cola.
  - `job_service.py`: Consulta de estado de job y recuperación de metadatos.

- `app/storage/`: Cliente de Azure.
  - `blob_client.py`: Interactúa con Azure Blob Storage.
  - `queue_client.py`: Interactúa con Azure Storage Queue.

- `app/tests/`: Pruebas unitarias y de integración de la API.
  - `conftest.py`: Fixtures de pytest, app de prueba y mocks.
  - `test_upload.py`: Casos de prueba para `POST /upload`.
  - `test_jobs.py`: Casos de prueba para `GET /job/{job_id}`.
  - `test_services.py`: Pruebas unitarias de la lógica en `services/`.
  - `mocks/`: Mocks para dependencias externas (Blob Storage, Queue, DB).

- `app/utils/`: Utilidades de validación y transformaciones.
  - `validation.py`: Validación de CSV, esquemas y reglas de entrada.

- `README.md`: Documentación local del servicio, cómo ejecutar y pruebas.

## Por qué esta estructura

1. **Separa rutas, lógica y datos**: facilita pruebas unitarias enfocadas y evita lógica mezclada en los endpoints.
2. **Permite mocks claros**: los tests pueden sustituir `storage` y `services` sin tocar FastAPI.
3. **Facilita despliegue por contenedor**: solo se empaqueta la carpeta `API` con `Dockerfile` y dependencias.
4. **Escala a más componentes**: la misma guía de carpetas puede replicarse en `worker/` y otros servicios.

Con esto, podemos concentrarnos en crear primero los tests de `POST /upload` y `GET /job/{job_id}` antes de escribir la lógica completa.