# import asyncio
# import logging
# import os
# from dotenv import load_dotenv

# # Aiogram kutubxonalari
# from aiogram import Bot, Dispatcher
# from aiogram.enums import ParseMode
# from aiogram.client.default import DefaultBotProperties

# # Siz yaratgan fayllardan importlar
# from handlers import router
# from database import init_db

# # 1. .env faylidan o'zgaruvchilarni yuklaymiz
# load_dotenv()
# BOT_TOKEN = os.getenv("BOT_TOKEN")

# async def main():
#     # 2. Ma'lumotlar bazasini tekshiramiz va yaratamiz
#     # Bu dastur ishga tushganda jadvallarni tayyorlab qo'yadi
#     init_db()

#     # 3. Bot obyektini yaratamiz
#     # DefaultBotProperties orqali hamma xabarlar Markdown formatida chiqishini sozlaymiz
#     bot = Bot(
#         token=BOT_TOKEN,
#         default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
#     )
    
#     # 4. Dispatcher (voqealarni boshqaruvchi) yaratamiz
#     dp = Dispatcher()

#     # 5. Router-ni ulaymiz (barcha buyruqlar handlers.py ichida bo'lishi kerak)
#     dp.include_router(router)

#     # 6. Botni ishga tushiramiz (Polling rejimida)
#     print("--- Bot muvaffaqiyatli ishga tushdi ---")
#     print("Xatoliklar bo'lsa, terminalda ko'rinadi.")
    
#     try:
#         await dp.start_polling(bot)
#     finally:
#         await bot.session.close()

# if __name__ == "__main__":
#     # Loglarni yoqamiz (xatoliklarni ko'rib turish uchun juda muhim)
#     logging.basicConfig(level=logging.INFO)
    
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         print("\nBot to'xtatildi.")


import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommand

from handlers import router
from database import init_db

# .env faylidan tokenni yuklaymiz
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

async def main():
    # Ma'lumotlar bazasini ishga tushirish
    init_db()

    # Botni sozlash
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    
    dp = Dispatcher()
    dp.include_router(router)

    # --- MENYU TUGMALARINI SOZLASH ---
    main_menu_commands = [
        BotCommand(command="start", description="Botni ishga tushirish"),
        BotCommand(command="define", description="Lug'at/Tarjima"),
        BotCommand(command="vocab", description="Mening lug'atim"),
        BotCommand(command="quiz", description="Test yechish")
    ]
    await bot.set_my_commands(main_menu_commands)
    # ---------------------------------

    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi")