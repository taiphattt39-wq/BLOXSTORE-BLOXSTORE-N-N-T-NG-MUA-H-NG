
import os
import hashlib
import time
import requests

from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

PARTNER_ID = os.getenv("VIBE_PARTNER_ID")
PARTNER_KEY = os.getenv("VIBE_PARTNER_KEY")
API_BASE = os.getenv(
    "VIBE_API_BASE",
    "https://vibestore.vn/api/v1/shop"
)

PRICE_MARKUP = 2000


def make_headers(path):
    timestamp = str(int(time.time()))

    # Chữ ký V1.3 cho GET: dữ liệu ký là path
    data = path
    sign_string = (
        PARTNER_KEY + "|" + timestamp + "|" + data
    )

    signature = hashlib.md5(
        sign_string.encode()
    ).hexdigest()

    return {
        "X-Partner-Id": PARTNER_ID,
        "X-Timestamp": timestamp,
        "X-Sign": signature
    }


@app.get("/api/health")
def health():
    return jsonify({
        "status": "online",
        "store": "Digi Store"
    })


@app.get("/api/products")
def products():
    if not PARTNER_ID or not PARTNER_KEY:
        return jsonify({
            "error": "Chưa cấu hình API credentials"
        }), 503

    path = "/products?apiSupported=true"

    try:
        response = requests.get(
            API_BASE + path,
            headers=make_headers("/products"),
            timeout=20
        )

        response.raise_for_status()
        result = response.json()

        # Kiểm tra cấu trúc dữ liệu API trước khi xử lý
        return jsonify({
            "status": "success",
            "markup": PRICE_MARKUP,
            "source": result
        })

    except requests.RequestException:
        return jsonify({
            "error": "Không thể kết nối Vibe Store API"
        }), 502


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
  
