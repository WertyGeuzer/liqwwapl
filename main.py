import asyncio
import secrets
from contextlib import asynccontextmanager

import aiosqlite
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import init_db
from bot import bot, dp
from config import ADMIN_KEY


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    bot_task = asyncio.create_task(dp.start_polling(bot))
    yield
    bot_task.cancel()
    try:
        await bot_task
    except asyncio.CancelledError:
        pass
    await bot.session.close()


app = FastAPI(lifespan=lifespan)


class Product(BaseModel):
    brand: str
    flavor: str
    price: float
    image: str = ""


@app.get("/products")
async def products():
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
    x_admin_key: str = Header(default="")
):
    if not ADMIN_KEY or not secrets.compare_digest(x_admin_key, ADMIN_KEY):
        raise HTTPException(status_code=403, detail="Неверный пароль")

    async with aiosqlite.connect("liqwwapl.db") as db:
        await db.execute(
            """
            INSERT INTO products (brand, flavor, price, image, available)
            VALUES (?, ?, ?, ?, 1)
            """,
            (
                product.brand,
                product.flavor,
                product.price,
                product.image
            )
        )
        await db.commit()

    return {"message": "Товар добавлен"}


app.mount("/", StaticFiles(directory="web", html=True), name="web")