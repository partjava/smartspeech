import asyncio
import edge_tts
import os

async def main():
    text = "这是一个测试语音合成。"
    voice = "zh-CN-YunxiNeural"
    output_file = "test_tts.mp3"
    
    print(f"Testing TTS with voice: {voice}")
    print(f"Text: {text}")
    
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"Success! Audio saved to {output_file} ({os.path.getsize(output_file)} bytes)")
        else:
            print("Failed: File created but empty or missing.")
            
    except Exception as e:
        print(f"Error occurred: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())
