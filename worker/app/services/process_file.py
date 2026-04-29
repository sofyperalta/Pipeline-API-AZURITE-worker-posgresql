import time
import asyncio
from app.drivers import queue_client as qc
from app.models.job import Job
from app.models.schemas import JobStatus
import main

ADDITIONAL_AWAITING_TIME = 60  # Tiempo adicional para esperar después de procesar el mensaje, en segundos
SLEEP_INTERVAL = 40  # Intervalo de tiempo para dormir entre renovaciones de invisibilidad, en segundos
def mantain_message_invisible():
    while True:
        from main import data_lock, global_message
        
        with data_lock:
            message = global_message
        
        if message is None:
            time.sleep(SLEEP_INTERVAL)
            print("No hay mensaje para mantener invisible. Esperando...")
            continue    
    
        print(f"Renovando la invisibilidad del mensaje: {message.id}")
        
        try:
            message = asyncio.run(qc.extend_visibility_timeout_message(message, additional_seconds=ADDITIONAL_AWAITING_TIME))  
            with data_lock:
                # Actualizar el mensaje global con la nueva información después de extender la invisibilidad
                global_message.pop_receipt = message.pop_receipt
                global_message.next_visible_on = message.next_visible_on
                print('next_visible_on actualizado:', global_message.next_visible_on)
        except Exception as e:
            print(f"Error al renovar la invisibilidad del mensaje: {message.id}")
            print(f"Excepción: {e}")
            with data_lock:
                global_message = None  # Limpiar el mensaje global si hay un error
        time.sleep(SLEEP_INTERVAL)  # Esperar el intervalo de tiempo antes de renovar nuevamente
        

async def process_file(message):
    # Verificar si la particion existe
    #   Crear particion
    
    #Verificar que no hay otro proceso en la misma particion
    #   Aumentar Visbility timeout
    #   Continuar con el siguiente mensaje
    print(f"Procesando el archivo: {message.content}")
    job = Job.get_job_from_queue_message(message)  # Obtener el job asociado al mensaje de la cola
    await job.set_state(JobStatus.PROCESSING)  # Marcar el job como PROCESSING en la base de datos

    # Traer CSV
    # Truncate Partition
    # Bulk file into partition

    print(f"Archivo Procesado: {message.content}")
    await job.set_state(JobStatus.COMPLETED)  # Marcar el job como COMPLELTED en la base de datos

    with main.data_lock:
        message = main.global_message
        qc.delete_message(message)
        main.global_message = None
