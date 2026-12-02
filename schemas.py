from pydantic import BaseModel, Field, ConfigDict


class CategoriaSchema(BaseModel):
    nome: str = Field(..., min_length=3)
    descricao: str


class CategoriaResponseSchema(CategoriaSchema):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ProdutoSchema(BaseModel):
    nome: str = Field( min_length=3)
    preco: float = Field( gt=0)
    categoria_id: int


class ProdutoResponseSchema(BaseModel):
    id: int
    nome: str
    preco: float
    categoria: CategoriaResponseSchema  
    model_config = ConfigDict(from_attributes=True)
