import os
import requests
from dotenv import load_dotenv, set_key


dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path)

client_id = os.getenv("OUTLOOK_CLIENT_ID")
client_secret = os.getenv("OUTLOOK_CLIENT_SECRET")
tenant_id = os.getenv("OUTLOOK_TENANT_ID", "common")
redirect_uri = "http://localhost:8000/callback"

# ❌ Não peça input, use o code que você copiou:
code = "M.C502_BL2.2.U.DlT3MMqGP31rU9WMnw5gNLBe3mDk!aneP4mn*XK6dFzr3CyWnv*vT*03RiqVJ*LmgKTXdMENtYTtRs4zlXTcTiSPaB!fUxFC9BdoqISlPWUhPQ0yeX1HX*QG8!DZSGhZyDh877QXV7GoH9AfjmGBHaRfvY1jgr5oCVu3LHyDwEt4QjT4JG6h6xlmnAYtWZQBYxTyzozDl9SzAU8D3HjHegecFo*Yzr20Zno*3KXhVICYw7Oq4TeXxC2!KVV2tq0zQm7ur!qj0Va1JkQXIOdhKFym61vx8AFBSiE8BuPSLrnT2qewwRBcD08Q74mqatJYcmh3AoJTnnAelvgWA6Q*09X7g*3*lEufEBO7596WNQao6ncqFFK9Hu4Dmd2mYt!UDDW*A!l8ZsL7qC9v4x3PMyBXponhY7Hgg9ELnK4rEkZShAdwS8Bp1EYR9WXB9P3g4efiuzuOwxZbyQPE!320rz3JWNpCd2QqP2CPwflygRtHYwwXqLWkA2lJuosWoSn0l4he9CWMJIVIj1vsRPxpbJwC92ANvBlY1yOBf*MqI29oK8lW*fn3FP5jBgWiDUt7Ag"

token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"

data = {
    "grant_type": "authorization_code",
    "client_id": client_id,
    "client_secret": client_secret,
    "scope": "offline_access Calendars.ReadWrite",
    "code": code,
    "redirect_uri": redirect_uri,
}

try:
    resp = requests.post(token_url, data=data)
    resp.raise_for_status()
    token = resp.json()
except Exception as e:
    print(f"❌ Falha ao trocar code por token: {e}")
    print(resp.text)
    exit(1)

refresh_token = token.get("refresh_token")
access_token = token.get("access_token")

if not refresh_token:
    print("❌ Nenhum refresh_token retornado.")
    print("   Verifique se o scope inclui 'offline_access'.")
    exit(1)

set_key(dotenv_path, "OUTLOOK_REFRESH_TOKEN", refresh_token)
print("✅ Feito! Salvo no .env:")
print(f"  OUTLOOK_REFRESH_TOKEN={refresh_token}")
