import qrcode
import os

def generate_qr(data, filename):
    path = os.path.join("static/images", filename)
    img = qrcode.make(data)
    img.save(path)
    return filename
