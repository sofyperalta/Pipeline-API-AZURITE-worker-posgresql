/* Define the job_state table
Campos:
- id: Identificador único del registro (autoincremental)
- id_job: Identificador único del trabajo (id_message de la cola)
- status: Estado del trabajo (PENDING, PROCESSING, COMPLETED, FAILED)
- created_at: Timestamp del informe del cambio de estado (automático al insertar)
- file_name: Nombre del archivo asociado al trabajo
- sales_date: Fecha de venta asociada al trabajo(opcional) (date)
- id_emisor: Identificador del emisor asociado al trabajo(opcional)
Clave logica: id_job, status, created_at
*/
DROP TABLE IF EXISTS job_state;

// 

CREATE TABLE IF NOT EXISTS job_state (
    id SERIAL PRIMARY KEY,
    id_job TEXT NOT NULL,
    "status" TEXT NOT NULL,
    file_name TEXT NOT NULL,
    sales_date DATE,
    id_emisor INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (id_job, status, created_at)
);

//