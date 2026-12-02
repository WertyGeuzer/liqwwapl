import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import init_db
from bot import bot, dp


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    bot_task = asyncio.create_task(
        dp.start_polling(bot)
    )

    yield

    bot_task.cancel()

    try:
        await bot_task
    except asyncio.CancelledError:
        pass

    await bot.session.close()


app = FastAPI(lifespan=lifespan)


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


app.mount(
    "/",
    StaticFiles(directory="web", html=True),
    name="web"
)