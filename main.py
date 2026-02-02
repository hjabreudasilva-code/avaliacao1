from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

# Ensure we can serve images from attached_assets
ASSETS_DIR = os.path.join(os.getcwd(), 'attached_assets')

@app.route('/')
def index():
    images = [f for f in os.listdir(ASSETS_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.jfif'))]
    return render_template('index.html', images=images)

@app.route('/assets/<path:filename>')
def serve_asset(filename):
    return send_from_directory(ASSETS_DIR, filename)

if __name__ == '__main__':
    # Bind to 0.0.0.0:5000 as required
    app.run(host='0.0.0.0', port=5000)
