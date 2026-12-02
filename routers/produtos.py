from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import CategoriaModel, ProdutoModel
from schemas import ProdutoSchema, ProdutoResponseSchema

router = APIRouter(prefix="/produtos", tags=["Produtos"])


def verificar_categoria(db: Session, categoria_id: int):
    if not db.get(CategoriaModel, categoria_id):
        raise HTTPException(status_code=400, detail="Categoria informada não existe")


@router.post("/", response_model=ProdutoResponseSchema, status_code=status.HTTP_201_CREATED)
def criar(dados: ProdutoSchema, db: Session = Depends(get_db)):
    verificar_categoria(db, dados.categoria_id)
    produto = ProdutoModel(**dados.model_dump())
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto


@router.get("/", response_model=list[ProdutoResponseSchema])
def listar(nome: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(ProdutoModel)
    if nome:
        query = query.filter(ProdutoModel.nome.ilike(f"%{nome}%"))
    return query.order_by(ProdutoModel.nome).all()


@router.get("/{id}", response_model=ProdutoResponseSchema)
def buscar(id: int, db: Session = Depends(get_db)):
    produto = db.get(ProdutoModel, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@router.put("/{id}", response_model=ProdutoResponseSchema)
def atualizar(id: int, dados: ProdutoSchema, db: Session = Depends(get_db)):
    produto = db.get(ProdutoModel, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    verificar_categoria(db, dados.categoria_id)
    produto.nome = dados.nome
    produto.preco = dados.preco
    produto.categoria_id = dados.categoria_id
    db.commit()
    db.refresh(produto)
    return produto


@router.delete("/{id}")
def deletar(id: int, db: Session = Depends(get_db)):
    produto = db.get(ProdutoModel, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(produto)
    db.commit()
    return {"mensagem": "Produto removido com sucesso"}
