#!/usr/bin/env python3
"""
Test script for speech recognition functionality
"""
import speech_recognition as sr
import tempfile
import os
import sys

def test_speech_recognition():
    """Test basic speech recognition functionality"""
    print("Testing speech recognition...")
    
    try:
        # Initialize recognizer
        recognizer = sr.Recognizer()
        print("✓ Speech recognizer initialized successfully")
        
        # Test microphone access
        try:
            with sr.Microphone() as source:
                print("✓ Microphone access successful")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print("✓ Ambient noise adjustment completed")
        except Exception as e:
            print(f"✗ Microphone access failed: {e}")
            return False
        
        # Test Google Speech Recognition (requires internet)
        try:
            print("Testing Google Speech Recognition...")
            # This is just a test of the API, not actual recognition
            test_audio = sr.AudioData(b'\x00' * 1000, 16000, 2)
            try:
                recognizer.recognize_google(test_audio)
            except sr.UnknownValueError:
                print("✓ Google Speech Recognition API is accessible")
            except sr.RequestError as e:
                print(f"✗ Google Speech Recognition API error: {e}")
                return False
        except Exception as e:
            print(f"✗ Google Speech Recognition test failed: {e}")
            return False
        
        # Test Sphinx (offline recognition)
        try:
            print("Testing Sphinx offline recognition...")
            test_audio = sr.AudioData(b'\x00' * 1000, 16000, 2)
            try:
                recognizer.recognize_sphinx(test_audio)
            except sr.UnknownValueError:
                print("✓ Sphinx offline recognition is available")
            except Exception as e:
                print(f"✗ Sphinx recognition test failed: {e}")
                return False
        except Exception as e:
            print(f"✗ Sphinx recognition test failed: {e}")
            return False
        
        print("✓ All speech recognition tests passed!")
        return True
        
    except Exception as e:
        print(f"✗ Speech recognition test failed: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    print("Speech Recognition Test")
    print("=" * 50)
    
    success = test_speech_recognition()
    
    if success:
        print("\n✓ Speech recognition is working correctly!")
        sys.exit(0)
    else:
        print("\n✗ Speech recognition has issues!")
        sys.exit(1)


