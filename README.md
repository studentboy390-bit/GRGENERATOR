# qrgenerator

Text, URL, Wi-Fi aur vCard ke QR code banane wala web app (Flask + qrcode + Pillow).

## Chalayein
    pip install -r requirements.txt
    python app.py
Phir browser mein http://127.0.0.1:5000 kholein.

## Test
    pip install -r requirements-dev.txt
    python -m pytest

## Features
- Text, website URL, Wi-Fi, contact (vCard)
- QR aur background color, border, error correction (L/M/Q/H)
- PNG aur JPEG download (Pillow se)

## Files
- qr_core.py: data formatting aur QR image
- app.py: Flask routes
- templates/index.html: UI

Note: `python app.py` sirf aapke computer par chalta hai (development server).
Online daalne ke liye hosting aur production server chahiye.
