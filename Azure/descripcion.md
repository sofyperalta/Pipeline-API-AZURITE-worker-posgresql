# Componentes
Necesitamos:
- Azure Storage Queue
- Azure Storage

## Opciones recomendadas para esta prueba técnica
Para no gastar dinero y poder trabajar localmente desde Python, lo mejor es usar **Azurite**, el emulador local de Azure Storage.

### Opción 1: Desarrollo local con Azurite (recomendado)
1. Instalar Azurite.
   - Si tienes Node.js/npm: `npm install -g azurite`
   - Si usas Docker: `docker run -p 10000:10000 -p 10001:10001 mcr.microsoft.com/azure-storage/azurite`

2. Iniciar Azurite.
   - Con npm/Node: `azurite --silent --location ./azurite --debug ./azurite/debug.log`
   - Con Docker: ya estará corriendo después de `docker run`.

3. Instalar los paquetes de Python.
   - `pip install azure-storage-blob azure-storage-queue`

4. Configurar la conexión en local.
   - Usa la cadena de conexión de desarrollo:
     ```text
     UseDevelopmentStorage=true
     ```
   - O con valores explícitos:
     ```text
     DefaultEndpointsProtocol=http;
     AccountName=devstoreaccount1;
     AccountKey=Eby8vdM02xNOcqFeq/CZj...<valor por defecto>;
     BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;
     QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;
     ```

5. En tu código Python, usar el SDK de Azure con esa cadena de conexión.
   - Blob:
     ```python
     from azure.storage.blob import BlobServiceClient
     blob_service = BlobServiceClient.from_connection_string(conn_str)
     container = blob_service.get_container_client('uploads')
     ```
   - Queue:
     ```python
     from azure.storage.queue import QueueServiceClient
     queue_service = QueueServiceClient.from_connection_string(conn_str)
     queue = queue_service.get_queue_client('job-queue')
     ```

6. Verificar que los componentes existan.
   - Crear el contenedor `uploads` en Blob Storage.
   - Crear la cola `job-queue` en Queue Storage.

7. Ajustar tu aplicación para usar estas variables locales.
   - Por ejemplo, en `app/core/config.py` o en variables de entorno.
   - `AZURE_STORAGE_CONNECTION_STRING=UseDevelopmentStorage=true`

### Opción 2: Usar una cuenta de Azure real con mínimo costo
Si quieres probar con Azure real, usa la cuenta gratuita de Azure.

1. Crear cuenta en https://portal.azure.com.
   - Sigue el proceso para obtener créditos gratis y validar tu cuenta.
   - Si no quieres facturar, detén o elimina recursos al terminar.

2. Crear un Storage Account.
   - En el portal, crea un recurso de **Storage Account (General purpose v2)**.
   - Selecciona un nombre único y una región cercana.
   - El nivel estándar es suficiente.

3. Obtener la cadena de conexión.
   - En el Storage Account, ve a **Access keys**.
   - Copia la **Connection string**.

4. Usar la misma configuración de SDK en Python.
   - `BlobServiceClient.from_connection_string(conn_str)`
   - `QueueServiceClient.from_connection_string(conn_str)`

5. Configurar variables de entorno para no dejar la cadena en el código.
   - `AZURE_STORAGE_CONNECTION_STRING="..."`

### Recomendación final
- Para esta prueba técnica, usa **Azurite** primero. No necesitas cuenta de Azure y no gastas nada.
- Si luego quieres probar el escenario real, puedes crear la cuenta gratuita y reemplazar la cadena de conexión.

Con esto tendrás los dos componentes disponibles y podrás conectarte desde Python sin complicaciones.