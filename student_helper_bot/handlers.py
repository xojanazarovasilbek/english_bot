import os
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile

# O'zingiz yaratgan boshqa fayllardan importlar
from utils import get_word_info, create_audio, extract_text_from_image
from database import add_word_to_db, get_user_vocab, get_quiz_data

# 1. Routerni yaratish (faqat bir marta!)
router = Router()

# --- BUYRUQLAR (COMMANDS) ---

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Salom! Men talabalar uchun ingliz tili yordamchisiman.\n\n"
        "Buyruqlar:\n"
        "🔍 /define <so'z> - Ma'nosi va tarjimasi\n"
        "📚 /vocab - Saqlangan so'zlar\n"
        "🎮 /quiz - So'zlarni yodlash uchun test\n"
        "🖼 Rasm yuboring - Matnni o'qish (OCR)\n\n"
        "Boshlash uchun: `/define success`",
        parse_mode="Markdown"
    )
@router.message(Command("define"))
async def cmd_define(message: types.Message):
    # Buyruqdan keyingi barcha matnni bitta qilib olamiz
    # /define I study at 35 schools -> "I study at 35 schools"
    full_text = message.text.replace("/define", "").strip()

    if not full_text:
        await message.answer("Iltimos, so'z yoki gap yuboring. Masalan: `/define study at school`", parse_mode="Markdown")
        return

    # Matn bitta so'zdan iboratmi yoki gapmi?
    words_list = full_text.split()
    
    if len(words_list) == 1:
        # Eski mantiq: Bitta so'z uchun lug'atdan ma'lumot qidiramiz
        word = words_list[0]
        info = await get_word_info(word)

        if not info:
            await message.answer(f"Kechirasiz, '{word}' so'zini lug'atdan topa olmadim. 😕")
            return

        text = (
            f"🔍 **Word:** {info['word']} [{info.get('phonetic', '')}]\n"
            f"🇺🇿 **Tarjimasi:** {info['translation']}\n\n"
            f"📖 **Definition:** {info['definition']}\n"
            f"📝 **Example:** *{info['example']}*"
        )
        
        callback_data_text = word
    else:
        # Yangi mantiq: Gap bo'lsa, shunchaki tarjima qilamiz
        from utils import translator # translator utils'da borligiga ishonch hosil qiling
        
        try:
            translation = translator.translate(full_text, src='en', dest='uz').text
            text = (
                f"📝 **Original:** {full_text}\n"
                f"🇺🇿 **Tarjimasi:** {translation}"
            )
            # Callback data uzunligi 64 belgidan oshmasligi kerak, shuning uchun ID yoki qisqa matn ishlatiladi
            callback_data_text = full_text[:30] 
        except Exception as e:
            await message.answer("Tarjima qilishda xatolik yuz berdi.")
            return

    # Tugmalar yaratish
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🔊 Listen", callback_data=f"listen_{callback_data_text}"))
    
    # Faqat bitta so'z bo'lsagina "Add to Vocabulary" tugmasini chiqaramiz
    if len(words_list) == 1:
        builder.row(types.InlineKeyboardButton(text="➕ Add to Vocabulary", callback_data=f"add_{callback_data_text}"))

    await message.answer(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

@router.message(Command("vocab"))
async def show_vocabulary(message: types.Message):
    user_id = message.from_user.id
    words = get_user_vocab(user_id)
    
    if not words:
        await message.answer("Sizning lug'atingiz hali bo'sh. So'z qo'shish uchun /define dan foydalaning.")
        return

    text = "📚 **Sizning lug'atingiz:**\n\n"
    for i, (word, trans) in enumerate(words, 1):
        text += f"{i}. **{word}** - {trans}\n"
    
    await message.answer(text, parse_mode="Markdown")

@router.message(Command("quiz"))
async def start_quiz(message: types.Message):
    data = get_quiz_data(message.from_user.id)
    
    if not data:
        await message.answer("Test uchun lug'atingizda kamida 4 ta so'z bo'lishi kerak. 📚")
        return

    builder = InlineKeyboardBuilder()
    for option in data['options']:
        is_correct = "1" if option == data['answer'] else "0"
        builder.row(types.InlineKeyboardButton(
            text=option, 
            callback_data=f"quiz_{is_correct}_{data['question']}")
        )

    await message.answer(
        f"🤔 Bu so'zning tarjimasi nima?\n\n🔥 **{data['question'].upper()}**",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )

# --- CALLBACK HANDLERS (TUGMALAR) ---

@router.callback_query(F.data.startswith("add_"))
async def handle_add_word(callback: types.CallbackQuery):
    word = callback.data.replace("add_", "")
    lines = callback.message.text.split('\n')
    translation = "No translation"
    for line in lines:
        if "Tarjimasi:" in line:
            translation = line.replace("🇺🇿 Tarjimasi: ", "").strip()

    added = add_word_to_db(callback.from_user.id, word, translation)
    await callback.answer("✅ Qo'shildi!" if added else "⚠️ Bor ekan.", show_alert=not added)
    if added:
        await callback.message.edit_reply_markup(reply_markup=None)

@router.callback_query(F.data.startswith("listen_"))
async def handle_listen(callback: types.CallbackQuery):
    word = callback.data.replace("listen_", "")
    try:
        audio_path = await create_audio(word)
        await callback.message.answer_voice(voice=FSInputFile(audio_path), caption=f"🎧 {word}")
        await callback.answer()
    except Exception as e:
        await callback.answer("Xatolik!")

@router.callback_query(F.data.startswith("quiz_"))
async def check_quiz(callback: types.CallbackQuery):
    is_correct = callback.data.split("_")[1] == "1"
    text = "✅ To'g'ri!" if is_correct else "❌ Noto'g'ri."
    await callback.message.edit_text(text)
    await callback.answer()

# --- OCR (PHOTO) ---

@router.message(F.photo)
async def handle_ocr(message: types.Message):
    msg = await message.answer("Rasmdagi matn o'qilmoqda va tarjima qilinmoqda... 🔄")
    
    try:
        # 1. Rasmni yuklab olish
        photo = message.photo[-1]
        file_info = await message.bot.get_file(photo.file_id)
        if not os.path.exists('temp'): os.makedirs('temp')
        photo_path = f"temp/{photo.file_id}.jpg"
        await message.bot.download_file(file_info.file_path, photo_path)

        # 2. Matnni rasmdan o'qib olish (Online API orqali)
        text, hard_words = await extract_text_from_image(photo_path)
        
        if not text or len(text.strip()) < 2:
            await msg.edit_text("Rasmda matn aniqlanmadi. 😕")
            return

        # 3. ANIQLANGAN MATNNI TARJIMA QILISH (Yangi qism)
        from utils import translator
        try:
            # Matn juda uzun bo'lsa, tarjima xato bermasligi uchun qisqartirib olamiz
            translated_text = translator.translate(text[:1000], src='en', dest='uz').text
        except Exception:
            translated_text = "Tarjima qilishda xatolik yuz berdi."

        # 4. NATIJANI CHIQARISH
        response = f"📝 **Aniqlangan matn (EN):**\n`{text[:300]}...`\n\n"
        response += f"🇺🇿 **Tarjimasi (UZ):**\n{translated_text[:500]}...\n\n"
        
        if hard_words:
            response += "🧐 **Qiyin so'zlar:**\n" + "\n".join([f"• {w}" for w in hard_words])
            response += "\n\nMa'nosini bilish uchun: `/define so'z`"

        await msg.edit_text(response, parse_mode="Markdown")

        # Rasmni o'chirish
        if os.path.exists(photo_path): os.remove(photo_path)
            
    except Exception as e:
        print(f"OCR Error: {e}")
        await msg.edit_text("Xatolik yuz berdi. Qaytadan urinib ko'ring.")