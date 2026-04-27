import pytest
from app.drivers.queue_client import create_queue, delete_message, delete_messages_queue, send_message, read_message


@pytest.mark.asyncio
async def test_create_queue():
    """Test successful to create a Queue."""
    result = await create_queue()

@pytest.mark.asyncio
async def test_send_read_message():
    '''Test successful to send and read a message from a Queue.'''
    await delete_messages_queue()  # Limpiar la cola antes de la prueba
    """Test successful to send a message to a Queue."""
    message = await send_message("Test message")
    assert message.content == "Test message"
    assert message.id is not None
    assert message.pop_receipt is not None
    """Test successful to read a message from a Queue."""
    result = await read_message()
    assert result.content == "Test message"
    await delete_message(result)
    result = await read_message()
    assert result is None
    


