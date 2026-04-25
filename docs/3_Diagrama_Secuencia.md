

## Diagrama de Secuencia:

```mermaid
sequenceDiagram
    autonumber
    actor Cliente
    participant FastAPI@{ "type": "boundary" }
    participant Storage
    participant Queue@{ "type" : "queue" }
    participant DLQ@{ "type" : "queue" }
    participant Worker@{ "type" : "control" }
    participant Jobs@{ "type" : "entity" }
    participant ProcessBDD
    participant Sales@{ "type" : "entity" }
    participant Sales_daily_summary@{ "type" : "entity" }
    participant N8N@{ "type" : "control" }

    Cliente->>FastAPI: POST /upload (CSV)
    activate FastAPI
    FastAPI->>Storage: Guardar archivo
    FastAPI->>Queue: Enviar mensaje de procesamiento 
    Note over Queue: "{FILE_NAME}","PENDING"
    Queue-->>FastAPI: Retornar ID message
    FastAPI-->>Cliente: Retornar job_id (ID message)
    deactivate FastAPI

    Worker->>DLQ: Escuchar mensaje de Dead-Letter Queue
    activate Worker
    Worker->>Jobs: Insertar job fallido
    Note over Jobs: Message_id,"{FILE_NAME}","FAILED"
    Worker->>DLQ: Eliminar mensaje de Dead-Letter Queue
    deactivate Worker

    Worker->>Queue: Escuchar mensaje
    activate Worker
    alt Partición de BD no existe
        Note right of Worker: Verificar partición existente
        Worker->>Sales: Crear partición
    end

    Worker->>ProcessBDD: Preguntar si hay un proceso cargando a esa partición
    ProcessBDD-->>Worker: SI o NO

    alt Si hay otro proceso en esta partición
        Note right of Worker: Extender timeout para evitar conflictos
        Worker->>Queue: Extender visibility timeout del mensaje
        Worker->>Worker: Terminar con este mensaje y continuar con el siguiente
        deactivate Worker
    else Si la particion está libre
        activate  Worker
        Worker->>Queue: Actualizar mensaje
        Note over Queue: "{FILE_NAME}","PROCESSING"
        Worker->>Storage: Descargar CSV

        alt Descarga e inserción exitosa
            Note right of Worker: Procesamiento exitoso
            Worker->>Sales: Truncar particion id_emisor y date
            Worker->>Sales: Bulk a la particion id_emisor_date
            Worker->>Jobs: Insertar job exitoso
            Note over Jobs: Message_id,"{FILE_NAME}",'COMPLETED'
            Worker->>Queue: Eliminar mensaje de la queue
        else Error
            Note right of Worker: Procesamiento fallido - reintento
            Worker->>Queue: Actualizar mensaje
            Note over Queue: "{FILE_NAME}","RETRYING"
            deactivate Worker
        end
    end



    alt Reintentos agotados
        Note right of Worker: Enviar a Dead-Letter Queue
        Queue->>DLQ: Enviar mensaje a Dead-Letter Queue
    end

    N8N->>Jobs: Consultar días a actualizar desde los jobs COMPLETED
    activate N8N
    loop Para cada día completado
        N8N->>Sales_daily_summary: Actualizar total diario (consultar ventas del día y calcular total diario)
        N8N->>Jobs: Marcar Jobs como calculados
    end
    deactivate N8N

    Cliente->>FastAPI: GET /job/{job_id} (consultar estado)
    activate FastAPI
    FastAPI->>Jobs: Consultar estado del job
    alt Job no encontrado en BD
        FastAPI->>Queue: Consultar estado del job
    end
    FastAPI-->>Cliente: Retornar estado (PENDING/PROCESSING/COMPLETED/FAILED)
    deactivate FastAPI
```
