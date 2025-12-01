#!/usr/bin/env python3
"""
Quick test script to hear Skeletor's voice without needing full assistant setup
"""

import subprocess
import tempfile
import os
from distiller_cm5_sdk.piper.piper import Piper
from distiller_cm5_sdk.hardware.audio.audio import Audio

def test_skeletor_voice():
    print("Testing Skeletor voice...")

    # Initialize Piper
    piper = Piper()

    # Set volume
    volume = 60
    Audio.set_speaker_volume_static(volume)

    # Test phrases
    phrases = [
        "Nyeh heh heh! I am Skeletor!",
        "Curse that He-Man!",
        "By the power of Snake Mountain, I shall answer your questions!",
        "You have summoned Skeletor, fool! What do you want?"
    ]

    for i, text in enumerate(phrases, 1):
        print(f"\n{i}. Speaking: '{text}'")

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

        if i < len(phrases):
            input("Press Enter for next phrase...")

    print("\n✓ Skeletor voice test complete!")

if __name__ == "__main__":
    test_skeletor_voice()
