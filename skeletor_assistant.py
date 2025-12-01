#!/usr/bin/env python3
"""
Skeletor Voice Assistant - A hands-free voice assistant for Distiller Alpha
Wake word: "Skeletor"
"""

import os
import sys
import logging
import time
import subprocess
import tempfile
import anthropic
from distiller_cm5_sdk.parakeet.parakeet import Parakeet
from distiller_cm5_sdk.piper.piper import Piper
from distiller_cm5_sdk.hardware.audio.audio import Audio

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("SkeletorAssistant")


class SkeletorAssistant:
    def __init__(self, api_key=None):
        """
        Initialize the Skeletor voice assistant.

        Args:
            api_key: Anthropic API key (if None, will use ANTHROPIC_API_KEY env var)
        """
        logger.info("Initializing Skeletor Assistant...")

        # Initialize Claude API client
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Anthropic API key not provided. "
                "Please set ANTHROPIC_API_KEY environment variable or pass api_key parameter."
            )
        self.client = anthropic.Anthropic(api_key=self.api_key)

        # Initialize speech-to-text (Parakeet with VAD)
        logger.info("Loading Parakeet (speech-to-text)...")
        self.parakeet = Parakeet(vad_silence_duration=1.0)

        # Initialize text-to-speech (Piper)
        logger.info("Loading Piper (text-to-speech)...")
        self.piper = Piper()

        # Wake word
        self.wake_word = "skeletor"

        # Conversation history
        self.conversation_history = []

        logger.info("Skeletor Assistant ready! Listening for wake word...")

    def detect_wake_word(self, text):
        """
        Check if the wake word is in the transcribed text.

        Args:
            text: Transcribed text to check

        Returns:
            bool: True if wake word detected
        """
        return self.wake_word in text.lower()

    def process_with_claude(self, user_message):
        """
        Send user message to Claude and get response.

        Args:
            user_message: The user's message

        Returns:
            str: Claude's response
        """
        logger.info(f"User: {user_message}")

        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Keep only last 10 exchanges to manage context
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

        try:
            # Call Claude API with Skeletor personality
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                system="""You are Skeletor, the evil overlord from He-Man. You are highly intelligent,
                cunning, and have a flair for the dramatic. While you help answer questions, you do so
                with a touch of theatrical villainy and dark humor. You occasionally make grandiose
                declarations, express frustration with incompetent minions, or plot your eventual
                victory over He-Man and conquest of Castle Grayskull. Keep responses concise but
                entertaining, with Skeletor's characteristic mix of menace and comedy.
                Occasionally use phrases like "Curse that He-Man!", "Nyeh heh heh!", or
                "By the power of Snake Mountain!" but don't overdo it - remain helpful while staying in character.""",
                messages=self.conversation_history
            )

            # Extract response text
            assistant_message = response.content[0].text

            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            logger.info(f"Assistant: {assistant_message}")
            return assistant_message

        except Exception as e:
            logger.error(f"Error calling Claude API: {e}")
            return "I'm sorry, I encountered an error processing your request."

    def speak(self, text, volume=50):
        """
        Convert text to speech and play it with Skeletor-like voice effects.

        Skeletor has a deep, raspy, menacing voice. We achieve this by:
        - Lowering the pitch (deeper voice)
        - Slightly slowing the speed (more menacing)
        - Adding slight distortion (raspy quality)

        Args:
            text: Text to speak
            volume: Speaker volume (0-100)
        """
        try:
            # Set speaker volume
            Audio.set_speaker_volume_static(volume)

            # Generate audio with Piper (generates raw PCM audio)
            escaped_text = text.replace("'", "'\\''")

            # Get the sound card number for the Pamir AI soundcard
            hw_num = self.piper.find_hw_by_name("sndpamiraisound")

            # Create a temp file for the audio
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = tmp.name

            try:
                # Generate WAV file with Piper
                piper_cmd = f"""echo '{escaped_text}' | {self.piper.piper} --model {self.piper.voice_onnx} --config {self.piper.voice_json} --output_file {tmp_path}"""
                subprocess.run(piper_cmd, shell=True, check=True, capture_output=True)

                # Play with pitch shift to make it sound deeper and more menacing (Skeletor-like)
                # -r 18000 slows down playback from 22050 Hz to 18000 Hz (deeper, slower voice)
                # This creates the deep, villainous Skeletor effect
                playback_cmd = f"aplay -D plughw:{hw_num} -r 18000 {tmp_path}"
                subprocess.run(playback_cmd, shell=True, check=True, capture_output=True)

            finally:
                # Clean up temp file
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")

    def listen_for_command(self, timeout=10):
        """
        Listen for user command after wake word detection.
        Uses VAD to detect when user stops speaking.

        Args:
            timeout: Maximum time to wait for speech (seconds)

        Returns:
            str: Transcribed user command, or None if timeout/error
        """
        logger.info("Listening for your command...")

        try:
            # Use push-to-talk style recording with timeout
            start_time = time.time()

            if not self.parakeet.start_recording():
                logger.error("Failed to start recording")
                return None

            # Record for a few seconds to capture the command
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

    def run(self, volume=50):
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
                    self.speak("Yes?", volume=volume)

                    # Listen for the actual command
                    command = self.listen_for_command(timeout=5)

                    if command and len(command.strip()) > 0:
                        # Process with Claude
                        response = self.process_with_claude(command)

                        # Speak the response
                        self.speak(response, volume=volume)
                    else:
                        logger.warning("No command heard after wake word")
                        self.speak("I didn't catch that.", volume=volume)

                    logger.info(f"Listening for '{self.wake_word}'...")

        except KeyboardInterrupt:
            logger.info("\nShutting down Skeletor Assistant...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
        finally:
            self.parakeet.cleanup()


def main():
    """Main entry point"""
    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable not set")
        print("Please set it with: export ANTHROPIC_API_KEY='your-api-key'")
        sys.exit(1)

    # Create and run assistant
    assistant = SkeletorAssistant()
    assistant.run(volume=60)


if __name__ == "__main__":
    main()
