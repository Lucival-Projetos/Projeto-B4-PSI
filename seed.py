from sqlalchemy import select
from werkzeug.security import generate_password_hash

from models.database import Base, engine, SessionLocal
from models.models import Usuario, Acidente

Base.metadata.create_all(bind=engine)

usuarios_demo = [
    {
        'nome': 'Maria Silva',
        'email': 'maria.demo@exemplo.com',
        'senha': 'demo123',
    },
    {
        'nome': 'Joao Santos',
        'email': 'joao.demo@exemplo.com',
        'senha': 'demo123',
    },
]

ocorrencias_demo = [
    {
        'email': 'maria.demo@exemplo.com',
        'detalhes': 'Buraco na pista dificultando a passagem de veiculos.',
        'status': 'Necessita Resolução',
        'gravidade': 'Média',
        'rua': 'Rua das Flores',
        'bairro': 'Centro',
    },
    {
        'email': 'maria.demo@exemplo.com',
        'detalhes': 'Sinalizacao de transito danificada no cruzamento.',
        'status': 'Já controlada',
        'gravidade': 'Leve',
        'rua': 'Avenida Principal',
        'bairro': 'Paraiba',
    },
    {
        'email': 'joao.demo@exemplo.com',
        'detalhes': 'Acumulo de agua na via apos as chuvas.',
        'status': 'Necessita Resolução',
        'gravidade': 'Leve',
        'rua': 'Rua Sao Jose',
        'bairro': 'Penedo',
    },
    {
        'email': 'joao.demo@exemplo.com',
        'detalhes': 'Poste danificado proximo a calcada.',
        'status': 'Necessita Resolução',
        'gravidade': 'Fatal',
        'rua': 'Rua da Matriz',
        'bairro': 'Centro',
    },
]

with SessionLocal() as db:
    usuarios = {}

    for dados in usuarios_demo:
        usuario = db.execute(
            select(Usuario).where(Usuario.email == dados['email'])
        ).scalar_one_or_none()

        if usuario is None:
            usuario = Usuario(
                nome=dados['nome'],
                email=dados['email'],
                senha=generate_password_hash(dados['senha']),
            )
            db.add(usuario)
            db.flush()

        usuarios[dados['email']] = usuario

    for dados in ocorrencias_demo:
        usuario = usuarios[dados['email']]
        existente = db.execute(
            select(Acidente).where(
                Acidente.id_usuario == usuario.id,
                Acidente.rua == dados['rua'],
                Acidente.bairro == dados['bairro'],
                Acidente.detalhes == dados['detalhes'],
            )
        ).scalar_one_or_none()

        if existente is None:
            db.add(Acidente(
                detalhes=dados['detalhes'],
                status=dados['status'],
                gravidade=dados['gravidade'],
                rua=dados['rua'],
                bairro=dados['bairro'],
                id_usuario=usuario.id,
            ))

    db.commit()

print('Dados de demonstracao cadastrados com sucesso!')
print('Maria: maria.demo@exemplo.com | Senha: demo123')
print('Joao: joao.demo@exemplo.com | Senha: demo123')
