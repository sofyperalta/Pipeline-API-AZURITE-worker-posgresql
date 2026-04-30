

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