#!/usr/bin/env python3
"""
WhatsApp AI Bot - Gemini se auto-reply
Run: python whatsapp_bot.py
"""

from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# ============ APNI DETAILS YAHAN ============
PHONE_NUMBER_ID = "1067333586470760"
ACCESS_TOKEN = "EAANqHbyZB3xwBRvnkoZC6fExW8ZAKaLBxtj37tV5yTpxLdO7wZCS6URxC11EMOzyRMbvjgFFvnFlxRAuZB26aKEQuZC44GXUGDwGZB6F2ZBo8I0ZBAdsigmxszZCc24RNxM6PAwKiFaYKYurAHKjjAGIINRp9MQBwLEiJ71ZChWnPDWtBdlkZC1yGCNA5ZB9ZCuJSk3X3v2HKi3qv4gwc5JP4nCLud7vZAA1H5ExTbkSehHg0OFZBzmZCWClJRxwduUW8iPX2ietnE1S0ENkwDjXKZBaF87wZACVE75"
GEMINI_API_KEY = "AIzaSyD4xnzMIrO-WAteLM0pKPZStUWQUHyJVWk"
VERIFY_TOKEN = "merabot123"  # Webhook verify ke liye
# ============================================

GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
WA_URL = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

# Bot ka personality/system prompt
BOT_SYSTEM = """Tu ek helpful WhatsApp customer service bot hai.
Tum Hindi aur English dono mein jawab de sakte ho.
Chhote aur clear jawab do — 2-3 lines max.
Friendly aur professional raho."""

def get_ai_reply(user_message):
    """Gemini se reply lo"""
    try:
        response = requests.post(GEMINI_URL, json={
            "contents": [{
                "parts": [{
                    "text": f"{BOT_SYSTEM}\n\nCustomer: {user_message}\n\nBot:"
                }]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 200
            }
        }, timeout=10)
        
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        return "Maafi chahta hoon, abhi kuch technical problem hai. Thodi der mein try karein."
    except Exception as e:
        print(f"Gemini error: {e}")
        return "Maafi chahta hoon, abhi kuch technical problem hai."

def send_whatsapp_message(to_number, message):
    """WhatsApp pe message bhejo"""
    try:
        response = requests.post(WA_URL, 
            headers={
                "Authorization": f"Bearer {ACCESS_TOKEN}",
                "Content-Type": "application/json"
            },
            json={
                "messaging_product": "whatsapp",
                "to": to_number,
                "type": "text",
                "text": {"body": message}
            },
            timeout=10
        )
        print(f"Message sent to {to_number}: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"Send error: {e}")
        return False

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    """Meta webhook verification"""
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    if mode == 'subscribe' and token == VERIFY_TOKEN:
        print("✅ Webhook verified!")
        return challenge, 200
    return "Forbidden", 403

@app.route('/webhook', methods=['POST'])
def receive_message():
    """Incoming messages handle karo"""
    try:
        data = request.json
        print(f"Incoming: {json.dumps(data, indent=2)}")
        
        # Message extract karo
        entry = data.get('entry', [{}])[0]
        changes = entry.get('changes', [{}])[0]
        value = changes.get('value', {})
        messages = value.get('messages', [])
        
        if not messages:
            return jsonify({'status': 'ok'})
        
        message = messages[0]
        from_number = message.get('from')
        msg_type = message.get('type')
        
        # Sirf text messages handle karo
        if msg_type == 'text':
            user_text = message['text']['body']
            print(f"📩 From {from_number}: {user_text}")
            
            # AI se reply lo
            ai_reply = get_ai_reply(user_text)
            print(f"🤖 Reply: {ai_reply}")
            
            # Reply bhejo
            send_whatsapp_message(from_number, ai_reply)
        
        elif msg_type == 'image':
            send_whatsapp_message(from_number, "Image mili! Abhi sirf text messages handle kar sakta hoon. 😊")
        
        elif msg_type == 'audio':
            send_whatsapp_message(from_number, "Voice message mila! Abhi sirf text messages handle kar sakta hoon. 😊")
        
        return jsonify({'status': 'ok'})
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/')
def home():
    return """
    <h2>🤖 WhatsApp AI Bot - Running!</h2>
    <p>Webhook URL: <code>/webhook</code></p>
    <p>Status: <b style="color:green">Active</b></p>
    """

if __name__ == '__main__':
    print("\n" + "="*45)
    print("  🤖 WHATSAPP AI BOT")
    print("  Gemini AI powered auto-reply")
    print("="*45)
    print(f"  Phone ID: {PHONE_NUMBER_ID}")
    print(f"  Webhook: http://localhost:5000/webhook")
    print("="*45 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
