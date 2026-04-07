# import aiohttp
# from googletrans import Translator # pip install googletrans==3.1.0a0

# translator = Translator()

# async def get_word_info(word):
#     async with aiohttp.ClientSession() as session:
#         # 1. Ma'no va misollar olish
#         dict_url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        
#         async with session.get(dict_url) as response:
#             if response.status != 200:
#                 return None
            
#             data = await response.json()
#             entry = data[0]
            
#             # Asosiy ma'lumotlarni ajratib olish
#             definition = entry['meanings'][0]['definitions'][0].get('definition', 'No definition')
#             example = entry['meanings'][0]['definitions'][0].get('example', 'No example available')
#             phonetic = entry.get('phonetic', '')
            
#             # 2. O'zbekchaga tarjima qilish
#             translation = translator.translate(word, src='en', dest='uz').text
            
#             return {
#                 "word": word.capitalize(),
#                 "phonetic": phonetic,
#                 "definition": definition,
#                 "example": example,
#                 "translation": translation
#             }


# from gtts import gTTS
# import os

# async def create_audio(word):
#     # 'temp' papkasi borligini tekshiramiz (fayllarni vaqtincha saqlash uchun)
#     if not os.path.exists('temp'):
#         os.makedirs('temp')
    
#     file_path = f"temp/{word}.mp3"
    
#     # Agar bu so'z oldin yuklangan bo'lsa, qayta yuklamaymiz (resursni tejaymiz)
#     if not os.path.exists(file_path):
#         tts = gTTS(text=word, lang='en')
#         tts.save(file_path)
    
#     return file_path



# import pytesseract
# from PIL import Image
# import os

# Agar Windowsda bo'lsangiz, tesseract yo'lini ko'rsatish shart:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# async def extract_text_from_image(image_path):
#     # Rasmni ochamiz va matnni o'qiymiz
#     image = Image.open(image_path)
#     text = pytesseract.image_to_string(image, lang='eng') # Faqat inglizcha matnlar uchun
    
#     if not text.strip():
#         return None, []

#     # Murakkab so'zlarni filtrlash (masalan, 8 tadan ko'p harfli so'zlar)
#     words = text.split()
#     complex_words = list(set([w.strip('.,!?:;()').lower() for w in words if len(w) > 7]))
    
#     return text, complex_words[:10] # Top 10 ta qiyin so'zni qaytaramiz


import os
import aiohttp
from googletrans import Translator
from gtts import gTTS

translator = Translator()

# 1. So'z haqida ma'lumot olish
async def get_word_info(word):
    async with aiohttp.ClientSession() as session:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                entry = data[0]
                meaning = entry['meanings'][0]['definitions'][0].get('definition', 'No definition')
                example = entry['meanings'][0]['definitions'][0].get('example', 'No example')
                phonetic = entry.get('phonetic', '')
                uz_trans = translator.translate(word, src='en', dest='uz').text
                
                return {
                    "word": word.capitalize(),
                    "phonetic": phonetic,
                    "definition": meaning,
                    "example": example,
                    "translation": uz_trans
                }
            return None

# 2. Audio yaratish
async def create_audio(word):
    if not os.path.exists('temp'): os.makedirs('temp')
    file_path = f"temp/{word}.mp3"
    if not os.path.exists(file_path):
        tts = gTTS(text=word, lang='en')
        tts.save(file_path)
    return file_path

# 3. RASMDAN O'QISH (Online API usuli - Dastur o'rnatish shart emas)
async def extract_text_from_image(image_path):
    try:
        # OCR.space bepul API xizmati (apikey='helloworld' test uchun)
        url = "https://api.ocr.space/parse/image"
        
        data = aiohttp.FormData()
        data.add_field('apikey', 'helloworld') 
        data.add_field('language', 'eng')
        data.add_field('file', open(image_path, 'rb'))
            
        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=data) as response:
                result = await response.json()
                
                if result.get('OCRExitCode') == 1:
                    text = result['ParsedResults'][0]['ParsedText']
                    words = text.split()
                    # Qiyin so'zlarni ajratish (7 tadan ko'p harfli so'zlar)
                    hard_words = list(set([w.strip('.,!?:;()').lower() for w in words if len(w) > 7]))
                    return text, hard_words[:8]
                return None, []
    except Exception as e:
        print(f"OCR Error: {e}")
        return None, []