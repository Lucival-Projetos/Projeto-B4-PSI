from flask import redirect, render_template, request, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from blueprints.auth import auth_bp
from models.models import Usuario
from sqlalchemy import select
from flask_login import login_user, logout_user, login_required, current_user
from models.database import SessionLocal

@auth_bp.route('/cadastro', methods = ['GET','POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        with SessionLocal() as db:
            stmt = select(Usuario).where(Usuario.email == email)

            if db.execute(stmt).scalar():
                flash("E-mail já cadastrado!")
                return redirect(url_for('auth.cadastro'))

            usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha)
            )
            db.add(usuario)
            db.commit()

        flash("Usuário cadastrado com Sucesso!")
        return redirect(url_for('auth.login'))

    return render_template('auth/cadastro-user.html')

@auth_bp.route('/login', methods = ['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        with SessionLocal() as db:
            stmt = select(Usuario).where(Usuario.email == email)
            usuario = db.execute(stmt).scalar()

            if not usuario or not check_password_hash(usuario.senha, senha):
                flash("Usuário ou senha inválidos!")
                return redirect(url_for('auth.login'))

            login_user(usuario)
            flash("Usuário logado com Sucesso!")
            return redirect(url_for('index'))

    return render_template("auth/login.html")

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Usuário deslogado com Sucesso!")
    return redirect(url_for('index'))

@auth_bp.route('/conta')
@login_required
def conta():
    return render_template("auth/editar-user.html")
