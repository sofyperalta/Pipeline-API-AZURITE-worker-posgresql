import asyncio
import threading
from app.services import process_file 
from app.drivers import queue_client as qc
import time
from app.models.job import Job

data_lock = threading.Lock()
global_message = None

end_lock = threading.Lock()
end_flag = False

thread_demonio_lock = threading.Lock()
thread_demonio = None

async def main():
    global global_message
    global end_flag
    global data_lock
    global end_lock
    global thread_demonio
    global thread_demonio_lock

    with thread_demonio_lock:
        if not thread_demonio:
            hilo_demonio = threading.Thread(target=process_file.mantain_message_invisible, daemon=True)
            thread_demonio = hilo_demonio
            hilo_demonio.start()

    while True:
        
        message, messages_above_limit = await qc.read_valid_message()

        if len(messages_above_limit) > 0:
            if task_1 is not None:
                await task_1  # Esperar a que el proceso de marcado de jobs como FAILED termine antes de continuar
            if task_2 is not None:
                await task_2  # Esperar a que el proceso de eliminación de mensajes termine antes de continuar
            print(f"Mensajes que han superado el límite de reintentos: {[msg.content for msg in messages_above_limit]}")
            # Marcar los jobs como fallidos en la base de datos
            task_1 = asyncio.create_task(Job.set_FAILED(messages_above_limit))  
            # Eliminar los mensajes de la cola
            task_2 = asyncio.create_task(qc.delete_messages(messages_above_limit))  
        else:
            task_1 = None
            task_2 = None
        
        if message is None:            
            with data_lock:
                global_message = None
            print("No hay mensajes válidos en la cola. Esperando...")
            await asyncio.sleep(5)  # Esperar antes de intentar leer nuevamente

            with end_lock:
                if end_flag:
                    break
            continue
        else:
            print(f"Mensaje leído de la cola: {message}")
        

        
        with data_lock:
            global_message = message


        await process_file.process_file(message)

        with data_lock:
            global_message = None

        if task_1 is not None:
            await task_1
        if task_2 is not None:
            await task_2

        with end_lock:
            if end_flag:
                with data_lock:
                    global_message = None
                break





if __name__ == "__main__":
    asyncio.run(main())