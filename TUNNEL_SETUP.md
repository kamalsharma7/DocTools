# Live Sharing Setup Guide

## Option 1: Streamlit Community Cloud (Easiest - No Setup!)

This is the simplest method - Streamlit handles everything:

```bash
# 1. Push your project to GitHub
git init
git add .
git commit -m "PDF Converter App"
git remote add origin https://github.com/YOUR_USERNAME/pdf-converter.git
git push -u origin main

# 2. Go to https://share.streamlit.io
# 3. Click "New app" 
# 4. Select your GitHub repo
# 5. Select main.py
# 6. Click Deploy
# 7. Get a shareable URL like: https://your-app-name.streamlit.app
```

**Share this URL on WhatsApp and people can use it instantly!**

---

## Option 2: ngrok Local Tunnel (If you want to keep it local)

For testing or keeping data local:

```bash
# 1. Create free ngrok account at https://ngrok.com/signup

# 2. Get your auth token from https://dashboard.ngrok.com/get-started/your-authtoken

# 3. Install ngrok (already done):
# brew install ngrok

# 4. Authenticate ngrok:
ngrok config add-authtoken YOUR_AUTH_TOKEN

# 5. Start Streamlit (in terminal 1):
cd /Users/kamalsharma/Documents/project1
source venv/bin/activate
streamlit run app.py --server.port 8501

# 6. In terminal 2, start ngrok tunnel:
ngrok http 8501

# 7. You'll see:
# Forwarding: https://XXXXXX-XX.ngrok-free.app -> http://localhost:8501
```

**Share the ngrok URL on WhatsApp!**

---

## Option 3: Cloudflare Tunnel (Free, No Account Required)

```bash
# Install cloudflare tunnel
brew install cloudflare-warp

# Start tunnel:
cloudflared tunnel --url http://localhost:8501

# You'll get a temporary URL to share
```

---

## Recommended: Option 1 (Streamlit Cloud)

✅ **Easiest** - Deploy once, share permanently
✅ **Scalable** - Handles traffic automatically
✅ **Free tier** - Generous limits
✅ **Public** - Anyone with link can access
✅ **No port issues** - Streamlit handles everything

---

## Testing Locally First

Before sharing, test everything works:

```bash
# Terminal 1: Start API server
cd /Users/kamalsharma/Documents/project1
source venv/bin/activate
python api/main.py

# Terminal 2: Start Streamlit
cd /Users/kamalsharma/Documents/project1
source venv/bin/activate
streamlit run app.py

# Open: http://localhost:8501
# Test all 17 operations
```

Once all works, follow Option 1 for permanent sharing.
