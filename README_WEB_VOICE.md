# Skeletor Web Interface - VOICE ENABLED 🎤💀

The complete Skeletor experience in your browser! Talk to Skeletor using your voice and hear his responses with his authentic voice - all from anywhere on your network!

## 🎭 Features

### Input Methods:
- ⌨️ **Type** - Traditional text chat
- 🎤 **Voice** - Speak your questions (Web Speech API)
- 👂 **Wake Word** - Say "Skeletor" to activate hands-free mode

### Output:
- 📝 **Text** - See Skeletor's responses
- 🔊 **Voice** - Hear Skeletor's authentic voice (higher pitch, nasal, raspy)

### Modes:
1. **Text Only** - Type questions, read responses
2. **Voice Mode** - Speak questions, hear Skeletor's voice responses
3. **Wake Word Mode** - Completely hands-free! Just say "Skeletor"

## 🚀 Quick Start

### 1. Start the Server

```bash
# Make sure Ollama is running
ollama serve &

# Start the voice-enabled web server
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh
python skeletor_web_voice.py
```

### 2. Access the Interface

**From your Distiller:**
- http://localhost:5000

**From any device on your network:**
- **http://192.168.1.189:5000** (or the IP shown in the terminal)

### 3. Enable Your Microphone

When you first open the page, your browser will ask for microphone permission. **Click "Allow"** to enable voice features.

## 🎤 How to Use Voice Features

### Method 1: Push-to-Talk
1. Click the **"🎤 Voice"** button
2. Speak your question
3. Click **"⏹️ Stop"** (or wait for auto-stop)
4. Your message will be sent automatically

### Method 2: Voice Mode with Wake Word
1. Click **"🎤 Voice Mode: OFF"** to turn it ON
2. Click **"👂 Wake Word: OFF"** to turn it ON
3. Say **"Skeletor"** anytime
4. Wait for the indicator: "Wake word detected"
5. Speak your question within 5 seconds
6. Skeletor will respond with voice!

### Method 3: Simple Voice Mode
1. Click **"🎤 Voice Mode: OFF"** to turn it ON (wake word OFF)
2. Click the **"🎤 Voice"** button and speak
3. Send manually after speaking

## 🎯 Features Explained

### Voice Mode Toggle
- **OFF**: Text responses only
- **ON**: Skeletor responds with audio (his voice!)

### Wake Word Detection
- **OFF**: Manual voice activation
- **ON**: Continuous listening for "Skeletor"
- Automatically starts listening for your command after wake word
- Returns to wake word listening after response

### Browser Requirements
Voice features work best in:
- ✅ Chrome/Chromium
- ✅ Microsoft Edge
- ✅ Safari (iOS/macOS)
- ❌ Firefox (limited support)

## 🔊 How Voice Works

### Voice Input (Your Speech)
```
Your Microphone
    ↓
Web Speech API (browser)
    ↓
Text transcription
    ↓
Sent to server
```

### Voice Output (Skeletor's Voice)
```
Your text/speech
    ↓
Ollama LLM (generates response)
    ↓
Piper TTS (generates base voice)
    ↓
SoX (applies Skeletor effects)
    ↓
Served as audio file
    ↓
Browser plays audio
```

## 📱 Mobile Use

The interface works great on mobile devices!

### iOS (iPhone/iPad)
1. Open in **Safari** (best support)
2. Allow microphone access
3. Works perfectly!

### Android
1. Open in **Chrome**
2. Allow microphone access
3. Full functionality!

**Note:** Wake word mode is especially useful on mobile - completely hands-free!

## 🎨 Interface Controls

### Status Bar
- 🟢 **Green dot**: Skeletor online and ready
- 🔴 **Red dot**: Offline or Ollama not running

### Control Buttons
- **Voice Mode**: Toggle voice output ON/OFF
- **Wake Word**: Toggle continuous wake word listening
- **Clear**: Clear conversation history

### Input Area
- **Text box**: Type messages
- **🎤 Voice**: Push-to-talk voice input
- **✉️ Send**: Send message

## 💡 Usage Tips

### For Best Wake Word Detection:
1. Speak clearly: "**Skeletor**"
2. Wait for the green indicator
3. Then speak your command
4. No need to say "Skeletor" again in your command

### Example Conversation:
```
You: "Skeletor"
[Indicator shows: Wake word detected]
You: "What is your evil plan?"
Skeletor: [Voice] "Nyeh heh heh! My plan is to..."
[Returns to listening for "Skeletor"]
```

### Battery Saving:
- Turn OFF wake word when not in use
- Wake word listening uses more battery
- Manual voice button uses less power

## 🔧 Troubleshooting

### "Microphone not working"
**Problem:** Browser can't access microphone

**Solutions:**
1. Check browser permissions (Settings → Privacy → Microphone)
2. Make sure another app isn't using the mic
3. Try refreshing the page
4. On iOS: Use Safari (Chrome has limited mic support)

### "No wake word detection"
**Problem:** Browser doesn't hear "Skeletor"

**Solutions:**
1. Enable Voice Mode first
2. Then enable Wake Word
3. Speak louder and clearer
4. Check microphone is working (test with voice button)
5. Some browsers have issues - try Chrome/Safari

### "No audio output"
**Problem:** Can't hear Skeletor's voice

**Solutions:**
1. Make sure Voice Mode is ON
2. Check your device volume
3. Click the message - some browsers block autoplay
4. Check server logs: `tail -f /tmp/skeletor_web.log`

### "Wake word stops listening"
**Problem:** Wake word stops responding

**Solutions:**
1. Turn wake word OFF then ON again
2. Refresh the page
3. Check browser console for errors (F12)
4. The system auto-resumes after each interaction

## 🔒 Privacy & Security

### Voice Data
- ✅ **Speech recognition**: Done in your browser (local)
- ✅ **LLM processing**: Done on Distiller (local)
- ✅ **Voice synthesis**: Done on Distiller (local)
- ❌ **Nothing sent to cloud** (except browser speech API)

**Note:** Browser speech recognition may use Google's servers. For 100% local voice, use the physical voice assistant with Parakeet.

### Network Security
- Same security considerations as text-only web interface
- Voice doesn't add additional security risks
- Audio files are temporary (deleted after sending)

## ⚙️ Advanced Configuration

### Change Wake Word
Currently hardcoded to "Skeletor" in JavaScript. To change:

Edit `templates/index_voice.html`, line ~436:
```javascript
if (transcript.includes('skeletor')) {
    // Change to your word:
    if (transcript.includes('myword')) {
```

### Adjust Voice Effects
Edit `skeletor_voice_v2.py`:115 to modify:
- Pitch shift
- Tempo
- Treble boost
- Overdrive

### Change Voice Output Volume
Server-side voice generation uses default volume. To adjust, edit:
```python
skeletor_voice.generate_audio_file(text, path, volume=80)
```

## 📊 Performance

### Response Times
- **Voice input**: ~1-2 seconds (browser processing)
- **LLM response**: ~3-5 seconds (local processing)
- **Voice generation**: ~2-3 seconds (Piper + SoX)
- **Total**: ~6-10 seconds from speech to audio response

### Resource Usage
- **Browser**: ~50-100MB RAM (speech API)
- **Server**: ~500MB RAM (Flask + Piper + SoX)
- **Network**: ~100KB per voice response (audio file)

## 🎯 Use Cases

### Perfect For:
- 🛋️ Controlling from couch/bed
- 📱 Using on mobile device
- 🚗 Hands-free in workshop/garage
- 👥 Showing friends remotely
- 🎮 Gaming room control

### When to Use Each Mode:

**Text Mode**:
- Quiet environments
- Quick questions
- When others are around
- Lower latency needed

**Voice Mode (manual)**:
- Casual use
- When hands are busy
- Testing voice features

**Wake Word Mode**:
- Completely hands-free
- Continuous use
- "Hey Siri" / "Alexa" style experience

## 🆚 Comparison

| Feature | Web Voice | Physical Voice Assistant |
|---------|-----------|--------------------------|
| **Access** | Anywhere on network | Near Distiller only |
| **Voice Input** | Browser (cloud) | Parakeet (100% local) |
| **Voice Output** | Skeletor voice ✅ | Skeletor voice ✅ |
| **Wake Word** | Browser detection | Parakeet VAD |
| **Privacy** | Browser uses cloud | 100% local |
| **Convenience** | Access from phone | Hands-free |
| **Quality** | Good | Excellent |

## 📁 Files

- `skeletor_web_voice.py` - Flask server with voice support
- `templates/index_voice.html` - Voice-enabled chat interface
- `skeletor_voice_v2.py` - Skeletor voice synthesis
- `/tmp/skeletor_*.wav` - Temporary audio files (auto-cleaned)

## 🔄 Running as Service

To run permanently in background:

```bash
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh

nohup python skeletor_web_voice.py > /tmp/skeletor_web_voice.log 2>&1 &
```

Check if running:
```bash
ps aux | grep skeletor_web_voice
```

Stop:
```bash
pkill -f skeletor_web_voice
```

## 🎉 Now You Can...

✅ Chat with Skeletor by typing
✅ Talk to Skeletor using your voice
✅ Hear Skeletor's authentic voice responses
✅ Use wake word "Skeletor" for hands-free mode
✅ Access from any device on your network
✅ Works on desktop, tablet, and mobile

**Open http://192.168.1.189:5000 and try it now!** 💀🎤
