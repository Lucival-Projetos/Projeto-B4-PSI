from typing import List
from sqlalchemy import ForeignKey, String, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base
from flask_login import UserMixin

class Usuario(Base, UserMixin):
    __tablename__ = 'usuarios'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    senha: Mapped[str] = mapped_column(String(255))

    acidentes: Mapped[List['Acidente']] = relationship(back_populates='usuario')

class Acidente(Base):
    __tablename__ = 'acidentes'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    detalhes: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50))
    rua: Mapped[str] = mapped_column(String(100))
    bairro: Mapped[str] = mapped_column(String(200))
    gravidade: Mapped[str] = mapped_column(String(150))

    id_usuario: Mapped[int] = mapped_column(ForeignKey('usuarios.id'))
    usuario: Mapped['Usuario'] = relationship(back_populates='acidentes')

