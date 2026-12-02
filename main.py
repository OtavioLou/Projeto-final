from fastapi import FastAPI
from database import Base, engine
from routers import categorias, produtos

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Protótipo API - Avaliação Final DS2")

app.include_router(categorias.router)
app.include_router(produtos.router)
