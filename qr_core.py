"""QR code ka logic: data ko sahi format dena aur image banana."""
import io

import qrcode
from PIL import ImageColor

ERROR_LEVELS = {
    "L": qrcode.constants.ERROR_CORRECT_L,  # ~7% recovery
    "M": qrcode.constants.ERROR_CORRECT_M,  # ~15%
    "Q": qrcode.constants.ERROR_CORRECT_Q,  # ~25%
    "H": qrcode.constants.ERROR_CORRECT_H,  # ~30%
}


def _required(value, name):
    if not value or not value.strip():
        raise ValueError(f"{name} khali nahi ho sakta.")
    return value


def text_payload(text):
    return _required(text, "Text")


def url_payload(url):
    url = _required(url, "URL").strip()
    if any(ch.isspace() for ch in url):
        raise ValueError("URL mein space nahi hona chahiye.")
    if "://" not in url:
        url = "https://" + url
    return url


def _wifi_escape(value):
    # Backslash sabse pehle, warna dobara escape ho jayega
    for ch in '\\;,:"':
        value = value.replace(ch, "\\" + ch)
    return value


def wifi_payload(ssid, password="", security="WPA", hidden=False):
    _required(ssid, "Wi-Fi name (SSID)")
    if security not in ("WPA", "WEP", "nopass"):
        raise ValueError("Security WPA, WEP ya nopass honi chahiye.")
    parts = [f"T:{security}", f"S:{_wifi_escape(ssid)}"]
    if security != "nopass":
        if not password:
            raise ValueError("Is security ke liye password zaroori hai.")
        parts.append(f"P:{_wifi_escape(password)}")
    if hidden:
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def _vcard_escape(value):
    value = value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return value.replace("\r\n", "\\n").replace("\n", "\\n").replace("\r", "\\n")


def vcard_payload(first_name, last_name="", phone="", email="",
                  organization="", title="", website="", address=""):
    first = _required(first_name, "First name").strip()
    last = last_name.strip()
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{_vcard_escape(last)};{_vcard_escape(first)};;;",
        f"FN:{_vcard_escape(f'{first} {last}'.strip())}",
    ]
    for key, value in (("ORG", organization), ("TITLE", title), ("TEL", phone),
                       ("EMAIL", email), ("URL", website)):
        if value.strip():
            lines.append(f"{key}:{_vcard_escape(value.strip())}")
    if address.strip():
        lines.append(f"ADR:;;{_vcard_escape(address.strip())};;;;")
    lines.append("END:VCARD")
    return "\r\n".join(lines)


def _luminance(rgb):
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def make_qr(data, fill="#000000", back="#ffffff", border=4, error="M", box_size=10):
    """Pillow image return karta hai."""
    if error not in ERROR_LEVELS:
        raise ValueError("Error correction L, M, Q ya H hona chahiye.")
    if not 0 <= border <= 20:
        raise ValueError("Border 0 se 20 ke beech rakhein.")
    fill_rgb = ImageColor.getrgb(fill)[:3]
    back_rgb = ImageColor.getrgb(back)[:3]
    dark, light = _luminance(fill_rgb), _luminance(back_rgb)
    if dark >= light or (light + 0.05) / (dark + 0.05) < 3:
        raise ValueError("QR ka rang gehra aur background halka rakhein, "
                         "warna scan nahi hoga.")

    qr = qrcode.QRCode(error_correction=ERROR_LEVELS[error],
                       box_size=box_size, border=border)
    qr.add_data(data)
    try:
        qr.make(fit=True)
    except (qrcode.exceptions.DataOverflowError, ValueError):
        raise ValueError("Data bahut lamba hai. Chhota karein ya "
                         "error correction level kam karein.")
    return qr.make_image(fill_color=fill_rgb, back_color=back_rgb).convert("RGB")


def image_bytes(img, fmt="PNG"):
    fmt = fmt.upper()
    if fmt not in ("PNG", "JPEG"):
        raise ValueError("Format PNG ya JPEG hona chahiye.")
    buffer = io.BytesIO()
    options = {"quality": 95} if fmt == "JPEG" else {}
    img.save(buffer, format=fmt, **options)
    return buffer.getvalue()
