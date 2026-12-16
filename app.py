from flask import Flask, render_template

from blueprints.auth import auth_bp
from blueprints.error import error_bp
from blueprints.buracos import acidentes_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = "holes"

app.register_blueprint(auth_bp)
app.register_blueprint(error_bp)
app.register_blueprint(acidentes_bp)

@app.route('/')
def index():
    return render_template('index.html')

