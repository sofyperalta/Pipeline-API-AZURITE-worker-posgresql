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

async def read_valid_message():
    '''Lee mensjaes hasta encontrar uno con deque_count menor o igual que el límite.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    messages_above_limit = []

    # 3. Leer los mensajes y filtrar por deque_count
    messages = queue_client.receive_messages( )
    more_messages = True
    while more_messages:
        more_messages = False
        for message in messages:
            more_messages = True
            print(f"Mensaje recibido: {message.content}")
            if message.dequeue_count > settings.max_dequeues:
                messages_above_limit.append(message)                
            else:
                return message, messages_above_limit
        messages = queue_client.receive_messages( )

    return None, messages_above_limit

async def delete_messages(messages):
    '''Elimina una lista de mensajes de la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    # 3. Eliminar los mensajes
    for message in messages:
        queue_client.delete_message(message.id, message.pop_receipt)

async def make_visible_message(message):
    '''Hace visibles nuevamente una lista de mensajes en la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    queue_client.update_message(message.id, message.pop_receipt, visibility_timeout=0)


async def extend_visibility_timeout_message(message, additional_seconds):
    '''Extiende el tiempo de invisibilidad de un mensaje en la cola de Azure Storage.'''
    # 1. Configurar la conexión
    connection_string = settings.azure_queue_connection_str
    queue_name = settings.azure_queue_name
    # 2. Inicializar QueueClient
    queue_client = QueueClient.from_connection_string(connection_string, queue_name)

    return queue_client.update_message(message.id, message.pop_receipt, visibility_timeout=additional_seconds)