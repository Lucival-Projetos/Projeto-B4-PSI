from flask import Blueprint

acidentes_bp = Blueprint("acidentes", __name__, template_folder="templates")

from blueprints.acidentes import routes