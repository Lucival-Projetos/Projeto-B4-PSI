from flask import flash, redirect, render_template, request, url_for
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

@acidentes_bp.route('/listar-acidentes', methods=['GET', 'POST'])
def lista():
    with SessionLocal() as db:
        acidentes = db.execute(select(Acidente)).scalars().all()

    return render_template('acidentes/lista-acidentes.html', acidentes=acidentes)