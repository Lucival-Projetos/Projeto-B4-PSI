from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select, or_
from sqlalchemy.orm import joinedload

from blueprints.acidentes import acidentes_bp
from models.database import SessionLocal
from models.models import Acidente, Usuario

STATUS_VALIDOS = ('Necessita Resolução', 'Já controlada')
GRAVIDADES_VALIDAS = ('Leve', 'Média', 'Fatal')


def validar_ocorrencia(form):
    detalhes = form.get('detalhes', '').strip()
    status = form.get('status', '').strip()
    gravidade = form.get('gravidade', '').strip()
    rua = form.get('rua', '').strip()
    bairro = form.get('bairro', '').strip()

    if not all((detalhes, status, gravidade, rua, bairro)):
        return None, 'Preencha todos os campos.'
    if len(detalhes) > 500 or len(rua) > 100 or len(bairro) > 200:
        return None, 'Um ou mais campos ultrapassam o limite permitido.'
    if status not in STATUS_VALIDOS:
        return None, 'Selecione um status válido.'
    if gravidade not in GRAVIDADES_VALIDAS:
        return None, 'Selecione uma gravidade válida.'

    return {
        'detalhes': detalhes,
        'status': status,
        'gravidade': gravidade,
        'rua': rua,
        'bairro': bairro,
    }, None


def ocorrencia_duplicada(db, dados, usuario_id, acidente_id=None):
    consulta = select(Acidente).where(
        Acidente.id_usuario == usuario_id,
        Acidente.rua == dados['rua'],
        Acidente.bairro == dados['bairro'],
        Acidente.detalhes == dados['detalhes'],
    )
    if acidente_id is not None:
        consulta = consulta.where(Acidente.id != acidente_id)
    return db.execute(consulta).scalar_one_or_none() is not None


@acidentes_bp.route('/cadastro-acidente', methods=['GET', 'POST'])
def cadastro_acidente():
    if request.method == 'POST':
        dados, erro = validar_ocorrencia(request.form)
        if erro:
            flash(erro)
            return redirect(url_for('acidentes.cadastro_acidente'))

        try:
            usuario_id = int(request.form.get('usuario', ''))
        except (TypeError, ValueError):
            flash('Selecione um usuário válido.')
            return redirect(url_for('acidentes.cadastro_acidente'))

        with SessionLocal() as db:
            usuario = db.get(Usuario, usuario_id)
            if usuario is None:
                flash('Usuário selecionado não encontrado.')
                return redirect(url_for('acidentes.cadastro_acidente'))

            if ocorrencia_duplicada(db, dados, usuario.id):
                flash('Já existe uma ocorrência igual cadastrada para este usuário.')
                return redirect(url_for('acidentes.cadastro_acidente'))

            acidente = Acidente(**dados, id_usuario=usuario.id)
            db.add(acidente)
            db.commit()

        flash('Ocorrência cadastrada com sucesso!')
        return redirect(url_for('acidentes.lista'))

    with SessionLocal() as db:
        usuarios = db.execute(select(Usuario).order_by(Usuario.nome)).scalars().all()

    return render_template('acidentes/cadastro-acidente.html', usuarios=usuarios)


@acidentes_bp.route('/editar-acidente/<int:acidente_id>', methods=['GET', 'POST'])
@login_required
def editar_acidente(acidente_id):
    with SessionLocal() as db:
        acidente = db.get(Acidente, acidente_id)
        if acidente is None:
            abort(404)
        if acidente.id_usuario != current_user.id:
            abort(403)

        if request.method == 'POST':
            dados, erro = validar_ocorrencia(request.form)
            if erro:
                flash(erro)
                return redirect(url_for('acidentes.editar_acidente', acidente_id=acidente_id))
            if ocorrencia_duplicada(db, dados, acidente.id_usuario, acidente.id):
                flash('Já existe outra ocorrência igual cadastrada para este usuário.')
                return redirect(url_for('acidentes.editar_acidente', acidente_id=acidente_id))

            for campo, valor in dados.items():
                setattr(acidente, campo, valor)
            db.commit()
            flash('Ocorrência atualizada com sucesso!')
            return redirect(url_for('auth.minhas_ocorrencias'))

        return render_template('acidentes/editar-acidente.html', acidente=acidente)


@acidentes_bp.route('/excluir-acidente/<int:acidente_id>', methods=['POST'])
@login_required
def excluir_acidente(acidente_id):
    with SessionLocal() as db:
        acidente = db.get(Acidente, acidente_id)
        if acidente is None:
            abort(404)
        if acidente.id_usuario != current_user.id:
            abort(403)
        db.delete(acidente)
        db.commit()

    flash('Ocorrência excluída com sucesso!')
    return redirect(url_for('auth.minhas_ocorrencias'))


@acidentes_bp.route('/detalhe-acidente/<int:acidente_id>')
def detalhe_acidente(acidente_id):
    with SessionLocal() as db:
        acidente = db.execute(
            select(Acidente).options(joinedload(Acidente.usuario)).where(Acidente.id == acidente_id)
        ).scalar_one_or_none()
        if acidente is None:
            abort(404)
        return render_template('acidentes/detalhe-acidente.html', acidente=acidente)


@acidentes_bp.route('/listar-acidentes', methods=['GET'])
def lista():
    busca = request.args.get('busca', '').strip()
    status = request.args.get('status', '').strip()

    consulta = select(Acidente)
    if busca:
        termo = f'%{busca}%'
        consulta = consulta.where(or_(
            Acidente.rua.ilike(termo),
            Acidente.bairro.ilike(termo),
            Acidente.detalhes.ilike(termo),
        ))
    if status in STATUS_VALIDOS:
        consulta = consulta.where(Acidente.status == status)
    elif status:
        flash('Filtro de status inválido.')
        status = ''

    with SessionLocal() as db:
        acidentes = db.execute(
            consulta.options(joinedload(Acidente.usuario)).order_by(Acidente.id.desc())
        ).scalars().all()

    return render_template('acidentes/lista-acidentes.html', acidentes=acidentes, busca=busca, status=status)
