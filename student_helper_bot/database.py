import sqlite3

def init_db():
    conn = sqlite3.connect('users_data.db')
    cursor = conn.cursor()
    # Foydalanuvchilar jadvali
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)''')
    # Lug'at jadvali
    cursor.execute('''CREATE TABLE IF NOT EXISTS dictionary 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       user_id INTEGER, 
                       word TEXT, 
                       translation TEXT, 
                       added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def add_to_vocab(user_id, word, translation):
    conn = sqlite3.connect('users_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO dictionary (user_id, word, translation) VALUES (?, ?, ?)", 
                   (user_id, word, translation))
    conn.commit()
    conn.close()



import sqlite3

def add_word_to_db(user_id, word, translation):
    conn = sqlite3.connect('users_data.db')
    cursor = conn.cursor()
    try:
        # Avval bu so'z bazada bor-yo'qligini tekshiramiz
        cursor.execute("SELECT * FROM dictionary WHERE user_id = ? AND word = ?", (user_id, word))
        if cursor.fetchone():
            return False # So'z allaqachon bor
        
        cursor.execute("INSERT INTO dictionary (user_id, word, translation) VALUES (?, ?, ?)", 
                       (user_id, word, translation))
        conn.commit()
        return True
    finally:
        conn.close()

def get_user_vocab(user_id):
    conn = sqlite3.connect('users_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT word, translation FROM dictionary WHERE user_id = ?", (user_id,))
    words = cursor.fetchall()
    conn.close()
    return words

import random

def get_quiz_data(user_id):
    conn = sqlite3.connect('users_data.db')
    cursor = conn.cursor()
    
    # Foydalanuvchining barcha so'zlarini olish
    cursor.execute("SELECT word, translation FROM dictionary WHERE user_id = ?", (user_id,))
    all_words = cursor.fetchall()
    conn.close()

    if len(all_words) < 4: # Test uchun kamida 4 ta so'z bo'lishi kerak
        return None

    # Bitta tasodifiy so'zni "savol" sifatida tanlaymiz
    target = random.choice(all_words)
    correct_word, correct_trans = target

    # Noto'g'ri variantlarni tanlaymiz
    other_trans = [w[1] for w in all_words if w[1] != correct_trans]
    wrong_options = random.sample(other_trans, min(len(other_trans), 3))

    # Variantlarni aralashtiramiz
    options = wrong_options + [correct_trans]
    random.shuffle(options)

    return {
        "question": correct_word,
        "answer": correct_trans,
        "options": options
    }