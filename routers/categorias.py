from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import CategoriaModel, ProdutoModel
from schemas import CategoriaSchema, CategoriaResponseSchema

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.post("/", response_model=CategoriaResponseSchema, status_code=status.HTTP_201_CREATED)
def criar(dados: CategoriaSchema, db: Session = Depends(get_db)):
    categoria = CategoriaModel(**dados.model_dump())
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria


@router.get("/", response_model=list[CategoriaResponseSchema])
def listar(nome: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(CategoriaModel)
    if nome:
        query = query.filter(CategoriaModel.nome.ilike(f"%{nome}%"))
    return query.order_by(CategoriaModel.nome).all()


@router.get("/{id}", response_model=CategoriaResponseSchema)
def buscar(id: int, db: Session = Depends(get_db)):
    categoria = db.get(CategoriaModel, id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    return categoria


@router.put("/{id}", response_model=CategoriaResponseSchema)
def atualizar(id: int, dados: CategoriaSchema, db: Session = Depends(get_db)):
    categoria = db.get(CategoriaModel, id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    categoria.nome = dados.nome
    categoria.descricao = dados.descricao
    db.commit()
    db.refresh(categoria)
    return categoria


@router.delete("/{id}")
def deletar(id: int, db: Session = Depends(get_db)):
    categoria = db.get(CategoriaModel, id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    # Trava de integridade: não exclui categoria com produtos
    tem_produtos = db.query(ProdutoModel).filter(ProdutoModel.categoria_id == id).first()
    if tem_produtos:
        raise HTTPException(
            status_code=400,
            detail="Não é possível excluir: existem produtos vinculados a esta categoria",
        )
    db.delete(categoria)
    db.commit()
    return {"mensagem": "Categoria removida com sucesso"}
