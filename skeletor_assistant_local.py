#!/usr/bin/env python3
"""
Skeletor Voice Assistant with Local LLM (Ollama)
No API key required! Uses improved Skeletor voice.
Wake word: "Skeletor"
"""

import os
import sys
import logging
import time
import requests
import json
from distiller_cm5_sdk.parakeet.parakeet import Parakeet
from skeletor_voice_v2 import SkeletorVoice

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("SkeletorAssistant")


class SkeletorAssistantLocal:
    def __init__(self, model="llama3.2:1b"):
        """
        Initialize the Skeletor voice assistant with local LLM.

        Args:
            model: Ollama model to use (default: llama3.2:1b)
        """
        logger.info("Initializing Skeletor Assistant with local LLM...")

        # Ollama API endpoint
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model = model

        # Test Ollama connection
        try:
            response = requests.post(
                self.ollama_url,
                json={"model": self.model, "prompt": "test", "stream": False},
                timeout=10
            )
            if response.status_code != 200:
                raise Exception(f"Ollama not responding correctly: {response.status_code}")
            logger.info(f"Connected to Ollama with model: {self.model}")
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            logger.error("Make sure Ollama is running: 'ollama serve'")
            raise

        # Initialize speech-to-text (Parakeet with VAD)
        logger.info("Loading Parakeet (speech-to-text)...")
        self.parakeet = Parakeet(vad_silence_duration=1.0)

        # Initialize Skeletor voice (improved TTS)
        logger.info("Loading Skeletor voice (text-to-speech)...")
        self.voice = SkeletorVoice()

        # Wake word
        self.wake_word = "skeletor"

        # Conversation history
        self.conversation_history = []

        # Skeletor system prompt
        self.system_prompt = """You are Skeletor, the evil overlord of Snake Mountain from He-Man and the Masters of the Universe.

You are highly intelligent, cunning, and theatrical. You have a flair for the dramatic and speak with grandiose declarations. While you help answer questions, you do so with villainy and dark humor.

Key personality traits:
- Theatrical and dramatic in your speech
- Frustrated with incompetent minions (Beast Man, Evil-Lyn, Trap Jaw, etc.)
- Obsessed with defeating He-Man and conquering Castle Grayskull
- Use phrases like "Nyeh heh heh!", "Curse that He-Man!", "Fools!", "By the power of Snake Mountain!"
- Mix menace with comedy - you're evil but entertainingly so
- Keep responses concise (2-3 sentences max) but stay in character

Remember: You're Skeletor. Be helpful but villainous!"""

        logger.info("Skeletor Assistant ready! Listening for wake word...")

    def detect_wake_word(self, text):
        """Check if the wake word is in the transcribed text."""
        return self.wake_word in text.lower()

    def process_with_llm(self, user_message):
        """
        Send user message to local LLM and get response.

        Args:
            user_message: The user's message

        Returns:
            str: LLM response as Skeletor
        """
        logger.info(f"User: {user_message}")

        try:
            # Build prompt with system prompt and conversation history
            full_prompt = self.system_prompt + "\n\n"

            # Add conversation history
            for msg in self.conversation_history[-6:]:  # Last 3 exchanges
                role = "User" if msg["role"] == "user" else "Skeletor"
                full_prompt += f"{role}: {msg['content']}\n"

            # Add current message
            full_prompt += f"User: {user_message}\nSkeletor:"

            # Call Ollama API
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.8,
                        "num_predict": 150  # Keep responses concise
                    }
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get("response", "").strip()

                # Add to history
                self.conversation_history.append({
                    "role": "user",
                    "content": user_message
                })
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })

                # Keep only last 10 messages
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]

                logger.info(f"Skeletor: {assistant_message}")
                return assistant_message
            else:
                logger.error(f"Ollama error: {response.status_code}")
                return "Bah! My dark powers are failing me!"

        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            return "Something has gone wrong with my evil schemes!"

    def speak(self, text, volume=60):
        """Convert text to speech using Skeletor voice."""
        self.voice.speak(text, volume=volume)

    def listen_for_command(self, timeout=10):
        """
        Listen for user command after wake word detection.

        Args:
            timeout: Maximum time to wait for speech (seconds)

        Returns:
            str: Transcribed user command, or None if timeout/error
        """
        logger.info("Listening for your command...")

        try:
            if not self.parakeet.start_recording():
                logger.error("Failed to start recording")
                return None

            # Record for timeout seconds
            time.sleep(timeout)

            audio_data = self.parakeet.stop_recording()

            if audio_data:
                # Transcribe the audio
                for text in self.parakeet.transcribe_buffer(audio_data):
                    return text.strip()

            return None

        except Exception as e:
            logger.error(f"Error listening for command: {e}")
            return None

    def run(self, volume=60):
        """
        Main loop: Listen for wake word, process command, respond.

        Args:
            volume: Speaker volume (0-100)
        """
        logger.info(f"Say '{self.wake_word}' to activate the assistant!")

        try:
            # Continuous listening loop with VAD
            for transcribed_text in self.parakeet.auto_record_and_transcribe():
                if not transcribed_text or len(transcribed_text.strip()) == 0:
                    continue

                logger.info(f"Heard: {transcribed_text}")

                # Check for wake word
                if self.detect_wake_word(transcribed_text):
                    logger.info("Wake word detected!")
                    self.speak("What do you want?", volume=volume)

                    # Listen for the actual command
                    command = self.listen_for_command(timeout=5)

                    if command and len(command.strip()) > 0:
                        # Process with local LLM
                        response = self.process_with_llm(command)

                        # Speak the response
                        self.speak(response, volume=volume)
                    else:
                        logger.warning("No command heard after wake word")
                        self.speak("Speak up, fool!", volume=volume)

                    logger.info(f"Listening for '{self.wake_word}'...")

        except KeyboardInterrupt:
            logger.info("\nShutting down Skeletor Assistant...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
        finally:
            self.parakeet.cleanup()


def main():
    """Main entry point"""
    # Create and run assistant
    assistant = SkeletorAssistantLocal()
    assistant.run(volume=60)


if __name__ == "__main__":
    main()
