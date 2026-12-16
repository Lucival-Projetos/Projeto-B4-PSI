from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from blueprints.acidentes import acidentes_bp
from models.database import SessionLocal
from models.models import Acidente
