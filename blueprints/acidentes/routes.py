from flask import abort, flash, redirect, render_template, request, url_for
from sqlalchemy import select

from blueprints.acidentes import acidentes_bp
from models.database import SessionLocal
from models.models import Acidente, Usuario


@acidentes_bp.route('/cadastro-acidente', methods=['GET', 'POST'])
def cadastro_acidente():
    if request.method == 'POST':
        detalhes = request.form['detalhes']
        status = request.form['status']
        gravidade = request.form['gravidade']
        rua = request.form['rua']
        bairro = request.form['bairro']
        usuario_id = int(request.form['usuario'])

        with SessionLocal() as db:
            usuario = db.execute(
                select(Usuario).where(Usuario.id == usuario_id)
            ).scalar_one_or_none()

            if usuario is None:
                flash("Usuário selecionado não encontrado.")
                return redirect(url_for('acidentes.cadastro_acidente'))

            acidente = Acidente(
                detalhes=detalhes,
                status=status,
                gravidade=gravidade,
                rua=rua,
                bairro=bairro,
                id_usuario=usuario.id,
            )
            db.add(acidente)
            db.commit()

        flash("Ocorrência cadastrada com Sucesso!")
        return redirect(url_for('acidentes.cadastro_acidente'))

    with SessionLocal() as db:
        usuarios = db.execute(select(Usuario)).scalars().all()

    return render_template('acidentes/cadastro-acidente.html', usuarios=usuarios)


@acidentes_bp.route('/editar-acidente/<int:acidente_id>', methods=['GET', 'POST'])
def editar_acidente(acidente_id):
    with SessionLocal() as db:
        acidente = db.get(Acidente, acidente_id)
        if acidente is None:
            abort(404)

        if request.method == 'POST':
            acidente.detalhes = request.form['detalhes']
            acidente.status = request.form['status']
            acidente.gravidade = request.form['gravidade']
            acidente.rua = request.form['rua']
            acidente.bairro = request.form['bairro']
            db.commit()
            flash("Ocorrência atualizada com Sucesso!")
            return redirect(url_for('acidentes.lista'))

        return render_template('acidentes/editar-acidente.html', acidente=acidente)


@acidentes_bp.route('/detalhe-acidente/<int:acidente_id>')
def detalhe_acidente(acidente_id):
    with SessionLocal() as db:
        acidente = db.get(Acidente, acidente_id)
        if acidente is None:
            abort(404)

        return render_template('acidentes/detalhe-acidente.html', acidente=acidente)


@acidentes_bp.route('/listar-acidentes', methods=['GET', 'POST'])
def lista():
    with SessionLocal() as db:
        acidentes = db.execute(select(Acidente)).scalars().all()

    return render_template('acidentes/lista-acidentes.html', acidentes=acidentes)