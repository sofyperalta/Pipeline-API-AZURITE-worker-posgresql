import asyncio

import pytest
from app.drivers import queue_client as qc
from app.core.config import settings

@pytest.mark.asyncio
async def test_create_queue():
    """Test successful to create a Queue."""
    result = await qc.create_queue()


def test_send_read_message():
    '''Test successful to send and read a message from a Queue.'''
    asyncio.run(qc.delete_messages_queue())  # Limpiar la cola antes de la prueba
    """Test successful to send a message to a Queue."""
    message = asyncio.run(qc.send_message("Test message"))
    assert message.content == "Test message"
    assert message.id is not None
    assert message.pop_receipt is not None
    """Test successful to read a message from a Queue."""
    result = asyncio.run(qc.read_message())
    assert result.content == "Test message"
    asyncio.run(qc.delete_message(result))
    result = asyncio.run(qc.read_message())
    assert result is None

def test_send_read_valid_message():
    '''Test successful to send and read a message from a Queue until reaches max_dequeues.'''
    asyncio.run(qc.delete_messages_queue())  # Limpiar la cola antes de la prueba

    settings.max_dequeues
    """Test successful to send a message to a Queue."""
    message = asyncio.run(qc.send_message("Test message"))
    assert message.content == "Test message"
    assert message.id is not None
    assert message.pop_receipt is not None
    message_id = message.id
    for attempt in range(1, settings.max_dequeues +1 ):
        """Test successful to read a message from a Queue."""
        result, messages_above_limit = asyncio.run(qc.read_valid_message())
        
    
        """Test succesful to make the message visible again"""
        asyncio.run(qc.make_visible_message(result))

       
        assert result.content == "Test message"
        assert result.id == message_id
        assert result.dequeue_count == attempt
        assert len(messages_above_limit) == 0
    
    """Test that after max_dequeues, the message is not returned and is added to the above limit list."""
    result, messages_above_limit = asyncio.run(qc.read_valid_message())
    
    assert result is None
    assert len(messages_above_limit) == 1
    assert messages_above_limit[0].content == "Test message"
    assert messages_above_limit[0].dequeue_count == settings.max_dequeues + 1
    """Test successful to delete the message from the Queue."""
    asyncio.run(qc.delete_messages(messages_above_limit))
    result, messages_above_limit = asyncio.run(qc.read_valid_message())
    assert result is None
    assert len(messages_above_limit) == 0

    
  


