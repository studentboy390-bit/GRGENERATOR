"""qrgenerator web app. Chalane ke liye: python app.py"""
import base64

from flask import Flask, jsonify, render_template, request

import qr_core

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

BUILDERS = {
    "text": (qr_core.text_payload, ["text"]),
    "url": (qr_core.url_payload, ["url"]),
    "wifi": (qr_core.wifi_payload, ["ssid", "password", "security"]),
    "vcard": (qr_core.vcard_payload, ["first_name", "last_name", "phone", "email",
                                      "organization", "title", "website", "address"]),
}


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/generate")
def generate():
    form = request.form
    try:
        kind = form.get("type", "")
        if kind not in BUILDERS:
            raise ValueError("QR type galat hai.")
        builder, fields = BUILDERS[kind]
        args = {name: form.get(name, "") for name in fields}
        if kind == "wifi":
            args["hidden"] = form.get("hidden") == "on"

        img = qr_core.make_qr(
            builder(**args),
            fill=form.get("fill", "#000000"),
            back=form.get("back", "#ffffff"),
            border=int(form.get("border", 4)),
            error=form.get("error", "M"),
        )
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify({
        fmt: f"data:image/{fmt};base64,"
             + base64.b64encode(qr_core.image_bytes(img, fmt)).decode()
        for fmt in ("png", "jpeg")
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
