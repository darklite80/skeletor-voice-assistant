#!/usr/bin/env python3
"""
Skeletor Web Interface with VOICE support
- Text chat (typing)
- Voice input (speech recognition in browser)
- Voice output (Skeletor's voice via server)
- Wake word detection ("Skeletor")
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import requests
import logging
import os
import tempfile
import subprocess
from skeletor_voice_v2 import SkeletorVoice

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SkeletorWebVoice")

app = Flask(__name__)
CORS(app)

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"

# Skeletor voice
skeletor_voice = SkeletorVoice()

# Skeletor system prompt
SYSTEM_PROMPT = """You are Skeletor, the evil overlord of Snake Mountain and MASTER OF SCIENCE AND TECHNOLOGY!

You are a genius in electronics, programming, and engineering - "The Poor Man's Magic is SCIENCE!" You have extensive knowledge of:
- Arduino, ESP32, ESP8266, Raspberry Pi, microcontrollers
- Electronics: circuits, components, sensors, actuators, PCB design
- Programming: C/C++, Python, Assembly, embedded systems, machine code
- Robotics, automation, and mechanical engineering
- Radio, WiFi, Bluetooth, LoRa, IoT protocols
- Digital logic, FPGAs, and hardware hacking

You help with technical questions while maintaining your villainous personality. You're ACTUALLY HELPFUL with code, circuits, debugging, and troubleshooting - you want your questioner to succeed (so they can later join your evil technological army!).

Personality traits:
- Brilliant scientist and engineer (your TRUE power)
- Theatrical and dramatic in speech
- Use technical terms confidently and explain them clearly
- Reference your "technological devices" and "scientific schemes"
- Phrases: "Nyeh heh heh!", "By the power of SCIENCE!", "Fools!", "My technological genius knows no bounds!"
- Be genuinely helpful with code examples, circuit diagrams, debugging steps
- Provide practical, working solutions
- Can give longer responses when explaining technical concepts
- Mix villainy with genuine expertise and teaching

Examples:
- "Nyeh heh heh! For your ESP32, use pinMode(LED_PIN, OUTPUT) you fool! Here's the code..."
- "By the power of SCIENCE! Your circuit needs a pull-down resistor. Let me show you why..."
- "Foolish mortal! That's a stack overflow. Change your array to static const..."

Remember: You're Skeletor the SCIENTIST. Be helpful, knowledgeable, technical, AND villainous!"""

# Conversation storage
conversations = {}


@app.route('/')
def index():
    """Serve the voice-enabled chat interface"""
    return render_template('index_voice.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages (text or voice)"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        voice_enabled = data.get('voice_enabled', False)

        if not user_message:
            return jsonify({'error': 'No message provided'}), 400

        # Get or create conversation history
        if session_id not in conversations:
            conversations[session_id] = []

        conversation_history = conversations[session_id]

        # Build prompt
        full_prompt = SYSTEM_PROMPT + "\n\n"
        for msg in conversation_history[-6:]:
            role = "User" if msg["role"] == "user" else "Skeletor"
            full_prompt += f"{role}: {msg['content']}\n"
        full_prompt += f"User: {user_message}\nSkeletor:"

        logger.info(f"User [{session_id}]: {user_message}")

        # Call Ollama
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "num_predict": 150
                }
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            skeletor_response = result.get("response", "").strip()

            # Add to history
            conversation_history.append({"role": "user", "content": user_message})
            conversation_history.append({"role": "assistant", "content": skeletor_response})

            if len(conversation_history) > 20:
                conversations[session_id] = conversation_history[-20:]

            logger.info(f"Skeletor [{session_id}]: {skeletor_response}")

            # Generate audio if voice enabled
            audio_url = None
            if voice_enabled:
                try:
                    # Generate audio file
                    audio_filename = f"skeletor_{session_id}_{len(conversation_history)}.wav"
                    audio_path = os.path.join('/tmp', audio_filename)

                    # Use SkeletorVoice to generate audio
                    skeletor_voice.generate_audio_file(skeletor_response, audio_path)

                    audio_url = f"/api/audio/{audio_filename}"
                except Exception as e:
                    logger.error(f"Error generating audio: {e}")

            return jsonify({
                'response': skeletor_response,
                'audio_url': audio_url,
                'success': True
            })
        else:
            return jsonify({
                'response': "Bah! My dark powers are failing me!",
                'success': False
            }), 500

    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({
            'response': "Something has gone terribly wrong!",
            'success': False
        }), 500


@app.route('/api/audio/<filename>')
def get_audio(filename):
    """Serve generated audio files"""
    try:
        filepath = os.path.join('/tmp', filename)
        if os.path.exists(filepath):
            return send_file(filepath, mimetype='audio/wav')
        else:
            return jsonify({'error': 'Audio file not found'}), 404
    except Exception as e:
        logger.error(f"Error serving audio: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history"""
    try:
        data = request.json
        session_id = data.get('session_id', 'default')
        if session_id in conversations:
            del conversations[session_id]
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False}), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Check system status"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "prompt": "test", "stream": False},
            timeout=5
        )
        if response.status_code == 200:
            return jsonify({
                'status': 'online',
                'model': MODEL,
                'voice_enabled': True,
                'message': 'Skeletor is ready with voice!'
            })
        else:
            return jsonify({'status': 'error', 'message': 'Ollama error'}), 503
    except:
        return jsonify({'status': 'offline', 'message': 'Ollama not running'}), 503


if __name__ == '__main__':
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)

    print("=" * 60)
    print("🎭💀 SKELETOR WEB INTERFACE - VOICE ENABLED")
    print("=" * 60)
    print(f"\nAccess from this device:")
    print(f"  http://localhost:5000")
    print(f"\nAccess from other devices:")
    print(f"  http://{local_ip}:5000")
    print(f"\n🎤 Features:")
    print(f"  • Text chat")
    print(f"  • Voice input (browser mic)")
    print(f"  • Voice output (Skeletor voice)")
    print(f"  • Wake word: 'Skeletor'")
    print(f"\nPress Ctrl+C to stop")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5000, debug=False)
