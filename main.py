from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import aiosqlite
import os

app = FastAPI()

ADMIN_KEY = os.getenv("ADMIN_KEY", "")


class Product(BaseModel):
    brand: str
    flavor: str
    price: float
    image: str = ""


def check_admin(key):
    if not ADMIN_KEY or key != ADMIN_KEY:
        raise HTTPException(403, "Нет доступа")


@app.on_event("startup")
async def startup():
    from database import init_db
    await init_db()


@app.get("/products")
async def get_products():
    async with aiosqlite.connect("liqwwapl.db") as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM products WHERE available = 1"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


@app.post("/admin/products")
async def add_product(
    product: Product,
    x_admin_key: str = Header(None)
):
    check_admin(x_admin_key)

    if product.price <= 0:
        raise HTTPException(400, "Неверная цена")

    async with aiosqlite.connect("liqwwapl.db") as db:
        await db.execute(
            """INSERT INTO products
            (brand, flavor, price, image)
            VALUES (?, ?, ?, ?)""",
            (
                product.brand,
                product.flavor,
                product.price,
                product.image
            )
        )
        await db.commit()

    return {"message": "Товар добавлен"}


@app.delete("/admin/products/{product_id}")
async def delete_product(
    product_id: int,
    x_admin_key: str = Header(None)
):
    check_admin(x_admin_key)

    async with aiosqlite.connect("liqwwapl.db") as db:
        await db.execute(
            "UPDATE products SET available = 0 WHERE id = ?",
            (product_id,)
        )
        await db.commit()

    return {"message": "Товар удалён"}


app.mount(
    "/",
    StaticFiles(directory="web", html=True),
    name="web"
)