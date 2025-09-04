"""
ФІКС для форматування та озвучки
"""

def fixed_detect_language(text):
    """Виправлений алгоритм визначення мови"""
    # Українські літери (включаючи специфічні)
    ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ')
    # Англійські літери
    english_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
    
    # Підрахунок українських символів
    uk_count = sum(1 for char in text if char in ukrainian_chars)
    # Підрахунок англійських символів
    en_count = sum(1 for char in text if char in english_chars)
    
    # Українські слова-індикатори
    ukrainian_words = ['багато', 'який', 'яка', 'яке', 'як', 'що', 'але', 'або', 'тому', 'сьогодні', 
                      'кожен', 'кожна', 'кожне', 'ця', 'цей', 'це', 'наш', 'наша', 'наше', 'ми',
                      'використовується', 'використовувати', 'можна', 'треба', 'потрібно', 'правильно',
                      'кілька', 'скільки', 'чому', 'тут', 'там', 'сказати', 'говорити', 'робити']
    
    # Англійські слова-індикатори  
    english_words = ['much', 'many', 'little', 'few', 'how', 'what', 'the', 'and', 'but', 'or',
                    'there', 'have', 'has', 'this', 'that', 'with', 'from', 'they', 'we', 'you',
                    'computer', 'use', 'enough', 'apple', 'work', 'time', 'people', 'friends']
    
    text_lower = text.lower()
    
    # Перевірка на наявність характерних слів
    uk_words_found = sum(1 for word in ukrainian_words if word in text_lower)
    en_words_found = sum(1 for word in english_words if word in text_lower)
    
    print(f"DEBUG: Text='{text[:50]}...' uk_chars={uk_count}, en_chars={en_count}, uk_words={uk_words_found}, en_words={en_words_found}")
    
    # Комбінований алгоритм визначення
    if uk_count > 2 or uk_words_found > 0:
        return "ukrainian"
    elif en_count > 2 or en_words_found > 0:
        return "english"
    elif uk_count > en_count:
        return "ukrainian"
    else:
        return "english"

def fixed_auto_format_bilingual(text):
    """Виправлене автоматичне форматування"""
    lines = text.split('\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            formatted_lines.append("")
            continue
        
        # Пропустити вже відформатовані лінії та заголовки
        if line.startswith('[UA]') or line.startswith('[EN]') or line.startswith('#'):
            formatted_lines.append(line)
            continue
        
        # Визначити мову та додати тег
        language = fixed_detect_language(line)
        
        if language == "ukrainian":
            formatted_lines.append(f"[UA] {line}")
        else:
            formatted_lines.append(f"[EN] {line}")
    
    return '\n'.join(formatted_lines)

# Тест
if __name__ == "__main__":
    test_text = """багато це much many або A lot of як правильно сказати скільки How much How many або how long яка різниця між Little і a little few і a few
Усім привіт Сьогодні ми поговоримо про кількість і тут достатньо нюансів а ці слова та вирази нам доведеться вживати щодня І щодня ми
робимо один і ті самі помилки Сьогодні ми все це розберемо і якщо дослухаєте до кінця Зможете впливати на кількість людинею в кільності
Seven computers sim комп ютерів I have many computers у мене багато комп ютерів мach використовується з незлі именниками які не 
використовуються у множині незлічувані іменники не можна порахувати money полідьки наскільки грошей many використовуються
незлічуваними так таких іменник належить наприклад іxa батер масло вершкове між- м'ясо брка упрі 43 про соус спагетті спагетті рідний"""
    
    print("=== ТЕСТ ФОРМАТУВАННЯ ===")
    print("ОРИГІНАЛЬНИЙ ТЕКСТ:")
    print(test_text[:200] + "...")
    print("\n" + "="*50)
    
    formatted = fixed_auto_format_bilingual(test_text)
    print("ВІДФОРМАТОВАНИЙ ТЕКСТ:")
    print(formatted)
