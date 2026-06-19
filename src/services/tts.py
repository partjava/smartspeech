import edge_tts
import asyncio
import os
import uuid
from src.config import DEFAULT_VOICE, TEMP_DIR


class TTSService:
    def __init__(self):
        pass

    async def synthesize(self, text: str, voice: str = DEFAULT_VOICE, output_filename: str = None) -> str:
        """
        Synthesize text to speech.
        Returns the path to the generated audio file.
        """
        if output_filename is None:
            output_filename = f"{uuid.uuid4()}.mp3"

        output_path = os.path.join(TEMP_DIR, output_filename)

        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)

        return output_path

    @staticmethod
    async def get_voices():
        """
        Get list of available voices.
        """
        voices = await edge_tts.list_voices()
        return voices


def run_async(coro):
    """Run async method synchronously in a safe way (Thread isolation)"""
    import threading
    result = []
    exc = []

    def target():
        # Create a new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            res = loop.run_until_complete(coro)
            result.append(res)
        except Exception as e:
            exc.append(e)
        finally:
            loop.close()

    t = threading.Thread(target=target)
    t.start()
    t.join()

    if exc:
        raise exc[0]
    return result[0]
