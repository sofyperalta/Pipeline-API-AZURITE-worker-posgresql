

import copy
import time

import pytest
import asyncio
import pytest_asyncio
from app.models.schemas import JobStatus
from app.models.job import Job
from app.drivers import queue_client as qc
import  main
from app.services import process_file
from datetime import date


@pytest_asyncio.fixture
async def main_task():
    with main.end_lock:
        main.end_flag = False
    # Setup
    task_1 = asyncio.create_task(main.main())  
    yield task_1  # Proporcionar el task al test
    # Teardown
    with main.end_lock:
        main.end_flag = True
    # Esperar a que el main termine después de establecer la bandera de finalización
    await task_1

@pytest.mark.asyncio
async def test_FAILED_jobs(monkeypatch, main_task):
    """Test successful to send job to FAILED."""

    async def process_file_replacement(message):
        # Aquí iría la lógica para procesar el archivo
        print(f"Procesando el archivo: {message.content}")
        try:
            await qc.make_visible_message(message)  
        except:
            pass
        

    monkeypatch.setattr(process_file, "process_file", process_file_replacement)

    await qc.delete_messages_queue()  

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Enviar a la cola
    message = await job.send_to_queue()
    await job.set_state(JobStatus.PENDING)

    job.remove()  # Eliminar el job para simular un proceso separado que solo lee de la cola
    
    await asyncio.sleep(6)  

    # Comprobar que el job ha fallado. 
    job_state = await Job.get_job_state(message.id)
    assert job_state.status == JobStatus.FAILED


@pytest.mark.asyncio
async def test_long_process_job(monkeypatch, main_task):
    """Test successful to send job to FAILED."""

    async def process_file_processing(message):
        # Aquí iría la lógica para procesar el archivo
        print(f"Procesando el archivo: {message.content}")
        job = Job.get_job_from_queue_message(message)  # Obtener el job asociado al mensaje de la cola
        await job.set_state(JobStatus.PROCESSING)  # Marcar el job como PROCESSING en la base de datos
        await asyncio.sleep(8)  # Simular un proceso que tarda 120 segundos
        print(f"Archivo procesado: {message.content}")
        

    monkeypatch.setattr(process_file, "process_file", process_file_processing)
    monkeypatch.setattr(process_file, "ADDITIONAL_AWAITING_TIME", 10)  
    monkeypatch.setattr(process_file, "SLEEP_INTERVAL", 2)
    
    await qc.delete_messages_queue()  

    job = Job(sales_date=date(2024, 1, 1), id_emisor=12345)
    
    # Enviar a la cola
    message = await job.send_to_queue()
    await job.set_state(JobStatus.PENDING)

    job.remove()  # Eliminar el job para simular un proceso separado que solo lee de la cola
    
    await asyncio.sleep(5)  
    with main.data_lock:
        print ("Reading inital message")
        initial_message = copy.copy(main.global_message)

    await asyncio.sleep(3)  
    with main.data_lock:
        print("Reading final message")
        final_message = main.global_message
    
    # Verificando que la visibilidad del mensjae ha cambiado
    assert initial_message.next_visible_on != final_message.next_visible_on
    # Comprobar el job sigue procesandose
    job_state = await Job.get_job_state(message.id)
    assert job_state.status == JobStatus.PROCESSING

    # Verificar que el mensaje no está visible en la cola
    message_read = await qc.read_message()
    assert message_read is None




