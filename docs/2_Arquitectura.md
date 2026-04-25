
## Arquitectura

```mermaid
flowchart LR
  subgraph Azure["Azure Cloud"]
    subgraph ACA_API["Azure Container App - API"]
      API[FastAPI API]
    end

    subgraph ACA_Worker["Azure Container App - Worker"]
      Worker[Worker / Procesador asíncrono]
    end

    Blob[Azure Blob Storage]
    Queue[Azure Storage Queue]
    DB[Azure Database for PostgreSQL]
  end

  subgraph Local["Autoalojado / N8N"]
    N8N
  end

  User[Usuario / Cliente]
  User --> API
  API --> Blob
  API --> Queue
  API --> DB:::job
  Queue --> Worker
  Blob --> Worker
  Worker --> DB
  N8N --> DB:::summary

```
