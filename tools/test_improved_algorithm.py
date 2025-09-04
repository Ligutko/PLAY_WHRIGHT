"""
Тест нового алгоритму форматування
"""

def test_new_algorithm():
    # Функція з покращеної програми
    def detect_language_smart(text):
        """Розумне визначення мови з пріоритетом на змішані речення"""
        # Українські індикатори
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ')
        ukrainian_words = [
            'багато', 'як', 'що', 'але', 'або', 'тому', 'сьогодні', 'можна', 'треба', 'правильно', 
            'скільки', 'кожен', 'кожна', 'усім', 'привіт', 'ми', 'поговоримо', 'про', 'тут',
            'слова', 'вирази', 'доведеться', 'вживати', 'щодня', 'робимо', 'помилки', 'розберемо',
            'використовується', 'іменники', 'між', 'різниця', 'це', 'цей', 'ця'
        ]
        
        # Англійські індикатори
        english_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
        english_words = [
            'much', 'many', 'little', 'few', 'how', 'what', 'the', 'and', 'computer', 'apple',
            'lot', 'long', 'right', 'say', 'difference', 'between', 'hello', 'today', 'talk',
            'have', 'there', 'this', 'that', 'with', 'from', 'they', 'we', 'you', 'time'
        ]
        
        text_lower = text.lower()
        
        # Підрахунок символів
        uk_chars = sum(1 for char in text if char in ukrainian_chars)
        en_chars = sum(1 for char in text if char in english_chars)
        
        # Підрахунок слів
        uk_words = sum(1 for word in ukrainian_words if word in text_lower)
        en_words = sum(1 for word in english_words if word in text_lower)
        
        # Спеціальна логіка для змішаних речень
        total_chars = uk_chars + en_chars
        if total_chars > 0:
            uk_ratio = uk_chars / total_chars
            en_ratio = en_chars / total_chars
        else:
            uk_ratio = en_ratio = 0
        
        # Логування для налагодження
        print(f"'{text[:40]}...'")
        print(f"  UK chars:{uk_chars}({uk_ratio:.2f}), EN chars:{en_chars}({en_ratio:.2f})")
        print(f"  UK words:{uk_words}, EN words:{en_words}")
        
        # Нова логіка визначення:
        # 1. Якщо є і UK і EN слова + близьке співвідношення літер -> розділити
        if uk_words > 0 and en_words > 0 and abs(uk_ratio - en_ratio) < 0.3:
            # Змішане речення - вибираємо по домінуючим словам
            result = "english" if en_words > uk_words else "ukrainian"
            print(f"  ЗМІШАНЕ → {result} (по словах)")
            return result
        
        # 2. Чіткий пріоритет на слова-індикатори
        elif en_words > 0 and uk_words == 0:
            print(f"  АНГЛІЙСЬКЕ (тільки EN слова)")
            return "english"
        elif uk_words > 0 and en_words == 0:
            print(f"  УКРАЇНСЬКЕ (тільки UA слова)")
            return "ukrainian"
        
        # 3. Змішані з перевагою одної мови
        elif en_words > uk_words:
            print(f"  АНГЛІЙСЬКЕ (більше EN слів)")
            return "english"
        elif uk_words > en_words:
            print(f"  УКРАЇНСЬКЕ (більше UA слів)")
            return "ukrainian"
        
        # 4. Тільки по літерах
        elif en_chars > uk_chars:
            print(f"  АНГЛІЙСЬКЕ (більше EN літер)")
            return "english"
        else:
            print(f"  УКРАЇНСЬКЕ (більше UA літер)")
            return "ukrainian"
    
    # Тест на вашому прикладі
    test_sentences = [
        "багато це much many або A lot of як правильно сказати скільки How much How many або how long яка різниця між Little і a little few і a few",
        "Усім привіт Сьогодні ми поговоримо про кількість і тут достатньо нюансів а ці слова та вирази нам доведеться вживати щодня",
        "Seven computers sim комп ютерів I have many computers у мене багато комп ютерів",
        "much використовується з незлічуваними іменниками",
        "How much water do you need today",
        "використовується у множині незлічувані іменники не можна порахувати"
    ]
    
    print("=== ТЕСТ ПОКРАЩЕНОГО АЛГОРИТМУ ===\n")
    
    for i, sentence in enumerate(test_sentences, 1):
        print(f"{i}. ", end="")
        result = detect_language_smart(sentence)
        print(f"   РЕЗУЛЬТАТ: {result}")
        print("-" * 60)

if __name__ == "__main__":
    test_new_algorithm()
