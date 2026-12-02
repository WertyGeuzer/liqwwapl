from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import init_db

app = FastAPI(title="LIQWWAPL")


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/")
async def home():
    return {
        "shop": "LIQWWAPL",
        "status": "online"
    }


@app.get("/products")
async def products():
    import aiosqlite

    async with aiosqlite.connect("liqwwapl.db") as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            "SELECT * FROM products WHERE available = 1"
        )

        rows = await cursor.fetchall()

        return [dict(row) for row in rows]


@app.get("/health")
async def health():
    return {"status": "ok"}