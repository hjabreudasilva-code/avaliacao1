from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

# Ensure we can serve images from attached_assets
ASSETS_DIR = os.path.join(os.getcwd(), 'attached_assets')

# Mock data for cars based on the images provided
CARS = [
    {
        "id": 1,
        "name": "Luxury Sedan",
        "price": "R$ 150.000",
        "year": "2023",
        "image": "Image_(6)_1770035975466.jfif",
        "details": "Conforto e sofisticação em cada detalhe."
    },
    {
        "id": 2,
        "name": "SUV Premium",
        "price": "R$ 210.000",
        "year": "2024",
        "image": "Image_(7)_1770036038863.jfif",
        "details": "Espaço e potência para toda a família."
    },
    {
        "id": 3,
        "name": "Esportivo Turbo",
        "price": "R$ 350.000",
        "year": "2022",
        "image": "Image_(8)_1770036042500.jfif",
        "details": "Velocidade e adrenalina pura."
    },
    {
        "id": 4,
        "name": "Hatch Moderno",
        "price": "R$ 85.000",
        "year": "2023",
        "image": "Image_(9)_1770036046370.jfif",
        "details": "Agilidade urbana com tecnologia de ponta."
    }
]

@app.route('/')
def index():
    return render_template('index.html', cars=CARS)

@app.route('/assets/<path:filename>')
def serve_asset(filename):
    return send_from_directory(ASSETS_DIR, filename)

if __name__ == '__main__':
    # Bind to 0.0.0.0:5000 as required
    app.run(host='0.0.0.0', port=5000)
