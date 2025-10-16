import sys
from pathlib import Path
from typing import List
from fastmcp import FastMCP

sys.path.append(str(Path(__file__).parent))

from main import Product, ProductModel, SessionLocal

mcp = FastMCP(name="Product Catalog MCP Server")

@mcp.tool()
def list_products() -> List[dict]:
    """List all products in DB."""
    db = SessionLocal()
    products = db.query(ProductModel).all()
    return [Product.from_orm(p).model_dump() for p in products]

@mcp.tool()
def get_product(product_id: int) -> dict:
    """Get a product by ID."""
    db = SessionLocal()
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    if product:
        return Product.from_orm(product).model_dump()
    return {"error": "Product not found"}

@mcp.tool()
def add_product(id: int, name: str, price: float, description: str = None) -> dict:
    """Add a new product."""
    db = SessionLocal()
    new_product = ProductModel(id=id, name=name, price=price, description=description)
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return Product.from_orm(new_product).model_dump()

if __name__ == "__main__":
    mcp.run()
