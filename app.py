from flask import Flask, send_from_directory
from config import Config
from models import db
from routes import register_routes
from flask_login import LoginManager
from flask_cors import CORS

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
CORS(app)

login_manager = LoginManager()
login_manager.init_app(app)

register_routes(app, login_manager)

@app.route('/')
def index():
    return send_from_directory('templates', 'admin.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
