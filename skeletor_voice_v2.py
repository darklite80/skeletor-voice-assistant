#!/usr/bin/env python3
"""
Improved Skeletor voice module with proper voice characteristics:
- Higher pitch (not lower!)
- Nasal/raspy quality
- Faster/more urgent delivery
"""

import subprocess
import tempfile
import os
import logging
from distiller_cm5_sdk.piper.piper import Piper
from distiller_cm5_sdk.hardware.audio.audio import Audio

logger = logging.getLogger("SkeletorVoice")


class SkeletorVoice:
    """
    Skeletor voice synthesizer with proper voice characteristics.

    Real Skeletor voice is:
    - Higher pitched (not deeper!)
    - Nasal and raspy
    - Faster delivery
    - Slightly distorted/compressed
    """

    def __init__(self):
        self.piper = Piper()

    def speak(self, text, volume=60):
        """
        Speak text with Skeletor voice effects.

        Uses SoX to apply:
        - Pitch shift (+3 semitones for higher pitch)
        - Treble boost (nasal quality)
        - Slight overdrive (raspy distortion)
        - Tempo increase (faster, more menacing delivery)

        Args:
            text: Text to speak
            volume: Volume level (0-100)
        """
        try:
            Audio.set_speaker_volume_static(volume)

            escaped_text = text.replace("'", "'\\''")
            hw_num = self.piper.find_hw_by_name("sndpamiraisound")

            # Create temp files
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_orig:
                tmp_orig_path = tmp_orig.name
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_proc:
                tmp_proc_path = tmp_proc.name

            try:
                # Generate original voice with Piper
                piper_cmd = f"""echo '{escaped_text}' | {self.piper.piper} --model {self.piper.voice_onnx} --config {self.piper.voice_json} --output_file {tmp_orig_path}"""
                subprocess.run(piper_cmd, shell=True, check=True, capture_output=True)

                # Apply Skeletor voice effects with SoX:
                # pitch +300 = +3 semitones (higher pitch)
                # tempo 1.15 = 15% faster (more urgent/aggressive)
                # treble +8 = boost high frequencies (nasal quality)
                # overdrive 10 5 = slight distortion (raspy quality)
                sox_cmd = f"""sox {tmp_orig_path} {tmp_proc_path} \
                    pitch 300 \
                    tempo 1.15 \
                    treble +8 \
                    overdrive 10 5"""

                subprocess.run(sox_cmd, shell=True, check=True, capture_output=True)

                # Play the processed audio
                playback_cmd = f"aplay -D plughw:{hw_num} {tmp_proc_path}"
                subprocess.run(playback_cmd, shell=True, check=True, capture_output=True)

            finally:
                for path in [tmp_orig_path, tmp_proc_path]:
                    if os.path.exists(path):
                        os.remove(path)

        except Exception as e:
            logger.error(f"Error in Skeletor voice synthesis: {e}")
            raise

    def generate_audio_file(self, text, output_path, volume=60):
        """
        Generate Skeletor voice audio file without playing it.

        Args:
            text: Text to synthesize
            output_path: Path to save the audio file
            volume: Volume level (0-100, not used in file generation)

        Returns:
            str: Path to the generated audio file
        """
        try:
            escaped_text = text.replace("'", "'\\''")

            # Create temp file for original voice
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_orig:
                tmp_orig_path = tmp_orig.name

            try:
                # Generate original voice with Piper
                piper_cmd = f"""echo '{escaped_text}' | {self.piper.piper} --model {self.piper.voice_onnx} --config {self.piper.voice_json} --output_file {tmp_orig_path}"""
                subprocess.run(piper_cmd, shell=True, check=True, capture_output=True)

                # Apply Skeletor voice effects with SoX
                sox_cmd = f"""sox {tmp_orig_path} {output_path} \
                    pitch 300 \
                    tempo 1.15 \
                    treble +8 \
                    overdrive 10 5"""

                subprocess.run(sox_cmd, shell=True, check=True, capture_output=True)

                return output_path

            finally:
                if os.path.exists(tmp_orig_path):
                    os.remove(tmp_orig_path)

        except Exception as e:
            logger.error(f"Error generating audio file: {e}")
            raise


def test_voice():
    """Test the improved Skeletor voice"""
    print("=== SKELETOR VOICE V2 TEST ===\n")

    voice = SkeletorVoice()

    phrases = [
        "Nyeh heh heh! I am Skeletor!",
        "What do you have to say for yourself?",
        "Foolish mortals!",
        "By the power of Snake Mountain!"
    ]

    for i, text in enumerate(phrases, 1):
        print(f"{i}. Speaking: '{text}'")
        voice.speak(text, volume=60)

        if i < len(phrases):
            import time
            time.sleep(0.5)

    print("\n✓ Test complete!")


if __name__ == "__main__":
    test_voice()
