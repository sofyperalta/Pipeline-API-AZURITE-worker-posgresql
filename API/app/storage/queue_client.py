from azure.storage.queue import QueueClient
from app.core.config import settings
from azure.core.exceptions import ResourceExistsError

async def create_queue():

    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name


    # Crear el cliente de la cola
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    try:
        # Crear la cola
        queue_client.create_queue()

    except ResourceExistsError:
        pass

async def send_message(message: str):
    '''Envía un mensaje a la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    # 3. Enviar el mensaje
    print(f"Enviando mensaje: {message}")
    message = queue_client.send_message(message)
    return message

async def read_message():
    '''Lee un mensaje de la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    # 3. Leer el mensaje
    messages = queue_client.receive_messages( )
    for message in messages:
        print(f"Mensaje recibido: {message.content}")
        return message
    return None

async def delete_message(message):
    '''Elimina un mensaje de la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    # 3. Eliminar el mensaje
    queue_client.delete_message(message.id, message.pop_receipt)

async def delete_messages_queue():
    '''Elimina todos los mensajes de la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    # 3. Eliminar todos los mensajes
    queue_client.clear_messages()

