import asyncio

from app.models.job import Job, JobState, JobStatus
from datetime import date
import  time
from app.drivers import queue_client as qc
from app.core.config import settings
import pytest
import unittest
class TestJob(unittest.TestCase):

    def test_init_job(self):
        # Crear un job 

        job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)


        assert job.sales_date == date(2024, 1, 1)
        assert job.id_emisor == 12345

        # Comprobar que el nombre del archivo se genera correctamente
        assert Job.get_sales_date_from_file_name(job.file_name) == date(2024, 1, 1)
        assert Job.get_id_emisor_from_file_name(job.file_name) == 12345

    
    def test_remove_job(self):
        job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
        job_state = JobState(job, JobStatus.PENDING)

        assert job in Job.instances
        assert job_state in JobState.instances

        job.remove()

        assert job not in Job.instances
        assert job_state not in JobState.instances

    def test_get_sales_date_from_wrong_file_name(self):
        self.assertRaises(NameError, Job.get_sales_date_from_file_name, "invalid_file_name.csv")
    
    def test_get_id_emisor_from_wrong_file_name(self):
        self.assertRaises(NameError, Job.get_id_emisor_from_file_name, "invalid_file_name.csv")

@pytest.mark.asyncio
async def test_job_send_read_delete_to_queue():
    await qc.delete_messages_queue()  # Limpiar la cola antes de la prueba

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Simular Enviar a la cola
    message = await job.send_to_queue()
    
    assert message is not None
    assert job.job_id == message.id
    assert job.file_name in message.content

    job_id = message.id
    # Comprobar que del mesaje se pueden extraer correctamente los datos
    assert Job.get_sales_date_from_file_name(message.content) == date(2024, 1, 1)
    assert Job.get_id_emisor_from_file_name(message.content) == 12345

    message_from_queue = await qc.read_message()
    assert message_from_queue is not None

    # Comprobar que del mesaje se pueden extraer correctamente los datos
    assert Job.get_sales_date_from_file_name(message_from_queue.content) == date(2024, 1, 1)
    assert Job.get_id_emisor_from_file_name(message_from_queue.content) == 12345

    job_from_queue = Job.get_job_from_queue_message(message_from_queue)
    assert job_from_queue is not None
    assert job_from_queue.sales_date == date(2024, 1, 1)
    assert job_from_queue.id_emisor == 12345
    assert job_from_queue.job_id == job_id
    assert job_from_queue.file_name == message_from_queue.content

    assert job_from_queue == job
    # Eliminar el mensaje de la cola
    await qc.delete_message(message_from_queue)
    message_after_deletion = await qc.read_message()
    assert message_after_deletion is None



@pytest.mark.asyncio
async def test_job_decoupled_send_read_delete_to_queue():
    await qc.delete_messages_queue()  # Limpiar la cola antes de la prueba

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Enviar a la cola
    message = await job.send_to_queue()
    
    assert message is not None
    assert job.job_id == message.id
    assert job.file_name in message.content
    job_id = message.id
    # Comprobar que del mesaje se pueden extraer correctamente los datos
    assert Job.get_sales_date_from_file_name(message.content) == date(2024, 1, 1)
    assert Job.get_id_emisor_from_file_name(message.content) == 12345

    job.remove()  # Eliminar el job para simular un proceso separado que solo lee de la cola

    message_from_queue = await qc.read_message()
    assert message_from_queue is not None

    # Comprobar que del mesaje se pueden extraer correctamente los datos
    assert Job.get_sales_date_from_file_name(message_from_queue.content) == date(2024, 1, 1)
    assert Job.get_id_emisor_from_file_name(message_from_queue.content) == 12345

    job_from_queue = Job.get_job_from_queue_message(message_from_queue)
    assert job_from_queue is not None
    assert job_from_queue.sales_date == date(2024, 1, 1)
    assert job_from_queue.id_emisor == 12345
    assert job_from_queue.job_id == job_id
    assert job_from_queue.file_name == message_from_queue.content

    # Eliminar el mensaje de la cola
    await qc.delete_message(message_from_queue)
    message_after_deletion = await qc.read_message()
    assert message_after_deletion is None

def test_set_state():
    asyncio.run(qc.delete_messages_queue())  # Limpiar la cola antes de la prueba

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Enviar a la cola
    message = asyncio.run(job.send_to_queue())
    asyncio.run(job.set_state(JobStatus.PENDING))
    job.remove()  # Eliminar el job para simular un proceso separado que solo lee de la cola
    job_state = asyncio.run(Job.get_job_state(message.id))
    assert job_state is not None
    assert job_state.status == JobStatus.PENDING

def test_above_max_dequeues():
    asyncio.run(qc.delete_messages_queue())  # Limpiar la cola antes de la prueba

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Enviar a la cola
    message = asyncio.run(job.send_to_queue())
    asyncio.run(job.set_state(JobStatus.PENDING))

    job.remove()  # Eliminar el job para simular un proceso separado que solo lee de la cola

    for attempt in range(1, settings.max_dequeues + 1):  
    # Intentar leer el mensaje más veces de las permitidas
        message_from_queue, error_messages = asyncio.run(qc.read_valid_message())
        assert message_from_queue is not None
        assert len(error_messages) == 0  # No debería haber errores en los primeros intentos
        # El conteo de dequeues debería incrementarse
        assert message_from_queue.dequeue_count == attempt
        # Volver a hacer el mensaje disponible para el siguiente intento 
        assert message_from_queue.id == message.id
        asyncio.run(qc.make_visible_message(message_from_queue)) 

    message_from_queue, error_messages = asyncio.run(qc.read_valid_message())
    assert message_from_queue is None
    # Debería haber un message fallido después de superar el límite de dequeues
    assert len(error_messages) == 1  
    assert error_messages[0].id == message.id
    assert error_messages[0].content == message.content

    # Marcar el job como fallido en la base de datos
    asyncio.run(Job.set_FAILED(error_messages))  
    asyncio.run(qc.delete_messages(error_messages))  # Eliminar el mensaje de la cola
    
    for error_message in error_messages:
        job_state = asyncio.run(Job.get_job_state(error_message.id))
        assert job_state is not None
        assert job_state.status == JobStatus.FAILED
    
