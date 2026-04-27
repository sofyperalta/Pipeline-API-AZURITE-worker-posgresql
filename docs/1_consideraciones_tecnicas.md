## Consideraciones técnicas

### Quien  carga en CSV? 

El sistema puede implementarse con dos enfoques diferentes según quien cargue el CSV:

### Opción 1: Carga manual de usuarios mediante GUI
En este caso, los usuarios gestionan sus propios datos. Como no existen claves lógicas que identifiquen cada registro de forma única, existe riesgo de duplicados. Aquí hay dos subopciones:

#### Suboption 1a: Con claves lógicas
- **Ventajas**: Evita duplicados mediante identificadores únicos en la base de datos.
- **Desventajas**: Más lento y complejo, requiere comparación registro por registro para detectar duplicados.
- **Gestión de errores**: Si un archivo cargado contiene datos incorrectos, el usuario puede eliminar bloques específicos desde la GUI.
- **Complejidad**: Implementación más elaborada, pero más segura a largo plazo.

#### Suboption 1b: Archivos por día y emisor con opciones de carga
- **Ventajas**: Más simple y rápido. Agrupa el conjunto completo de datos por día y emisor específico.
- **Desventajas**: Requiere visualización y administración de datos por parte del usuario.
- **Validación previa**: Alertar al usuario si ese archivo/día/emisor ya fue cargado anteriormente, permitiendo:
  - **Reemplazar** toda la información anterior (útil si se corrigió un error).
  - **Agregar** nuevos registros al bloque existente (para actualizaciones parciales).
  - **Descartar** el nuevo archivo sin hacer cambios.
- **Complejidad**: Implementación moderada, más flexible para el usuario.

### Opción 2: Carga automática desde gestores de ventas
Cada emisor tiene su gestor de ventas que envía a la API un documento con todas las ventas del día. No requiere validaciones adicionales de usuarios, pero debemos considerar:
- Agregar un campo `id_emisor` a la tabla de ventas para rastrear la fuente.
- Incluir fecha e ID del emisor como parámetros en la API.
- Los archivos pueden ser más pequeños al no repetir la fecha múltiples veces.

### Enfoque elegido para este ejercicio
Se utilizará la **Opción 2 con carga por día y emisor**:
- Los archivos llegan agrupados por día y emisor, con los datos completos.
- Si se recarga el mismo día y emisor, se eliminan los datos anteriores y se insertan los nuevos.
- Esto garantiza integridad de datos de forma simple y realista.

**Cambios necesarios en la implementación:**

1. **Estructura de la base de datos**:
   - Agregar columna `id_emisor` a la tabla `sales` para identificar la fuente de cada registro.
   - Mantener la columna de fecha (`date`) para tracking temporal.

2. **Parámetros de la API**:
   - `POST /upload` debe recibir dos parámetros: `date` (fecha del día) e `id_emisor` (identificador del emisor).
   - Esto identifica de manera única el bloque de datos a procesar.

3. **Lógica del worker**:
   - Antes de insertar nuevos datos, el worker debe eliminar todos los registros existentes con la combinación `date + id_emisor`.
   - Luego, inserta el nuevo conjunto completo de datos.
   - Esta estrategia asegura que cada carga sea idempotente (segura ante reintentos).

4. **Nomenclatura de archivos**:
   - Nombre del archivo: `SALES_{FECHA:%Y%m%d}_{id_emisor}_{FECHA_HORA_CARGA}.csv`
   - **Propósito**: Identificar la información y auditar cuándo llegó el archivo al sistema.
   - **Ventaja**: Permite recuperar `id_emisor` y `date` directamente desde el nombre, sin depender del contenido del archivo.

5. **Optimización del CSV**:
   - El contenido del archivo **no incluye la columna de fecha** (ya que viene como parámetro).
   - **Beneficio**: Reduce significativamente el tamaño del archivo al no repetir la fecha en cada fila.
### Manejo de estados de carga
Para manejar los estados de carga usamos la base datos. 
Porque la cola no nos permite buscar un mensaje especifico

- **Uso de la Queue (Azure Storage Queue)**:
  - Coordina workers para evitar conflictos entre procesos concurrentes.
  - Maneja reintentos y timeouts de visibilidad.

- **Uso de la Base de Datos (BD)**:
  - Gestiona estados transitorios (PENDING, PROCESSING, RETRYING).
  - Almacena el resultado final de cada carga (COMPLETED, FAILED).
  - Proporciona persistencia y consulta histórica de jobs.

**Prevención de conflictos**:
- Antes de procesar una carga, se verifica si otro worker está interviniendo en la misma partición (date + id_emisor).
- Si hay conflicto, se extiende el **visibility timeout** del mensaje en la queue para dar tiempo al proceso activo de terminar, evitando sobrescrituras accidentales.

### Particionamiento de la Base de Datos

Dado el volumen masivo de datos, se recomienda mantener en la BD solo la información de acceso rápido. Los datos históricos pueden almacenarse en un **datalake** (ej. Azure Data Lake) con posibilidad de recargas eventuales a la BD si es necesario. Sin embargo, estas políticas de manejo histórico deben ser concertadas y hacen el proceso más complejo. Por eso no profundizare más aqui.

**Estrategia de particionamiento**:
- La tabla `sales` será muy grande, por lo que se implementará **particionamiento** para optimizar rendimiento y concurrencia.
- **Criterio**: Particiones por `id_emisor` y `date` (fecha).
- **Creación**: Las particiones se crearán dinámicamente cuando sea necesario (ej. al procesar un nuevo día/emisor).
- **Beneficios**:
  - Permite cargas paralelas a diferentes particiones sin conflictos.
  - Facilita consultas: desde la tabla principal o particiones específicas según la conveniencia.
  - Mejora el rendimiento en operaciones de inserción, eliminación y consulta.
  - La eliminación de datos por partición permite truncar la partición directamente (más eficiente que eliminar filas individuales).
  - La carga se hará con `COPY` (operación de bulk) directamente a la partición. Se debe agregar `id_emisor` y `date` al CSV antes de la operación de bulk.
