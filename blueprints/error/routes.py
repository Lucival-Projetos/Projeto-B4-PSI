from flask import render_template
from blueprints.error import error_bp

@error_bp.app_errorhandler(404)
def error_404(error):
    return render_template('error/404.html'), 404

@error_bp.app_errorhandler(401)
def error_401(error):
    return render_template('error/401.html'), 401