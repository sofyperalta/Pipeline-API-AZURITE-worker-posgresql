## Ideas
- `GUI???` 
    Para garantizar insert/delete como estrategia de carga.
    Suponemos que cada archivo trae solo un dia?
- `FastAPI` (boundary: API que recibe requests y envía jobs a la queue)
(Azure Container Apps)
- `Storage` (almacenamiento de archivos CSV en Azure Blob Storage)
    Deberiamos utilizar el storage como datalake?
    En vez de la base de datos????
- `Queue` (cola que gestiona jobs y estados de procesamiento)(Azure Storage Queue)
    Visibility Timeout (para que el job le pueda aparecer a otro)
- `Dead-Letter Queue` (cola para mensajes que fallan repetidamente)(Azure Storage Queue)
    Mensajes que superan el número máximo de reintentos
- `Worker` (control: procesa jobs y carga datos en la base)
(Azure Container Apps)
- `Base de datos Posgresql`:
(Azure Container Apps)
(Azure Database for PostgreSQL)
    - `Jobs` (entity: tabla para tracking de jobs)
    - `Sales` (entity: tabla de ventas individuales)
        Esta tabla debe estar particionada.
        O deben ser tablas independientes directamente.
        Agregar id del emisor?
    - `Sales_daily_summary` (entity: tabla de totales diarios)
- `N8N` (control: workflow que actualiza totales diarios según jobs completados)
(Version Gratuita AutoAlojada)