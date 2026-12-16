from flask import Blueprint

buracos_bp = Blueprint("buracos", __name__, template_folder="templates")

from blueprints.buracos import routes