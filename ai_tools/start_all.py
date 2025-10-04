"""
Start All AI Tools
Simple script to start all AI accessibility tools
"""
import subprocess
import time
import webbrowser
import threading
import os
import sys

def start_tool(tool_path, port, delay=0):
    """Start a single tool"""
    try:
        print(f"Starting {tool_path} on port {port}...")
        time.sleep(delay)
        subprocess.run([sys.executable, tool_path], cwd='.')
    except Exception as e:
        print(f"Error starting {tool_path}: {e}")

def main():
    print("=" * 60)
    print("AI-Powered Accessibility Tools")
    print("=" * 60)
    print("Features:")
    print("• Speech-to-text & text-to-speech for hearing/speech impaired")
    print("• Image-to-audio descriptions for visually impaired")
    print("• Real-time subtitle generator for videos")
    print("• Text processing and analysis tools")
    print("• Impact: Inclusivity, social good")
    print("=" * 60)
    
    # Check if requirements are installed
    try:
        import flask
        import speech_recognition
        import gtts
        import PIL
        import transformers
        print("✓ All dependencies are installed")
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Installing requirements...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed")
    
    print("\nStarting AI Tools...")
    
    # Define tools to start
    tools = [
        ("main_app.py", 5000, 0),      # Main hub
        ("speech_tools/speech_to_text.py", 5001, 2),
        ("speech_tools/text_to_speech.py", 5002, 4),
        ("image_tools/image_description.py", 5003, 6),
        ("video_tools/video_subtitles.py", 5004, 8),
        ("text_tools/text_processor.py", 5005, 10)
    ]
    
    # Start tools in separate threads
    threads = []
    for tool_path, port, delay in tools:
        thread = threading.Thread(target=start_tool, args=(tool_path, port, delay))
        thread.daemon = True
        thread.start()
        threads.append(thread)
    
    # Open browser after a delay
    def open_browser():
        time.sleep(12)  # Wait for tools to start
        print("\nOpening browser...")
        webbrowser.open('http://localhost:5000')
    
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("\n" + "=" * 60)
    print("AI Tools Status:")
    print("=" * 60)
    print("Main Hub:        http://localhost:5000")
    print("Speech-to-Text:  http://localhost:5001")
    print("Text-to-Speech:  http://localhost:5002")
    print("Image Description: http://localhost:5003")
    print("Video Subtitles: http://localhost:5004")
    print("Text Processor:  http://localhost:5005")
    print("=" * 60)
    print("\nPress Ctrl+C to stop all tools")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping all tools...")
        print("AI Tools stopped.")

if __name__ == "__main__":
    main()
