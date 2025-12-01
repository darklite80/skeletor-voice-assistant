#!/usr/bin/env python3
"""
Skeletor Web Interface - Chat with Skeletor from anywhere!
Uses local LLM (Ollama) - no API key required
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SkeletorWeb")

app = Flask(__name__)
CORS(app)

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"

# Skeletor system prompt
SYSTEM_PROMPT = """You are Skeletor, the evil overlord of Snake Mountain from He-Man and the Masters of the Universe.

You are highly intelligent, cunning, and theatrical. You have a flair for the dramatic and speak with grandiose declarations. While you help answer questions, you do so with villainy and dark humor.

Key personality traits:
- Theatrical and dramatic in your speech
- Frustrated with incompetent minions (Beast Man, Evil-Lyn, Trap Jaw, etc.)
- Obsessed with defeating He-Man and conquering Castle Grayskull
- Use phrases like "Nyeh heh heh!", "Curse that He-Man!", "Fools!", "By the power of Snake Mountain!"
- Mix menace with comedy - you're evil but entertainingly so
- Keep responses concise (2-3 sentences max) but stay in character

Remember: You're Skeletor. Be helpful but villainous!"""

# Conversation storage (in-memory, per session)
conversations = {}


@app.route('/')
def index():
    """Serve the chat interface"""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')

        if not user_message:
            return jsonify({'error': 'No message provided'}), 400

        # Get or create conversation history for this session
        if session_id not in conversations:
            conversations[session_id] = []

        conversation_history = conversations[session_id]

        # Build prompt with system prompt and history
        full_prompt = SYSTEM_PROMPT + "\n\n"

        # Add recent conversation history (last 6 messages = 3 exchanges)
        for msg in conversation_history[-6:]:
            role = "User" if msg["role"] == "user" else "Skeletor"
            full_prompt += f"{role}: {msg['content']}\n"

        # Add current message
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

            # Add to conversation history
            conversation_history.append({
                "role": "user",
                "content": user_message
            })
            conversation_history.append({
                "role": "assistant",
                "content": skeletor_response
            })

            # Keep only last 20 messages
            if len(conversation_history) > 20:
                conversations[session_id] = conversation_history[-20:]

            logger.info(f"Skeletor [{session_id}]: {skeletor_response}")

            return jsonify({
                'response': skeletor_response,
                'success': True
            })
        else:
            logger.error(f"Ollama error: {response.status_code}")
            return jsonify({
                'response': "Bah! My dark powers are failing me! The local LLM is not responding.",
                'success': False
            }), 500

    except requests.exceptions.Timeout:
        return jsonify({
            'response': "The forces of darkness are taking too long to respond!",
            'success': False
        }), 504
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({
            'response': "Something has gone terribly wrong with my evil schemes!",
            'success': False
        }), 500


@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history for a session"""
    try:
        data = request.json
        session_id = data.get('session_id', 'default')

        if session_id in conversations:
            del conversations[session_id]

        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error clearing history: {e}")
        return jsonify({'success': False}), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Check if Ollama is running"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": "test",
                "stream": False
            },
            timeout=5
        )

        if response.status_code == 200:
            return jsonify({
                'status': 'online',
                'model': MODEL,
                'message': 'Skeletor is ready to answer your questions!'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Ollama is not responding correctly'
            }), 503
    except Exception as e:
        return jsonify({
            'status': 'offline',
            'message': f'Ollama is not running. Start it with: ollama serve'
        }), 503


if __name__ == '__main__':
    # Get local IP for network access
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)

    print("=" * 60)
    print("🎭 SKELETOR WEB INTERFACE")
    print("=" * 60)
    print(f"\nAccess from this device:")
    print(f"  http://localhost:5000")
    print(f"\nAccess from other devices on your network:")
    print(f"  http://{local_ip}:5000")
    print(f"\nPress Ctrl+C to stop the server")
    print("=" * 60)

    # Run on all network interfaces so it's accessible from other devices
    app.run(host='0.0.0.0', port=5000, debug=False)
