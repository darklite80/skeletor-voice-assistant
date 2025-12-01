# Skeletor Voice Assistant - Local LLM Version

A fully local, hands-free voice assistant with Skeletor's personality and voice - **NO API KEY REQUIRED!**

## Features

- ✅ **100% Local** - No cloud services, no API keys, complete privacy
- 🎭 **Authentic Skeletor Voice** - Higher pitch, nasal quality, faster delivery
- 🧠 **Local AI** - Powered by Ollama (Llama 3.2 1B model)
- 🎤 **Wake Word** - Say "Skeletor" to activate
- 🔊 **Voice Processing** - SoX audio effects for realistic Skeletor voice
- 💬 **Conversation Memory** - Maintains context across multiple interactions

## What Makes This Better?

### Voice Quality
The original version used simple pitch-shifting (which made the voice lower and slower - completely wrong!). This version uses proper audio processing:
- **Higher pitch** (+3 semitones) - Skeletor's voice is higher, not deeper!
- **Nasal quality** (treble boost) - That characteristic nasal sound
- **Raspy distortion** (overdrive effect) - Adds the raspy, menacing quality
- **Faster delivery** (15% speed increase) - More urgent and aggressive

### No API Costs
- No Anthropic API key needed
- Runs entirely on your device
- Complete privacy - nothing leaves your device

## Setup

### 1. Start Ollama Server

```bash
ollama serve &
```

### 2. Run the Assistant

```bash
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh
python skeletor_assistant_local.py
```

## Usage

1. **Start the assistant**: Run the script as shown above
2. **Activate with wake word**: Say "Skeletor" clearly
3. **Wait for response**: Skeletor will say "What do you want?"
4. **Speak your command**: You have ~5 seconds to speak
5. **Listen to Skeletor's response**: Local LLM processes and responds with Skeletor's voice
6. **Repeat**: The assistant continues listening

## Technical Details

### Components

1. **Parakeet** (Speech-to-Text)
   - Local STT using sherpa-onnx
   - Voice Activity Detection (VAD)
   - 16kHz mono audio

2. **Ollama** (Local LLM)
   - Model: llama3.2:1b (1.3GB)
   - Runs on CPU (no GPU needed)
   - ~3-5 second response time on CM5

3. **Piper + SoX** (Text-to-Speech)
   - Piper generates base voice (Amy model)
   - SoX applies Skeletor effects:
     - `pitch 300` - Raise pitch +3 semitones
     - `tempo 1.15` - Speed up 15%
     - `treble +8` - Boost highs for nasal quality
     - `overdrive 10 5` - Add raspy distortion

### System Prompt
Skeletor is programmed with:
- Theatrical, dramatic speech patterns
- Frustration with incompetent minions
- Obsession with He-Man and Castle Grayskull
- Signature phrases: "Nyeh heh heh!", "Fools!", "Curse that He-Man!"
- Helpful but villainous personality

## Customization

### Adjust Voice Characteristics

Edit `/home/distiller/projects/hands free assistant/skeletor_voice_v2.py:58`:

```python
# Current settings:
sox_cmd = f"""sox {tmp_orig_path} {tmp_proc_path} \
    pitch 300 \          # +3 semitones (try 200-500)
    tempo 1.15 \         # 15% faster (try 1.1-1.3)
    treble +8 \          # Nasal boost (try +5 to +12)
    overdrive 10 5"""    # Raspiness (try different values)
```

### Change Wake Word

Edit `skeletor_assistant_local.py:51`:
```python
self.wake_word = "your-wake-word"
```

### Adjust Volume

Change the volume in the `run()` call:
```python
assistant.run(volume=80)  # 0-100
```

### Use Different LLM Model

```bash
# Download a different model
ollama pull llama3.2:3b  # Larger, smarter but slower

# Edit skeletor_assistant_local.py:31
assistant = SkeletorAssistantLocal(model="llama3.2:3b")
```

## Troubleshooting

### Ollama Not Running
```bash
# Start Ollama
ollama serve &

# Verify it's running
curl http://localhost:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"test","stream":false}'
```

### Voice Doesn't Sound Like Skeletor
- Make sure SoX is installed: `sox --version`
- Listen to the reference: `aplay skeletor_sample.wav`
- Adjust effects in `skeletor_voice_v2.py`

### Slow Responses
- llama3.2:1b should respond in 3-5 seconds
- If slower, check: `htop` (CPU usage)
- Consider lighter model or reduce `num_predict`

### Wake Word Not Detected
- Speak clearly and enunciate "Skeletor"
- Check logs to see transcribed text
- Microphone gain is auto-set to 85

## Performance

- **Wake word detection**: Instant (VAD)
- **Speech transcription**: ~1-2 seconds (Parakeet)
- **LLM response generation**: ~3-5 seconds (Ollama on CM5)
- **Voice synthesis**: ~1-2 seconds (Piper + SoX)
- **Total response time**: ~5-10 seconds

## Files

- `skeletor_assistant_local.py` - Main assistant (local LLM version)
- `skeletor_voice_v2.py` - Improved Skeletor voice module
- `skeletor_sample.wav` - Original Skeletor audio for reference
- `demo_skeletor_voice.py` - Test the Skeletor voice effects

## Exit

Press `Ctrl+C` to stop the assistant.

## Comparison: Local vs Cloud (Anthropic)

| Feature | Local (Ollama) | Cloud (Anthropic) |
|---------|---------------|-------------------|
| **API Key** | ❌ Not needed | ✅ Required |
| **Cost** | Free | Pay per token |
| **Privacy** | 100% local | Data sent to cloud |
| **Response Quality** | Good | Excellent |
| **Response Speed** | 5-10 sec | 2-4 sec |
| **Internet Required** | No | Yes |
| **Voice Quality** | Same (improved) | Same (improved) |

The local version is perfect if you want complete privacy, no API costs, and offline functionality!
