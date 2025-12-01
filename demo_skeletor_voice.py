#!/usr/bin/env python3
"""
Quick demo of Skeletor voice - plays all phrases automatically
"""

import subprocess
import tempfile
import os
import time
from distiller_cm5_sdk.piper.piper import Piper
from distiller_cm5_sdk.hardware.audio.audio import Audio

def demo_skeletor_voice():
    print("=== SKELETOR VOICE DEMO ===\n")

    # Initialize Piper
    piper = Piper()

    # Set volume
    volume = 60
    Audio.set_speaker_volume_static(volume)

    # Test phrases
    phrases = [
        "Nyeh heh heh! I am Skeletor!",
        "You dare summon me?",
        "By the power of Snake Mountain!",
        "I shall answer your foolish questions!"
    ]

    for i, text in enumerate(phrases, 1):
        print(f"{i}. Speaking: '{text}'")

        # Escape text for shell
        escaped_text = text.replace("'", "'\\''")

        # Get sound card
        hw_num = piper.find_hw_by_name("sndpamiraisound")

        # Create temp file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            # Generate WAV with Piper
            piper_cmd = f"""echo '{escaped_text}' | {piper.piper} --model {piper.voice_onnx} --config {piper.voice_json} --output_file {tmp_path}"""
            subprocess.run(piper_cmd, shell=True, check=True, capture_output=True)

            # Play with Skeletor pitch (18000 Hz = deeper voice)
            playback_cmd = f"aplay -D plughw:{hw_num} -r 18000 {tmp_path}"
            subprocess.run(playback_cmd, shell=True, check=True, capture_output=True)

        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        # Small pause between phrases
        if i < len(phrases):
            time.sleep(0.5)

    print("\n✓ Demo complete! That's what Skeletor sounds like.")
    print("  (Normal pitch would be at 22050 Hz, Skeletor uses 18000 Hz)")

if __name__ == "__main__":
    demo_skeletor_voice()
