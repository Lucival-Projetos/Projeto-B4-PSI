
from flask import redirect, render_template, request, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import select
from flask_login import login_user, logout_user, login_required, current_user

from blueprints.auth import auth_bp
from models.models import Usuario, Acidente
from models.database import SessionLocal


@auth_bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')

        if not nome or not email or not senha.strip():
            flash('Preencha todos os campos.')
            return redirect(url_for('auth.cadastro'))

        if len(nome) > 100 or len(email) > 120 or '@' not in email:
            flash('Informe um nome e um e-mail válidos.')
            return redirect(url_for('auth.cadastro'))

        # Verifica se a senha possui pelo menos 6 caracteres
        if len(senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres.')
            return redirect(url_for('auth.cadastro'))

        with SessionLocal() as db:
            existente = db.execute(
                select(Usuario).where(Usuario.email == email)
            ).scalar_one_or_none()

            if existente:
                flash('E-mail já cadastrado!')
                return redirect(url_for('auth.cadastro'))

            usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha)
            )
            db.add(usuario)
            db.commit()

        flash('Usuário cadastrado com sucesso!')
        return redirect(url_for('auth.login'))

    return render_template('auth/cadastro-user.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')

        with SessionLocal() as db:
            usuario = db.execute(
                select(Usuario).where(Usuario.email == email)
            ).scalar_one_or_none()

            if not usuario or not check_password_hash(usuario.senha, senha):
                flash('Usuário ou senha inválidos!')
                return redirect(url_for('auth.login'))

            login_user(usuario)

        flash('Usuário logado com sucesso!')
        return redirect(url_for('index'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Usuário deslogado com sucesso!')
    return redirect(url_for('index'))


@auth_bp.route('/conta')
@login_required
def conta():
    return render_template('auth/conta.html')


@auth_bp.route('/conta/informacoes')
@login_required
def informacoes_conta():
    with SessionLocal() as db:
        usuario = db.get(Usuario, current_user.id)
        return render_template('auth/informacoes-conta.html', usuario=usuario)


@auth_bp.route('/conta/editar', methods=['GET', 'POST'])
@login_required
def editar_conta():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()

        if not nome or not email:
            flash('Preencha todos os campos.')
            return redirect(url_for('auth.editar_conta'))

        if len(nome) > 100 or len(email) > 120 or '@' not in email:
            flash('Informe um nome e um e-mail válidos.')
            return redirect(url_for('auth.editar_conta'))

        with SessionLocal() as db:
            usuario = db.get(Usuario, current_user.id)

            email_existente = db.execute(
                select(Usuario).where(
                    Usuario.email == email,
                    Usuario.id != current_user.id
                )
            ).scalar_one_or_none()

            if email_existente:
                flash('Este e-mail já está cadastrado.')
                return redirect(url_for('auth.editar_conta'))

            usuario.nome = nome
            usuario.email = email
            db.commit()

        flash('Informações da conta atualizadas com sucesso!')
        return redirect(url_for('auth.informacoes_conta'))

    with SessionLocal() as db:
        usuario = db.get(Usuario, current_user.id)
        return render_template('auth/editar-conta.html', usuario=usuario)


@auth_bp.route('/conta/alterar-senha', methods=['GET', 'POST'])
@login_required
def alterar_senha():
    if request.method == 'POST':
        senha = request.form.get('senha', '')
        confirmar_senha = request.form.get('confirmar_senha', '')

        if not senha.strip() or not confirmar_senha.strip():
            flash('Preencha os dois campos de senha.')
            return redirect(url_for('auth.alterar_senha'))

        if senha != confirmar_senha:
            flash('As senhas não coincidem.')
            return redirect(url_for('auth.alterar_senha'))

        if len(senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres.')
            return redirect(url_for('auth.alterar_senha'))

        with SessionLocal() as db:
            usuario = db.get(Usuario, current_user.id)
            usuario.senha = generate_password_hash(senha)
            db.commit()

        flash('Senha alterada com sucesso!')
        return redirect(url_for('auth.conta'))

    return render_template('auth/alterar-senha.html')


@auth_bp.route('/conta/ocorrencias')
@login_required
def minhas_ocorrencias():
    with SessionLocal() as db:
        ocorrencias = db.execute(
            select(Acidente).where(
                Acidente.id_usuario == current_user.id
            ).order_by(Acidente.id.desc())
        ).scalars().all()

        return render_template(
            'auth/minhas-ocorrencias.html',
            ocorrencias=ocorrencias
        )


@auth_bp.route('/conta/estatisticas')
@login_required
def estatisticas_ocorrencias():
    with SessionLocal() as db:
        ocorrencias = db.execute(
            select(Acidente).where(
                Acidente.id_usuario == current_user.id
            )
        ).scalars().all()

        estatisticas = {
            'total': len(ocorrencias),
            'necessitam_resolucao': sum(
                1 for item in ocorrencias
                if item.status == 'Necessita Resolução'
            ),
            'controladas': sum(
                1 for item in ocorrencias
                if item.status == 'Já controlada'
            ),
        }

        return render_template(
            'auth/estatisticas-ocorrencias.html',
            estatisticas=estatisticas
        )
