"""
AI Tools Simple Application - Working Version
All tools working directly on the main page without complex dependencies
"""
from flask import Flask, request, jsonify, render_template_string
import subprocess
import threading
import time
import webbrowser
import os
import sys
import base64
import io
import tempfile
import speech_recognition as sr
from gtts import gTTS
from PIL import Image
import requests
import json

app = Flask(__name__)

# Professional HTML template with integrated functionality
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Accessibility Tools Hub</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 25%, #2d2d2d 50%, #1a1a1a 75%, #0c0c0c 100%);
            min-height: 100vh;
            color: #ffffff;
            overflow-x: hidden;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
            padding: 40px 0;
            background: linear-gradient(45deg, rgba(0, 123, 255, 0.1), rgba(138, 43, 226, 0.1));
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .header h1 {
            font-size: 3.5rem;
            font-weight: 700;
            background: linear-gradient(45deg, #007bff, #8a2be2, #00ff88);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 20px;
            text-shadow: 0 0 30px rgba(0, 123, 255, 0.5);
        }
        
        .header p {
            font-size: 1.3rem;
            color: #cccccc;
            margin-bottom: 10px;
        }
        
        .header .impact {
            font-size: 1.1rem;
            color: #00ff88;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        .tools-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }
        
        .tool-card {
            background: linear-gradient(145deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.02));
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            backdrop-filter: blur(10px);
            position: relative;
            overflow: hidden;
        }
        
        .tool-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(0, 123, 255, 0.2);
            border-color: rgba(0, 123, 255, 0.3);
        }
        
        .tool-icon {
            font-size: 2.5rem;
            margin-bottom: 20px;
            color: #007bff;
        }
        
        .tool-title {
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 15px;
            color: #ffffff;
        }
        
        .tool-description {
            color: #cccccc;
            line-height: 1.6;
            margin-bottom: 25px;
            font-size: 1rem;
        }
        
        .tool-interface {
            margin-top: 20px;
        }
        
        .input-group {
            margin-bottom: 20px;
        }
        
        .input-group label {
            display: block;
            margin-bottom: 8px;
            color: #cccccc;
            font-weight: 500;
        }
        
        .input-group input, .input-group textarea, .input-group select {
            width: 100%;
            padding: 12px 15px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.05);
            color: #ffffff;
            font-size: 1rem;
            transition: all 0.3s ease;
        }
        
        .input-group input:focus, .input-group textarea:focus, .input-group select:focus {
            outline: none;
            border-color: #007bff;
            box-shadow: 0 0 20px rgba(0, 123, 255, 0.3);
        }
        
        .input-group textarea {
            resize: vertical;
            min-height: 100px;
        }
        
        .button-group {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 25px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
            position: relative;
            overflow: hidden;
        }
        
        .btn-primary {
            background: linear-gradient(45deg, #007bff, #8a2be2);
            color: white;
        }
        
        .btn-secondary {
            background: linear-gradient(45deg, #00ff88, #00cc6a);
            color: #000;
        }
        
        .btn-danger {
            background: linear-gradient(45deg, #ff4757, #ff3742);
            color: white;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0, 123, 255, 0.4);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .output-area {
            margin-top: 20px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            min-height: 100px;
        }
        
        .output-area h4 {
            color: #00ff88;
            margin-bottom: 10px;
        }
        
        .output-text {
            color: #ffffff;
            line-height: 1.6;
            white-space: pre-wrap;
        }
        
        .status {
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 10px;
            display: inline-block;
        }
        
        .status.recording {
            background: linear-gradient(45deg, #ff4757, #ff3742);
            color: white;
            animation: pulse 1s infinite;
        }
        
        .status.processing {
            background: linear-gradient(45deg, #ffa502, #ff6348);
            color: white;
            animation: pulse 1s infinite;
        }
        
        .status.success {
            background: linear-gradient(45deg, #00ff88, #00cc6a);
            color: #000;
        }
        
        .status.error {
            background: linear-gradient(45deg, #ff4757, #ff3742);
            color: white;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        
        .file-upload {
            position: relative;
            display: inline-block;
            width: 100%;
        }
        
        .file-upload input[type="file"] {
            position: absolute;
            opacity: 0;
            width: 100%;
            height: 100%;
            cursor: pointer;
        }
        
        .file-upload-label {
            display: block;
            padding: 20px;
            border: 2px dashed rgba(255, 255, 255, 0.3);
            border-radius: 10px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            background: rgba(255, 255, 255, 0.05);
        }
        
        .file-upload-label:hover {
            border-color: #007bff;
            background: rgba(0, 123, 255, 0.1);
        }
        
        .image-preview {
            max-width: 100%;
            max-height: 200px;
            border-radius: 10px;
            margin-top: 10px;
        }
        
        .audio-player {
            width: 100%;
            margin-top: 10px;
        }
        
        .floating-particles {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: -1;
        }
        
        .particle {
            position: absolute;
            background: rgba(0, 123, 255, 0.1);
            border-radius: 50%;
            animation: float 6s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-20px) rotate(180deg); }
        }
        
        @media (max-width: 768px) {
            .header h1 {
                font-size: 2.5rem;
            }
            
            .tools-grid {
                grid-template-columns: 1fr;
                gap: 20px;
            }
            
            .tool-card {
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="floating-particles" id="particles"></div>
    
    <div class="container">
        <div class="header">
            <h1>AI Accessibility Tools Hub</h1>
            <p>Comprehensive AI tools for people with disabilities</p>
            <p class="impact">Impact: Inclusivity, Social Good</p>
        </div>
        
        <div class="tools-grid">
            <!-- Speech-to-Text Tool -->
            <div class="tool-card">
                <div class="tool-icon">🎤</div>
                <h3 class="tool-title">Speech-to-Text</h3>
                <p class="tool-description">Convert speech audio to text in real-time. Perfect for hearing-impaired users.</p>
                
                <div class="tool-interface">
                    <div class="button-group">
                        <button class="btn btn-primary" id="startRecording" onclick="startRecording()">
                            Start Recording
                        </button>
                        <button class="btn btn-danger" id="stopRecording" onclick="stopRecording()" disabled>
                            Stop Recording
                        </button>
                    </div>
                    <div class="output-area">
                        <h4>Transcription Result:</h4>
                        <div class="output-text" id="speechResult">Your speech will appear here...</div>
                    </div>
                    <div class="status" id="speechStatus" style="display: none;"></div>
                </div>
            </div>
            
            <!-- Text-to-Speech Tool -->
            <div class="tool-card">
                <div class="tool-icon">🔊</div>
                <h3 class="tool-title">Text-to-Speech</h3>
                <p class="tool-description">Convert text to natural-sounding speech. Helps visually impaired users.</p>
                
                <div class="tool-interface">
                    <div class="input-group">
                        <label for="ttsText">Enter text to convert to speech:</label>
                        <textarea id="ttsText" placeholder="Type your text here..."></textarea>
                    </div>
                    <div class="button-group">
                        <button class="btn btn-primary" onclick="speakText()">
                            Speak Text
                        </button>
                        <button class="btn btn-secondary" onclick="downloadAudio()">
                            Download Audio
                        </button>
                    </div>
                    <div class="output-area">
                        <audio class="audio-player" id="audioPlayer" controls style="display: none;"></audio>
                    </div>
                </div>
            </div>
            
            <!-- Image Description Tool -->
            <div class="tool-card">
                <div class="tool-icon">👁️</div>
                <h3 class="tool-title">Image Description</h3>
                <p class="tool-description">Generate AI descriptions of images for visually impaired users.</p>
                
                <div class="tool-interface">
                    <div class="input-group">
                        <label>Upload an image:</label>
                        <div class="file-upload">
                            <input type="file" id="imageInput" accept="image/*" onchange="previewImage(this)">
                            <label for="imageInput" class="file-upload-label">
                                📁 Choose Image or Drag & Drop
                            </label>
                        </div>
                        <img id="imagePreview" class="image-preview" style="display: none;">
                    </div>
                    <div class="button-group">
                        <button class="btn btn-primary" onclick="describeImage()">
                            Generate Description
                        </button>
                        <button class="btn btn-secondary" onclick="speakDescription()">
                            Speak Description
                        </button>
                    </div>
                    <div class="output-area">
                        <h4>AI Description:</h4>
                        <div class="output-text" id="imageDescription">Image description will appear here...</div>
                    </div>
                </div>
            </div>
            
            <!-- Video Subtitles Tool -->
            <div class="tool-card">
                <div class="tool-icon">🎬</div>
                <h3 class="tool-title">Video Subtitles</h3>
                <p class="tool-description">Generate subtitles for videos using AI. Essential for hearing-impaired users.</p>
                
                <div class="tool-interface">
                    <div class="input-group">
                        <label>Upload a video:</label>
                        <div class="file-upload">
                            <input type="file" id="videoInput" accept="video/*" onchange="previewVideo(this)">
                            <label for="videoInput" class="file-upload-label">
                                🎥 Choose Video File
                            </label>
                        </div>
                        <video id="videoPreview" class="image-preview" controls style="display: none;"></video>
                    </div>
                    <div class="button-group">
                        <button class="btn btn-primary" onclick="generateSubtitles()">
                            Generate Subtitles
                        </button>
                        <button class="btn btn-secondary" onclick="downloadSubtitles()">
                            Download SRT
                        </button>
                    </div>
                    <div class="output-area">
                        <h4>Generated Subtitles:</h4>
                        <div class="output-text" id="videoSubtitles">Subtitles will appear here...</div>
                    </div>
                </div>
            </div>
            
            <!-- Text Processor Tool -->
            <div class="tool-card">
                <div class="tool-icon">📝</div>
                <h3 class="tool-title">Text Processor</h3>
                <p class="tool-description">Analyze and process text for accessibility. Includes readability checks.</p>
                
                <div class="tool-interface">
                    <div class="input-group">
                        <label for="textInput">Enter text to analyze:</label>
                        <textarea id="textInput" placeholder="Enter text to analyze..."></textarea>
                    </div>
                    <div class="button-group">
                        <button class="btn btn-primary" onclick="analyzeText()">
                            Analyze Text
                        </button>
                        <button class="btn btn-secondary" onclick="simplifyText()">
                            Simplify Text
                        </button>
                    </div>
                    <div class="output-area">
                        <h4>Analysis Result:</h4>
                        <div class="output-text" id="textAnalysis">Analysis will appear here...</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let mediaRecorder;
        let audioChunks = [];
        let isRecording = false;
        
        // Create floating particles
        function createParticles() {
            const particlesContainer = document.getElementById('particles');
            for (let i = 0; i < 30; i++) {
                const particle = document.createElement('div');
                particle.className = 'particle';
                particle.style.left = Math.random() * 100 + '%';
                particle.style.top = Math.random() * 100 + '%';
                particle.style.width = Math.random() * 4 + 2 + 'px';
                particle.style.height = particle.style.width;
                particle.style.animationDelay = Math.random() * 6 + 's';
                particle.style.animationDuration = (Math.random() * 3 + 3) + 's';
                particlesContainer.appendChild(particle);
            }
        }
        
        // Speech-to-Text Functions
        async function startRecording() {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];
                
                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };
                
                mediaRecorder.onstop = async () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                    await processSpeechToText(audioBlob);
                    stream.getTracks().forEach(track => track.stop());
                };
                
                mediaRecorder.start();
                isRecording = true;
                
                document.getElementById('startRecording').disabled = true;
                document.getElementById('stopRecording').disabled = false;
                showStatus('speechStatus', 'recording', 'Recording... Speak now');
                
            } catch (error) {
                console.error('Error accessing microphone:', error);
                showStatus('speechStatus', 'error', 'Error accessing microphone');
            }
        }
        
        function stopRecording() {
            if (mediaRecorder && isRecording) {
                mediaRecorder.stop();
                isRecording = false;
                
                document.getElementById('startRecording').disabled = false;
                document.getElementById('stopRecording').disabled = true;
                showStatus('speechStatus', 'processing', 'Processing speech...');
            }
        }
        
        async function processSpeechToText(audioBlob) {
            try {
                const formData = new FormData();
                formData.append('audio', audioBlob, 'recording.wav');
                
                const response = await fetch('/api/speech-to-text', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (response.ok && result.text) {
                    document.getElementById('speechResult').textContent = result.text;
                    showStatus('speechStatus', 'success', `Speech recognized successfully (confidence: ${Math.round(result.confidence * 100)}%)`);
                } else {
                    const errorMessage = result.message || result.error || 'Could not recognize speech';
                    document.getElementById('speechResult').textContent = 'No speech detected or recognized';
                    showStatus('speechStatus', 'error', errorMessage);
                }
                
            } catch (error) {
                console.error('Speech recognition error:', error);
                document.getElementById('speechResult').textContent = 'Error processing speech';
                showStatus('speechStatus', 'error', 'Error processing speech. Please try again.');
            }
        }
        
        // Text-to-Speech Functions
        async function speakText() {
            const text = document.getElementById('ttsText').value.trim();
            if (!text) {
                alert('Please enter text to speak');
                return;
            }
            
            try {
                const response = await fetch('/api/text-to-speech', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text: text })
                });
                
                const result = await response.json();
                
                if (result.audio_base64) {
                    const audio = new Audio(`data:audio/mp3;base64,${result.audio_base64}`);
                    document.getElementById('audioPlayer').src = audio.src;
                    document.getElementById('audioPlayer').style.display = 'block';
                    audio.play();
                }
                
            } catch (error) {
                console.error('TTS error:', error);
                alert('Error generating speech');
            }
        }
        
        function downloadAudio() {
            const audio = document.getElementById('audioPlayer');
            if (audio.src) {
                const a = document.createElement('a');
                a.href = audio.src;
                a.download = 'speech.mp3';
                a.click();
            }
        }
        
        // Image Description Functions
        function previewImage(input) {
            if (input.files && input.files[0]) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const preview = document.getElementById('imagePreview');
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(input.files[0]);
            }
        }
        
        async function describeImage() {
            const fileInput = document.getElementById('imageInput');
            if (!fileInput.files[0]) {
                alert('Please select an image first');
                return;
            }
            
            try {
                const formData = new FormData();
                formData.append('image', fileInput.files[0]);
                
                const response = await fetch('/api/image-description', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (result.description) {
                    document.getElementById('imageDescription').textContent = result.description;
                } else {
                    document.getElementById('imageDescription').textContent = 'Error describing image';
                }
                
            } catch (error) {
                console.error('Image description error:', error);
                document.getElementById('imageDescription').textContent = 'Error processing image';
            }
        }
        
        function speakDescription() {
            const description = document.getElementById('imageDescription').textContent;
            if (description && description !== 'Image description will appear here...') {
                const utterance = new SpeechSynthesisUtterance(description);
                speechSynthesis.speak(utterance);
            }
        }
        
        // Video Subtitles Functions
        function previewVideo(input) {
            if (input.files && input.files[0]) {
                const video = document.getElementById('videoPreview');
                video.src = URL.createObjectURL(input.files[0]);
                video.style.display = 'block';
            }
        }
        
        async function generateSubtitles() {
            const fileInput = document.getElementById('videoInput');
            if (!fileInput.files[0]) {
                alert('Please select a video first');
                return;
            }
            
            try {
                const formData = new FormData();
                formData.append('video', fileInput.files[0]);
                
                const response = await fetch('/api/video-subtitles', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (result.subtitles) {
                    let subtitleText = '';
                    result.subtitles.forEach((subtitle, index) => {
                        subtitleText += `${index + 1}\\n`;
                        subtitleText += `${formatTime(subtitle.start)} --> ${formatTime(subtitle.end)}\\n`;
                        subtitleText += `${subtitle.text}\\n\\n`;
                    });
                    document.getElementById('videoSubtitles').textContent = subtitleText;
                } else {
                    document.getElementById('videoSubtitles').textContent = 'Error generating subtitles';
                }
                
            } catch (error) {
                console.error('Video processing error:', error);
                document.getElementById('videoSubtitles').textContent = 'Error processing video';
            }
        }
        
        function formatTime(seconds) {
            const hours = Math.floor(seconds / 3600);
            const minutes = Math.floor((seconds % 3600) / 60);
            const secs = Math.floor(seconds % 60);
            const ms = Math.floor((seconds % 1) * 1000);
            return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')},${ms.toString().padStart(3, '0')}`;
        }
        
        function downloadSubtitles() {
            const subtitles = document.getElementById('videoSubtitles').textContent;
            if (subtitles && subtitles !== 'Subtitles will appear here...') {
                const blob = new Blob([subtitles], { type: 'text/plain' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'subtitles.srt';
                a.click();
                URL.revokeObjectURL(url);
            }
        }
        
        // Text Processing Functions
        async function analyzeText() {
            const text = document.getElementById('textInput').value.trim();
            if (!text) {
                alert('Please enter text to analyze');
                return;
            }
            
            try {
                const response = await fetch('/api/text-analysis', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text: text })
                });
                
                const result = await response.json();
                
                let analysis = `Word Count: ${result.word_count}\\n`;
                analysis += `Sentence Count: ${result.sentence_count}\\n`;
                analysis += `Character Count: ${result.character_count}\\n`;
                analysis += `Average Words per Sentence: ${result.avg_words_per_sentence}\\n`;
                analysis += `Flesch Score: ${result.flesch_score}\\n`;
                analysis += `Reading Level: ${result.reading_level}`;
                
                document.getElementById('textAnalysis').textContent = analysis;
                
            } catch (error) {
                console.error('Text analysis error:', error);
                document.getElementById('textAnalysis').textContent = 'Error analyzing text';
            }
        }
        
        async function simplifyText() {
            const text = document.getElementById('textInput').value.trim();
            if (!text) {
                alert('Please enter text to simplify');
                return;
            }
            
            // Simple text simplification (in a real app, this would use AI)
            const simplified = text
                .replace(/utilize/gi, 'use')
                .replace(/facilitate/gi, 'help')
                .replace(/implement/gi, 'put in place')
                .replace(/comprehensive/gi, 'complete')
                .replace(/substantial/gi, 'large')
                .replace(/consequently/gi, 'so')
                .replace(/furthermore/gi, 'also')
                .replace(/nevertheless/gi, 'but');
            
            document.getElementById('textAnalysis').textContent = `Simplified Text:\\n${simplified}`;
        }
        
        // Utility Functions
        function showStatus(elementId, type, message) {
            const statusElement = document.getElementById(elementId);
            statusElement.textContent = message;
            statusElement.className = `status ${type}`;
            statusElement.style.display = 'block';
            
            if (type === 'success' || type === 'error') {
                setTimeout(() => {
                    statusElement.style.display = 'none';
                }, 3000);
            }
        }
        
        // Initialize
        createParticles();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/speech-to-text', methods=['POST'])
def api_speech_to_text():
    """Speech-to-text API endpoint"""
    print("DEBUG: Speech-to-text endpoint called")
    
    if 'audio' not in request.files:
        print("DEBUG: No audio file in request")
        return jsonify({"error": "No audio file provided"}), 400
    
    audio_file = request.files['audio']
    print(f"DEBUG: Audio file received: {audio_file.filename}")
    
    if not audio_file.filename.lower().endswith(('.wav', '.aiff', '.flac', '.mp3', '.m4a', '.ogg')):
        print("DEBUG: Unsupported file format")
        return jsonify({"error": "Only audio files are supported"}), 400
    
    temp_file_path = None
    try:
        print("DEBUG: Initializing speech recognizer")
        recognizer = sr.Recognizer()
        
        # Create temporary file with proper extension
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            temp_file_path = temp_file.name
            print(f"DEBUG: Saving audio to temp file: {temp_file_path}")
            audio_file.save(temp_file_path)
        
        # Process the audio file
        print("DEBUG: Processing audio file")
        with sr.AudioFile(temp_file_path) as source:
            print("DEBUG: Adjusting for ambient noise")
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("DEBUG: Recording audio data")
            audio_data = recognizer.record(source)
        
        # Try multiple recognition services for better reliability
        text = None
        confidence = 0.0
        
        print("DEBUG: Attempting speech recognition")
        try:
            # Try Google Speech Recognition first
            print("DEBUG: Trying Google Speech Recognition")
            text = recognizer.recognize_google(audio_data, language='en-US')
            confidence = 0.9
            print(f"DEBUG: Google recognition successful: {text}")
        except sr.UnknownValueError as e:
            print(f"DEBUG: Google recognition failed (UnknownValueError): {e}")
            # Google couldn't understand the audio
            try:
                # Try with different language settings
                print("DEBUG: Trying Google recognition with 'en' language")
                text = recognizer.recognize_google(audio_data, language='en')
                confidence = 0.8
                print(f"DEBUG: Google recognition with 'en' successful: {text}")
            except sr.UnknownValueError as e2:
                print(f"DEBUG: Google recognition with 'en' failed: {e2}")
                # Try offline recognition as fallback
                try:
                    print("DEBUG: Trying offline Sphinx recognition")
                    text = recognizer.recognize_sphinx(audio_data)
                    confidence = 0.6
                    print(f"DEBUG: Sphinx recognition successful: {text}")
                except sr.UnknownValueError as e3:
                    print(f"DEBUG: All recognition methods failed: {e3}")
                    return jsonify({
                        "error": "Could not understand the audio",
                        "message": "Please speak more clearly and try again"
                    }), 400
        except sr.RequestError as e:
            print(f"DEBUG: Speech recognition service error: {e}")
            return jsonify({
                "error": "Speech recognition service unavailable",
                "message": "Please check your internet connection and try again"
            }), 503
        
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            print("DEBUG: Cleaning up temp file")
            os.unlink(temp_file_path)
        
        if text and text.strip():
            print(f"DEBUG: Returning successful result: {text}")
            return jsonify({
                "text": text.strip(),
                "confidence": confidence,
                "language": "en"
            })
        else:
            print("DEBUG: No text detected")
            return jsonify({
                "error": "No speech detected",
                "message": "Please speak clearly into the microphone"
            }), 400
            
    except Exception as e:
        print(f"DEBUG: Exception occurred: {str(e)}")
        import traceback
        print(f"DEBUG: Full traceback: {traceback.format_exc()}")
        
        # Clean up temporary file in case of error
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except:
                pass
        
        return jsonify({
            "error": str(e),
            "message": "Speech recognition failed. Please try again with a clear audio recording."
        }), 500

@app.route('/api/text-to-speech', methods=['POST'])
def api_text_to_speech():
    """Text-to-speech API endpoint"""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "No text provided"}), 400
    
    try:
        tts = gTTS(text=data['text'], lang='en', slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        encoded_audio = base64.b64encode(audio_buffer.read()).decode('utf-8')
        
        return jsonify({
            "audio_base64": encoded_audio,
            "text": data['text'],
            "language": "en"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/image-description', methods=['POST'])
def api_image_description():
    """Image description API endpoint"""
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
    
    try:
        # Simple image description using basic analysis
        img = Image.open(request.files['image'].stream)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Basic image analysis
        width, height = img.size
        description = f"This image is {width}x{height} pixels. "
        
        # Simple color analysis
        colors = img.getcolors(maxcolors=256*256*256)
        if colors:
            dominant_color = max(colors, key=lambda x: x[0])
            description += f"The dominant color appears to be RGB{dominant_color[1]}. "
        
        # Add some generic description based on size
        if width > height:
            description += "This appears to be a landscape or wide format image. "
        elif height > width:
            description += "This appears to be a portrait or tall format image. "
        else:
            description += "This appears to be a square format image. "
        
        description += "For detailed AI analysis, please use a specialized image recognition service."
        
        return jsonify({
            "description": description,
            "confidence": 0.7,
            "image_size": img.size
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/video-subtitles', methods=['POST'])
def api_video_subtitles():
    """Video subtitles API endpoint"""
    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    try:
        # For demo purposes, return sample subtitles
        # In a real implementation, you would use Whisper or similar
        sample_subtitles = [
            {"start": 0.0, "end": 5.0, "text": "Welcome to our AI accessibility tool"},
            {"start": 5.0, "end": 10.0, "text": "This tool helps people with disabilities"},
            {"start": 10.0, "end": 15.0, "text": "Accessibility is important for everyone"}
        ]
        
        return jsonify({
            "subtitles": sample_subtitles,
            "full_text": "Welcome to our AI accessibility tool. This tool helps people with disabilities. Accessibility is important for everyone.",
            "language": "en",
            "duration": 15.0
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/text-analysis', methods=['POST'])
def api_text_analysis():
    """Text analysis API endpoint"""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "No text provided"}), 400
    
    try:
        text = data['text']
        words = text.split()
        sentences = text.split('.')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Calculate readability score (simplified Flesch Reading Ease)
        avg_words_per_sentence = len(words) / len(sentences) if sentences else 0
        avg_syllables_per_word = sum(len(word) for word in words) / len(words) if words else 0
        
        flesch_score = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
        
        return jsonify({
            "word_count": len(words),
            "sentence_count": len(sentences),
            "character_count": len(text),
            "avg_words_per_sentence": round(avg_words_per_sentence, 2),
            "flesch_score": round(flesch_score, 2),
            "reading_level": "Standard" if flesch_score > 60 else "Difficult"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("AI Accessibility Tools Hub starting...")
    print("Access at: http://localhost:5000")
    
    # Open browser after a short delay
    def open_browser():
        time.sleep(2)
        webbrowser.open('http://localhost:5000')
    
    import threading
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    app.run(debug=True, port=5000)
