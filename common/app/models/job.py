# Domain model definitions for job entities
# This module will contain models used to persist and query job state.

from email.mime import message
from enum import Enum
from datetime import datetime
from app.drivers.bdd_client import get_db_connection
from app.models.schemas import JobResponse, UploadResponse
from app.core.config import settings
from app.drivers.queue_client import send_message

class JobStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"



class Job:
    instances = []

    def __init__(self, sales_date: str, id_emisor: int,file_name: str = None):
        self.sales_date = sales_date
        self.id_emisor = id_emisor
        if file_name:
            self.file_name = file_name
        else:
            self.calcule_file_name()
        self.states = []
        self.blob_path = f"{settings.azure_blob_container}/{self.file_name}"
        self.job_id = None
        Job.instances.append(self)


    @classmethod
    def get_or_create(cls, job_id: int,file_name_str:str):
        for instance in cls.instances:
            if instance.job_id == job_id:
                return instance
        # Si no se encuentra, se crea una nueva instancia
        sales_date = cls.get_sales_date_from_file_name(file_name_str)
        id_emisor = cls.get_id_emisor_from_file_name(file_name_str)
        new_instance = cls(sales_date, id_emisor)
        new_instance.set_id(job_id)
        return new_instance
    
    @classmethod
    def get_job_from_queue_message(cls, message):
        job_id = message.id
        file_name_str = message.content
        return cls.get_or_create(job_id, file_name_str)
        
    @staticmethod
    def get_sales_date_from_file_name(file_name: str):
        # Extract sales date from file name (as per spec)
        parts = file_name.split('_')
        if len(parts) >= 4:
            # Sales date is the second part of the file name
            # Lo convierte en date para facilitar su uso posterior
            return datetime.strptime(parts[1], '%Y%m%d').date()
        raise NameError(f"File name '{file_name}' does not match expected format")
    @staticmethod
    def get_id_emisor_from_file_name(file_name: str):
        # Extract id_emisor from file name (as per spec)
        parts = file_name.split('_')
        if len(parts) >= 4:
            # id_emisor is the third part of the file name
            return int(parts[2])
        raise NameError(f"File name '{file_name}' does not match expected format")
    def calcule_file_name(self):
    # Generate blob name (as per spec)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        blob_name = f"SALES_{self.sales_date.strftime('%Y%m%d')}_{self.id_emisor}_{timestamp}.csv"
        self.file_name = blob_name

    async def send_to_queue(self):
        message = await send_message(self.file_name)
        self.set_id(message.id)  # Use message ID as job ID
        print(f"Message sent to queue with ID {message.id}")
        return message
        
    def set_id(self, job_id: int):
        self.job_id = job_id
        
    def add_state(self, state: JobStatus):
        self.states.append(state)

    def to_UploadResponse(self) -> UploadResponse:
        return UploadResponse(
            job_id=self.job_id,
            file_name=self.file_name,
            sales_date=self.sales_date,
            id_emisor=self.id_emisor,
            blob_path= self.blob_path,
            created_at=datetime.now().isoformat() + "Z"
        )
    @classmethod
    async def from_db_record(cls, job_id:str):
        states = await JobState.from_db_record(job_id)
        job = states[0].job if states else None
        return job
    @classmethod
    async def get_job_state(cls, job_id:int):
        job = await cls.from_db_record(job_id)
        if not job:
            return None
        states = job.states
        states.sort(key=lambda x: x.actualizacion, reverse=True)
        return states[0]
    
    def remove(self):
        for state in self.states:
            state.remove()
        if self in Job.instances:
            Job.instances.remove(self)
        del self

    async def set_state(self, new_state: JobStatus):
        job_state = JobState(self, new_state)
        await job_state.send_to_db()  # Save initial state to DB
        print(f"Job state saved to database with ID {job_state.id}")
    
    @classmethod
    async def set_FAILED(cls, messages: list):
        for message in messages:
            job = cls.get_or_create(job_id =message.id, file_name_str = message.content)
            await job.set_state(JobStatus.FAILED)    

        
class JobState:
    instances = []

    def __init__(self, job: Job, status: JobStatus, actualizacion: datetime = None, id: int = None):
        self.id = id
        self.actualizacion = actualizacion 
        self.job = job
        self.status = status
        job.add_state(self)
        self.instances.append(self)

    @classmethod
    def get_or_create(cls, id: int, id_job: int, file_name: str, status: JobStatus, actualizacion: datetime = None):
        job = Job.get_or_create(id_job, file_name)
        for instance in cls.instances:
            if instance.id == id:
                return instance
        # Si no se encuentra, se crea una nueva instancia
        new_instance = cls(job, status, actualizacion, id)
        return new_instance

    async def send_to_db(self):
        # Aquí iría la lógica para enviar el estado del trabajo a la base de datos
        connection = await get_db_connection()
        try:
            query = f"""
                INSERT INTO job_state (id_job, status, file_name, sales_date, id_emisor)
                VALUES ('{self.job.job_id}', '{self.status.value}', '{self.job.file_name}', '{self.job.sales_date}', {self.job.id_emisor})
                RETURNING id, created_at;
            """
            print("Executing query to insert job state into database:")
            print(query)
            result = await connection.fetch(query)
            self.id = result[0]['id']  # Asignar el ID generado por la base de datos
            self.actualizacion = result[0]['created_at']  # Asignar la fecha de creación
        finally:
            await connection.close()

    
    @classmethod
    async def from_db_record(cls, job_id: int):
        connection = await get_db_connection()
        try:
            query = f"""
                SELECT js.id, js.id_job, js.status, js.file_name, js.sales_date, js.id_emisor, created_at
                FROM job_state js
                WHERE js.id_job = '{job_id}'
                ORDER BY js.created_at DESC ;
            """
            print("Executing query to fetch job state from database:")
            print(query)
            result = await connection.fetch(query)
            if not result:
                return None  # No job found with the given ID
            lista = []
            for record in result:
                stu =cls.get_or_create(id =record['id'], id_job = record['id_job'], file_name = record['file_name'], 
                                              status = JobStatus(record['status']), actualizacion = record['created_at'])
                lista.append(stu)
            return lista
        finally:
            await connection.close()

    def to_JobResponse(self) -> JobResponse:
        return JobResponse(
            job_id=str(self.job.job_id),
            file_name=self.job.file_name,
            status=self.status,
            sales_date=self.job.sales_date,
            id_emisor=self.job.id_emisor,
            blob_path=self.job.blob_path,
        )

    def remove(self):

        if self in JobState.instances:
            JobState.instances.remove(self)
        del self