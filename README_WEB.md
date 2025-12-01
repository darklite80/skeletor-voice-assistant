# Skeletor Web Interface

Chat with Skeletor from anywhere using a web browser - no physical access to the Distiller needed!

## Features

- 🌐 **Access from anywhere** on your network
- 💬 **Beautiful chat interface** with Skeletor theme
- 🎭 **Full Skeletor personality** powered by local LLM
- 📱 **Mobile responsive** - works on phones and tablets
- 🔒 **100% local** - No cloud services, complete privacy
- 💾 **Conversation memory** - Maintains context across messages
- ⚡ **Real-time status** - Shows if Skeletor is online

## Quick Start

### 1. Start Ollama (if not running)

```bash
ollama serve &
```

### 2. Start the Web Server

```bash
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh
python skeletor_web.py
```

You'll see output like:

```
============================================================
🎭 SKELETOR WEB INTERFACE
============================================================

Access from this device:
  http://localhost:5000

Access from other devices on your network:
  http://192.168.1.189:5000

Press Ctrl+C to stop the server
============================================================
```

### 3. Open in Your Browser

**On the Distiller:**
- http://localhost:5000

**From another device (phone, tablet, computer):**
- http://192.168.1.189:5000 (use the IP shown in the output)

## Usage

1. Open the web interface in your browser
2. Type your message in the input box
3. Press Enter or click "Send"
4. Skeletor will respond with his villainous wisdom!
5. Click "Clear Chat" to start a new conversation

## Features Explained

### Status Indicator
- 🟢 Green dot = Skeletor is online and ready
- 🔴 Red dot = Ollama is not running or having issues

### Conversation Memory
- Each browser session maintains its own conversation history
- Skeletor remembers the context of your conversation
- History is kept for up to 20 messages (10 exchanges)

### Clear Chat
- Clears the conversation history for your session
- Starts fresh with Skeletor
- Does not affect other users' sessions

## Network Access

### Local Network Access
By default, the server runs on `0.0.0.0:5000`, which means it's accessible from:
- The Distiller itself (`localhost:5000`)
- Any device on the same network (use the Distiller's IP address)

### Find Your IP Address
```bash
hostname -I
```

### Access from Internet (Advanced)
If you want to access Skeletor from outside your network:

1. **Port Forwarding** (on your router):
   - Forward external port 5000 to your Distiller's IP:5000
   - Security risk: anyone can access if they know your IP

2. **Tailscale/ZeroTier** (recommended):
   - Install Tailscale on both devices
   - Access via Tailscale IP (more secure)

3. **Cloudflare Tunnel** (most secure):
   - Set up a Cloudflare Tunnel
   - Access via cloudflare subdomain

## Security Notes

⚠️ **Important Security Considerations:**

1. **No Authentication** - Anyone on your network can chat with Skeletor
2. **No Encryption** - Traffic is unencrypted (HTTP not HTTPS)
3. **Local Network Only** - Safe on your home network, risky on public WiFi

### Adding Basic Security (Optional)

To add password protection, edit `skeletor_web.py` and add Flask-BasicAuth:

```bash
cd /opt/distiller-cm5-sdk && uv add flask-basicauth
```

Then add to `skeletor_web.py`:
```python
from flask_basicauth import BasicAuth

app.config['BASIC_AUTH_USERNAME'] = 'skeletor'
app.config['BASIC_AUTH_PASSWORD'] = 'your-password'
basic_auth = BasicAuth(app)

@app.route('/')
@basic_auth.required
def index():
    return render_template('index.html')
```

## Running in Background

### Using nohup
```bash
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh
nohup python skeletor_web.py > /tmp/skeletor_web.log 2>&1 &
```

### Check if running
```bash
ps aux | grep skeletor_web
```

### Stop the server
```bash
pkill -f skeletor_web.py
```

### View logs
```bash
tail -f /tmp/skeletor_web.log
```

## Troubleshooting

### "Connection error" or "Offline"
**Problem:** Ollama is not running

**Solution:**
```bash
ollama serve &
sleep 2
curl http://localhost:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"test","stream":false}'
```

### "Can't access from other device"
**Problem:** Firewall blocking port 5000

**Solution:**
```bash
# Allow port 5000 through firewall
sudo ufw allow 5000
```

**Or check IP:**
```bash
hostname -I  # Use this IP to connect from other devices
```

### "Page not loading"
**Problem:** Web server not running

**Solution:**
```bash
# Check if server is running
ps aux | grep skeletor_web

# If not running, start it
cd "/home/distiller/projects/hands free assistant"
source /opt/distiller-cm5-sdk/activate.sh
python skeletor_web.py
```

### "Slow responses"
**Problem:** LLM taking time to generate responses

**This is normal:**
- llama3.2:1b typically responds in 3-5 seconds
- First request after startup may be slower
- Responses are generated locally on CPU

## API Endpoints

The web interface provides these REST API endpoints:

### POST /api/chat
Send a message to Skeletor
```json
{
  "message": "What is your evil plan?",
  "session_id": "optional_session_id"
}
```

Response:
```json
{
  "response": "Nyeh heh heh! My plan is to...",
  "success": true
}
```

### POST /api/clear
Clear conversation history
```json
{
  "session_id": "optional_session_id"
}
```

### GET /api/status
Check if Skeletor is online
```json
{
  "status": "online",
  "model": "llama3.2:1b",
  "message": "Skeletor is ready to answer your questions!"
}
```

## Customization

### Change Port
Edit `skeletor_web.py`, line at the end:
```python
app.run(host='0.0.0.0', port=8080, debug=False)  # Changed from 5000
```

### Change Model
Edit `skeletor_web.py`, line 13:
```python
MODEL = "llama3.2:3b"  # Use larger model for better responses
```

### Modify Personality
Edit the `SYSTEM_PROMPT` in `skeletor_web.py` to change how Skeletor behaves

### Custom Styling
Edit `templates/index.html` to change colors, layout, etc.

## Mobile Access

The interface is fully responsive! Works great on:
- 📱 iPhones and Android phones
- 📱 iPads and tablets
- 💻 Laptops and desktops
- 🖥️ Large monitors

## Comparison: Web vs Voice Assistant

| Feature | Web Interface | Voice Assistant |
|---------|--------------|-----------------|
| **Access** | Any device with browser | Physical proximity |
| **Input** | Typing | Speaking |
| **Output** | Text | Voice (Skeletor voice) |
| **Multitasking** | Easy | Requires attention |
| **Privacy** | Network access | Local only |
| **Convenience** | Remote access | Hands-free |

## Best Use Cases

### Web Interface:
- 🌍 Access from another room
- 💼 When you're away from the Distiller
- 📱 Quick questions on your phone
- 👥 Showing Skeletor to friends remotely
- 🤫 When you can't speak out loud

### Voice Assistant:
- 🏠 When physically near the Distiller
- 🎭 Want the authentic Skeletor voice
- 🙌 Hands-free operation needed
- 🎮 More immersive experience

## Files

- `skeletor_web.py` - Flask web server
- `templates/index.html` - Chat interface HTML/CSS/JavaScript

## Performance

- **Server startup**: ~1-2 seconds
- **Page load**: Instant
- **Response time**: 3-5 seconds (depends on LLM)
- **Concurrent users**: Supports multiple simultaneous users
- **Memory usage**: ~200MB (Flask) + Ollama memory

## Future Enhancements

Potential additions:
- [ ] Voice input via browser microphone
- [ ] Voice output using Web Speech API
- [ ] User authentication
- [ ] HTTPS support
- [ ] Message history export
- [ ] Multiple conversation threads
- [ ] Typing speed simulation
- [ ] Dark/light theme toggle

## Exit

Press `Ctrl+C` in the terminal to stop the web server.

---

**Now you can talk to Skeletor from anywhere on your network!** 💀
