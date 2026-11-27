"""Chalane ke liye: python -m pytest"""
import base64

import cv2
import numpy as np
import pytest

import qr_core
from app import app


def decode(png_or_jpeg_bytes):
    img = cv2.imdecode(np.frombuffer(png_or_jpeg_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    return cv2.QRCodeDetector().detectAndDecode(img)[0]


@pytest.mark.parametrize("data", [
    qr_core.text_payload("Hello World"),
    qr_core.url_payload("example.com"),
    qr_core.wifi_payload("Home", "pass1234"),
    qr_core.vcard_payload("Rahul", "Sharma", phone="+91 90000 00000"),
])
@pytest.mark.parametrize("fmt", ["PNG", "JPEG"])
def test_qr_decodes_back(data, fmt):
    img = qr_core.make_qr(data)
    assert decode(qr_core.image_bytes(img, fmt)) == data


def test_wifi_special_characters_are_escaped():
    assert qr_core.wifi_payload("a;b", 'p:,"\\') == 'WIFI:T:WPA;S:a\\;b;P:p\\:\\,\\"\\\\;;'


def test_open_wifi_has_no_password():
    assert qr_core.wifi_payload("Cafe", security="nopass") == "WIFI:T:nopass;S:Cafe;;"


def test_colors_and_border():
    img = qr_core.make_qr("hi", fill="#003366", back="#ffeecc", border=2)
    assert img.getpixel((0, 0)) == (255, 238, 204)
    assert img.getpixel((20, 20)) == (0, 51, 102)  # pehla finder square


def test_generate_route():
    response = app.test_client().post("/generate", data={"type": "url", "url": "example.com"})
    assert response.status_code == 200
    png = base64.b64decode(response.json["png"].split(",")[1])
    assert decode(png) == "https://example.com"


@pytest.mark.parametrize("form", [
    {"type": "text", "text": ""},
    {"type": "bad"},
    {"type": "text", "text": "x", "border": "abc"},
    {"type": "text", "text": "x", "fill": "#ffffff", "back": "#000000"},
    {"type": "text", "text": "x" * 5000},
    {"type": "wifi", "ssid": "Home"},
])
def test_bad_input_gives_400(form):
    response = app.test_client().post("/generate", data=form)
    assert response.status_code == 400
    assert response.json["error"]
