import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session

load_dotenv()
app = FastAPI(
    title="Product Catalog API",
    description="A simple API for managing a product catalog",
    version="1.0.0",
    openapi_tags=[{"name": "Products", "description": "Operations related to products"}]
)
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    os.getenv("DB_URL")
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    description = Column(Text, nullable=True)

Base.metadata.create_all(bind=engine)

class Product(BaseModel):
    id: int = Field(..., description="Unique identifier for the product")
    name: str = Field(..., description="Name of the product", json_schema_extra={"example": "Laptop"})
    price: float = Field(..., description="Price of the product in USD", json_schema_extra={"example": 999.99})
    description: Optional[str] = Field(None, description="Detailed description", json_schema_extra={"example": "High-performance laptop"})

    model_config = ConfigDict(from_attributes=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/products", response_model=List[Product], tags=["Products"])
async def list_products(db: Session = Depends(get_db)):
    return db.query(ProductModel).all()

@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
async def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/products", response_model=Product, status_code=201, tags=["Products"])
async def add_product(product: Product, db: Session = Depends(get_db)):
    db_product = ProductModel(id=product.id, name=product.name, price=product.price, description=product.description)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product
