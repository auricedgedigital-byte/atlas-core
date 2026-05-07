import requests

PHONE = "254757686959"
APIKEY = "3045626"

def notify(message):
    """Send a WhatsApp message to the user from Atlas."""
    try:
        url = "https://api.callmebot.com/whatsapp.php"
        params = {
            "phone": PHONE,
            "text": message,
            "apikey": APIKEY
        }
        r = requests.get(url, params=params, timeout=15)
        print(f"  [WhatsApp sent: {message[:50]}]")
        return True
    except Exception as e:
        print(f"  [WhatsApp failed: {e}]")
        return False

if __name__ == "__main__":
    notify("Atlas online. AuricEdge systems ready.")