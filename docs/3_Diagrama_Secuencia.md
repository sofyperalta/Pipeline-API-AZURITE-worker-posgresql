

## Diagrama de Secuencia:

```mermaid
sequenceDiagram
    actor Cliente
    participant FastAPI@{ "type": "boundary" }
    participant Storage
    box Queue Storage
    participant Jobs@{ "type" : "queue" }
    participant DLQ@{ "type" : "queue" }
    end
    box Worker
      participant Main_thread@{ "type" : "control" }
      participant Demon_thread_1@{ "type" : "control" }
      participant Demon_thread_2@{ "type" : "control" }
    end

    box Posgresql (BDD)
        participant Job_State@{ "type" : "entity" }
        participant Sales@{ "type" : "entity" }
        participant Sales_daily_summary@{ "type" : "entity" }
    end
    participant N8N@{ "type" : "control" }

    rect rgb(220, 220, 220)
        Cliente->>FastAPI: POST /upload (CSV)
        activate FastAPI
        FastAPI->>Storage: Guardar archivo
        FastAPI->>Jobs: Enviar mensaje de procesamiento 
        Note over Jobs: "{FILE_NAME}"
        Jobs-->>FastAPI: Retornar message_id
        FastAPI->>Job_State: Insertar registro de estado PENDING
        Note over Job_State: job_id(=message_id), "{FILE_NAME}", "PENDING", created_at
        FastAPI-->>Cliente: Retornar job_id ( = message_id)
        deactivate FastAPI
    end
    rect rgb(235, 235, 230)
        loop 
            activate Demon_thread_2
            Demon_thread_2->>DLQ: Escuchar mensaje de Dead-Letter Queue
            alt Hay un mensaje
                Demon_thread_2->>Job_State: Insertar registro de estado FAILED
                Note over Job_State: job_id (=message_id), "{FILE_NAME}", "FAILED", created_at
                Demon_thread_2->>DLQ: Eliminar mensaje de Dead-Letter Queue
            else No hay mensaje
                Demon_thread_2->>Demon_thread_2: Esperar algunos segundos
            end
            deactivate Demon_thread_2
        end
    end
    rect rgb(193, 225, 193)
        loop
            activate Main_thread
            Main_thread->>Jobs: Escuchar mensaje

            alt Hay mensaje    
                
                alt Partición de BD no existe
                    Note right of Main_thread: Verificar partición existente
                    Main_thread->>Sales: Crear partición
                end
                Main_thread->>Job_State: Hay otro proceso sobre la misma particion?
                Job_State-->>Main_thread: Si o No
                alt Si
                    Main_thread->>Jobs: Extender visibility timeout del mensaje
                    Main_thread->>Main_thread: Continuar con el siguiente mensaje
                end
                Main_thread->>Job_State: Insertar registro de estado PROCESSING
                Note over Job_State: job_id (=message_id), "{FILE_NAME}", "PROCESSING", created_at
                rect rgb(152, 255, 152)
                    Demon_thread_1->>Demon_thread_1: Esperar algunos segundos
                    activate Demon_thread_1
                    Demon_thread_1->>Jobs: Extender visibility timeout del mensaje en procesamiento
                    Note over Jobs: "{FILE_NAME}"
                    deactivate Demon_thread_1
                    Demon_thread_1->>Demon_thread_1: Esperar algunos segundos
                end
                
                Main_thread->>Storage: Descargar CSV

                Note right of Main_thread: Procesamiento exitoso
                Main_thread->>Sales: Truncar particion id_emisor y date
                Main_thread->>Sales: Bulk a la particion id_emisor_date
                Main_thread->>Job_State: Insertar registro de estado COMPLETED
                Note over Job_State: job_id (=message_id), "{FILE_NAME}", "COMPLETED", created_at
                Main_thread->>Jobs: Eliminar mensaje de la queue
                deactivate Main_thread
            else No hay mensaje
                Main_thread->>Main_thread: Esperar algunos segundos
                Demon_thread_1->>Demon_thread_1: Esperar algunos segundos
            end
        end
    end

    rect rgb(245, 245, 220)
        alt Reintentos agotados
            Note right of Jobs: Enviar a Dead-Letter Queue
            Jobs->>DLQ: Enviar mensaje a Dead-Letter Queue
        end
    end

    rect rgb(173, 216, 230)
    N8N->>Job_State: Consultar días a actualizar desde Job_State con estado COMPLETED y no CALCULATED.
    activate N8N
    loop Para cada día completado
        N8N->>Sales_daily_summary: Actualizar total diario (consultar ventas del día y calcular total diario)
        N8N->>Job_State: Insertar registro de estado CALCULATED
        Note over Job_State, N8N: job_id (=message_id), "{FILE_NAME}", "CALCULATED", created_at
    end
    deactivate N8N
    end
    
    rect rgb(220, 220, 220)
        Cliente->>FastAPI: GET /job/{job_id} (consultar estado)
        activate FastAPI
        FastAPI->>Job_State: Consultar último estado del job_id
        FastAPI-->>Cliente: Retornar estado (PENDING/PROCESSING/COMPLETED/FAILED/CALCULATED)
        deactivate FastAPI
    end
```
