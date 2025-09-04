# 🎬 СИСТЕМА ЧАНКІНГУ ДЛЯ ВІДЕО-УРОКІВ
## AI Video Lesson Generator - Інтелектуальне розбиття контенту

---

## 📋 ЗМІСТ
1. [Концепція чанкінгу](#концепція-чанкінгу)
2. [Типи чанків для відео](#типи-чанків-для-відео)
3. [Алгоритми розбиття](#алгоритми-розбиття)
4. [Синхронізація з відео](#синхронізація-з-відео)
5. [Адаптивний чанкінг](#адаптивний-чанкінг)
6. [Код реалізації](#код-реалізації)

---

## 🎯 КОНЦЕПЦІЯ ЧАНКІНГУ

### Що таке чанкінг для відео-уроків?
**Чанкінг** - це інтелектуальне розбиття навчального контенту на логічні сегменти (чанки), кожен з яких:

- ✅ **Має завершену думку** (концепцію, приклад, пояснення)
- ✅ **Оптимальний для сприйняття** (не занадто короткий/довгий)
- ✅ **Синхронізований з відео** (титри, анімації, переходи)
- ✅ **Адаптований під мову** (українська/англійська специфіка)

### Чому це важливо для відео-уроків?
```
🧠 КОГНІТИВНА АРХІТЕКТУРА:
┌─────────────────────────────────────────────────────┐
│  УВАГА СТУДЕНТА (7±2 концепції одночасно)          │
├─────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │   ЧАНК 1    │ │   ЧАНК 2    │ │   ЧАНК 3    │   │
│  │ Вступ       │ │ Концепція   │ │ Приклад     │   │
│  │ (30-45 сек) │ │ (60-90 сек) │ │ (45-60 сек) │   │
│  └─────────────┘ └─────────────┘ └─────────────┘   │
├─────────────────────────────────────────────────────┤
│           ВІДЕО СИНХРОНІЗАЦІЯ                       │
│  [Анімація]    [Слайд]     [Код демо]              │
└─────────────────────────────────────────────────────┘
```

---

## 🎭 ТИПИ ЧАНКІВ ДЛЯ ВІДЕО

### 1. **СТРУКТУРНІ ЧАНКИ**
```python
class StructuralChunk:
    """Чанки за структурою уроку"""
    
    INTRO = "intro"              # Вступ (30-60 сек)
    OVERVIEW = "overview"        # Огляд теми (45-90 сек)
    CONCEPT = "concept"          # Основна концепція (60-120 сек)
    EXAMPLE = "example"          # Приклад (45-90 сек)
    PRACTICE = "practice"        # Практичне завдання (90-180 сек)
    SUMMARY = "summary"          # Підсумок (30-60 сек)
    TRANSITION = "transition"    # Перехід між темами (15-30 сек)
    CONCLUSION = "conclusion"    # Висновок (30-45 сек)
```

### 2. **СЕМАНТИЧНІ ЧАНКИ**
```python
class SemanticChunk:
    """Чанки за змістом"""
    
    DEFINITION = "definition"    # Визначення терміну
    EXPLANATION = "explanation"  # Пояснення процесу
    COMPARISON = "comparison"    # Порівняння понять
    DEMONSTRATION = "demo"       # Демонстрація коду
    THEORY = "theory"           # Теоретичний матеріал
    PRACTICAL = "practical"     # Практичні поради
    TROUBLESHOOTING = "debug"   # Вирішення проблем
```

### 3. **ТЕМПОРАЛЬНІ ЧАНКИ**
```python
class TemporalChunk:
    """Чанки за часовими характеристиками"""
    
    MICRO = "micro"        # 15-30 сек (ключова думка)
    SHORT = "short"        # 30-60 сек (концепція)
    MEDIUM = "medium"      # 60-120 сек (детальне пояснення)
    LONG = "long"          # 120-300 сек (комплексна тема)
    EXTENDED = "extended"  # 300+ сек (проектна робота)
```

### 4. **КОГНІТИВНІ ЧАНКИ**
```python
class CognitiveChunk:
    """Чанки за складністю сприйняття"""
    
    SIMPLE = "simple"        # Проста інформація
    MODERATE = "moderate"    # Помірна складність
    COMPLEX = "complex"      # Складна концепція
    ADVANCED = "advanced"    # Експертний рівень
```

---

## 🧠 АЛГОРИТМИ РОЗБИТТЯ

### 1. **ЛІНГВІСТИЧНИЙ АНАЛІЗ**
```python
class LinguisticChunker:
    """Розбиття на основі мовних паттернів"""
    
    def analyze_text_structure(self, text):
        """
        Аналіз структури тексту:
        - Речення та параграфи
        - Сполучники та маркери переходів
        - Питальні та окличні речення
        - Списки та перелічення
        """
        
        chunks = []
        
        # 1. Розбиття по параграфах
        paragraphs = text.split('\n\n')
        
        for paragraph in paragraphs:
            # 2. Аналіз на наявність маркерів
            if self.has_transition_markers(paragraph):
                chunks.extend(self.split_by_markers(paragraph))
            else:
                # 3. Розбиття по реченнях з урахуванням довжини
                sentences = self.split_sentences(paragraph)
                chunks.extend(self.group_sentences_by_length(sentences))
        
        return chunks
    
    def has_transition_markers(self, text):
        """Перевірка наявності маркерів переходів"""
        markers = [
            # Українські маркери
            "по-перше", "по-друге", "далі", "тепер", "отже", 
            "наприклад", "зокрема", "крім того", "однак",
            "з іншого боку", "підсумовуючи", "висновок",
            
            # Англійські маркери  
            "first", "second", "next", "then", "therefore",
            "for example", "however", "on the other hand",
            "in conclusion", "to summarize", "furthermore"
        ]
        
        return any(marker in text.lower() for marker in markers)
```

### 2. **СЕМАНТИЧНИЙ АНАЛІЗ**
```python
class SemanticChunker:
    """Розбиття на основі семантичної схожості"""
    
    def __init__(self):
        # Ініціалізація моделей для векторизації
        self.embeddings_model = self.load_embeddings_model()
        
    def chunk_by_semantic_similarity(self, text, threshold=0.7):
        """
        Розбиття тексту на семантично схожі частини
        """
        sentences = self.split_sentences(text)
        
        if len(sentences) <= 1:
            return [text]
        
        # Отримуємо векторні представлення
        embeddings = [
            self.get_sentence_embedding(sent) 
            for sent in sentences
        ]
        
        # Групуємо схожі речення
        chunks = []
        current_chunk = [sentences[0]]
        
        for i in range(1, len(sentences)):
            similarity = self.cosine_similarity(
                embeddings[i-1], 
                embeddings[i]
            )
            
            if similarity >= threshold:
                # Речення семантично схоже - додаємо до поточного чанку
                current_chunk.append(sentences[i])
            else:
                # Нова тема - починаємо новий чанк
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentences[i]]
        
        # Додаємо останній чанк
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
```

### 3. **КОНТЕКСТНИЙ АНАЛІЗ**
```python
class ContextualChunker:
    """Розбиття з урахуванням контексту програмування"""
    
    def chunk_programming_content(self, text):
        """
        Спеціальний алгоритм для програмувального контенту
        """
        chunks = []
        
        # Розпізнаємо блоки коду
        code_blocks = self.extract_code_blocks(text)
        text_blocks = self.extract_text_blocks(text)
        
        for i, text_block in enumerate(text_blocks):
            # Текстове пояснення
            if self.is_explanation_block(text_block):
                chunks.append({
                    "type": "explanation",
                    "content": text_block,
                    "duration_estimate": self.estimate_reading_time(text_block)
                })
            
            # Код з поясненням
            if i < len(code_blocks):
                chunks.append({
                    "type": "code_demo",
                    "content": code_blocks[i],
                    "explanation": self.generate_code_explanation(code_blocks[i]),
                    "duration_estimate": self.estimate_demo_time(code_blocks[i])
                })
        
        return chunks
    
    def estimate_reading_time(self, text, wpm=150):
        """Оцінка часу читання (слів за хвилину)"""
        words = len(text.split())
        return (words / wpm) * 60  # секунди
    
    def estimate_demo_time(self, code, base_time=10):
        """Оцінка часу демонстрації коду"""
        lines = len(code.split('\n'))
        complexity_factor = self.analyze_code_complexity(code)
        return base_time + (lines * 2) + (complexity_factor * 5)
```

---

## 🎬 СИНХРОНІЗАЦІЯ З ВІДЕО

### 1. **ТАЙМ-КОДИ ТА МАРКЕРИ**
```python
class VideoSynchronizer:
    """Синхронізація чанків з відео контентом"""
    
    def __init__(self):
        self.timeline = []
        self.transitions = {}
        
    def create_video_timeline(self, chunks):
        """
        Створення відео тайм-лайну на основі чанків
        """
        timeline = []
        current_time = 0
        
        for i, chunk in enumerate(chunks):
            # Розрахунок тривалості чанку
            duration = self.calculate_chunk_duration(chunk)
            
            # Додавання переходів між чанками
            if i > 0:
                transition_duration = self.get_transition_duration(
                    chunks[i-1], chunk
                )
                current_time += transition_duration
            
            # Створення відео сегменту
            video_segment = {
                "chunk_id": chunk["id"],
                "start_time": current_time,
                "end_time": current_time + duration,
                "duration": duration,
                "type": chunk["type"],
                "content": chunk["content"],
                
                # Відео параметри
                "scene_type": self.determine_scene_type(chunk),
                "animation_type": self.determine_animation(chunk),
                "background": self.select_background(chunk),
                "text_overlay": self.generate_text_overlay(chunk)
            }
            
            timeline.append(video_segment)
            current_time += duration
        
        return timeline
    
    def determine_scene_type(self, chunk):
        """Визначення типу сцени для чанку"""
        scene_mapping = {
            "intro": "presenter_intro",
            "concept": "concept_visualization", 
            "example": "code_demo",
            "practice": "interactive_exercise",
            "summary": "key_points_review"
        }
        
        return scene_mapping.get(chunk["type"], "default_scene")
```

### 2. **АДАПТИВНІ ПЕРЕХОДИ**
```python
class TransitionManager:
    """Управління переходами між чанками"""
    
    def __init__(self):
        self.transition_types = {
            "smooth": {"duration": 1.0, "effect": "fade"},
            "dynamic": {"duration": 0.5, "effect": "slide"},
            "emphasis": {"duration": 1.5, "effect": "zoom"},
            "context_switch": {"duration": 2.0, "effect": "wipe"}
        }
    
    def select_transition(self, from_chunk, to_chunk):
        """
        Вибір переходу на основі типів чанків
        """
        transition_rules = {
            ("concept", "example"): "dynamic",
            ("example", "practice"): "emphasis", 
            ("practice", "summary"): "smooth",
            ("intro", "overview"): "smooth",
            ("overview", "concept"): "dynamic"
        }
        
        key = (from_chunk["type"], to_chunk["type"])
        transition_type = transition_rules.get(key, "smooth")
        
        return self.transition_types[transition_type]
```

---

## 🔄 АДАПТИВНИЙ ЧАНКІНГ

### 1. **АУДИТОРНО-ОРІЄНТОВАНИЙ ЧАНКІНГ**
```python
class AudienceAdaptiveChunker:
    """Адаптація чанків під цільову аудиторію"""
    
    def __init__(self):
        self.audience_profiles = {
            "beginner": {
                "max_chunk_duration": 90,      # секунди
                "concepts_per_chunk": 1,       # одна концепція
                "explanation_ratio": 0.7,     # 70% пояснень
                "example_ratio": 0.3,         # 30% прикладів
                "pause_frequency": "high"     # часті паузи
            },
            
            "intermediate": {
                "max_chunk_duration": 120,
                "concepts_per_chunk": 2,
                "explanation_ratio": 0.5,
                "example_ratio": 0.5,
                "pause_frequency": "medium"
            },
            
            "advanced": {
                "max_chunk_duration": 180,
                "concepts_per_chunk": 3,
                "explanation_ratio": 0.3,
                "example_ratio": 0.7,
                "pause_frequency": "low"
            }
        }
    
    def adapt_chunks_for_audience(self, chunks, audience_level):
        """Адаптація чанків під рівень аудиторії"""
        profile = self.audience_profiles[audience_level]
        adapted_chunks = []
        
        for chunk in chunks:
            if chunk["duration"] > profile["max_chunk_duration"]:
                # Розбиваємо надто довгі чанки
                sub_chunks = self.split_long_chunk(chunk, profile)
                adapted_chunks.extend(sub_chunks)
            else:
                # Адаптуємо контент
                adapted_chunk = self.adapt_chunk_content(chunk, profile)
                adapted_chunks.append(adapted_chunk)
        
        return adapted_chunks
```

### 2. **МОВНО-СПЕЦИФІЧНИЙ ЧАНКІНГ**
```python
class LanguageSpecificChunker:
    """Чанкінг з урахуванням мовних особливостей"""
    
    def __init__(self):
        self.language_configs = {
            "ukrainian": {
                "avg_word_length": 6.2,
                "reading_speed": 130,      # слів за хвилину
                "pause_after_sentence": 0.8,
                "pause_after_paragraph": 1.5,
                "emphasis_markers": ["важливо", "зверніть увагу", "пам'ятайте"]
            },
            
            "english": {
                "avg_word_length": 4.7,
                "reading_speed": 150,
                "pause_after_sentence": 0.6,
                "pause_after_paragraph": 1.2,
                "emphasis_markers": ["important", "note", "remember"]
            }
        }
    
    def chunk_by_language_patterns(self, text, language):
        """Чанкінг з урахуванням мовних паттернів"""
        config = self.language_configs[language]
        
        # Розбиття по реченнях
        sentences = self.language_aware_sentence_split(text, language)
        
        chunks = []
        current_chunk = []
        current_duration = 0
        
        for sentence in sentences:
            sentence_duration = self.calculate_sentence_duration(
                sentence, config
            )
            
            # Перевірка на маркери важливості
            if self.has_emphasis_marker(sentence, config["emphasis_markers"]):
                # Виділяємо в окремий чанк
                if current_chunk:
                    chunks.append(self.create_chunk(current_chunk, current_duration))
                    current_chunk = []
                    current_duration = 0
                
                chunks.append(self.create_emphasis_chunk(sentence, sentence_duration))
            else:
                current_chunk.append(sentence)
                current_duration += sentence_duration
                
                # Перевірка максимальної тривалості
                if current_duration > 120:  # 2 хвилини
                    chunks.append(self.create_chunk(current_chunk, current_duration))
                    current_chunk = []
                    current_duration = 0
        
        # Останній чанк
        if current_chunk:
            chunks.append(self.create_chunk(current_chunk, current_duration))
        
        return chunks
```

---

## 🎯 ІНТЕЛЕКТУАЛЬНІ СТРАТЕГІЇ

### 1. **КОГНІТИВНЕ НАВАНТАЖЕННЯ**
```python
class CognitiveLoadAnalyzer:
    """Аналіз когнітивного навантаження чанків"""
    
    def calculate_cognitive_load(self, chunk):
        """
        Розрахунок когнітивного навантаження:
        - Кількість нових термінів
        - Складність синтаксису
        - Абстрактність концепцій
        - Міжпредметні зв'язки
        """
        
        load_factors = {
            "new_terms": self.count_new_terms(chunk),
            "syntax_complexity": self.analyze_syntax_complexity(chunk),
            "abstraction_level": self.measure_abstraction(chunk),
            "cross_references": self.count_cross_references(chunk)
        }
        
        # Вагові коефіцієнти
        weights = {
            "new_terms": 0.3,
            "syntax_complexity": 0.25,
            "abstraction_level": 0.25,
            "cross_references": 0.2
        }
        
        total_load = sum(
            load_factors[factor] * weights[factor]
            for factor in load_factors
        )
        
        return {
            "total_load": total_load,
            "category": self.categorize_load(total_load),
            "recommendations": self.generate_recommendations(load_factors)
        }
    
    def categorize_load(self, load_value):
        """Категоризація навантаження"""
        if load_value < 0.3:
            return "low"
        elif load_value < 0.7:
            return "moderate"
        else:
            return "high"
    
    def generate_recommendations(self, load_factors):
        """Генерація рекомендацій для зменшення навантаження"""
        recommendations = []
        
        if load_factors["new_terms"] > 5:
            recommendations.append("Додати глосарій термінів")
            
        if load_factors["syntax_complexity"] > 0.8:
            recommendations.append("Розбити на простіші речення")
            
        if load_factors["abstraction_level"] > 0.8:
            recommendations.append("Додати конкретні приклади")
        
        return recommendations
```

### 2. **ДИНАМІЧНА ОПТИМІЗАЦІЯ**
```python
class DynamicChunkOptimizer:
    """Динамічна оптимізація чанків під час виконання"""
    
    def __init__(self):
        self.performance_metrics = {}
        self.user_feedback = {}
        
    def optimize_chunks_realtime(self, chunks, user_data):
        """
        Оптимізація чанків в реальному часі на основі:
        - Швидкості сприйняття користувача
        - Фідбеку та взаємодії
        - Паузами та повторами
        """
        
        optimized_chunks = []
        
        for chunk in chunks:
            # Аналіз поведінки користувача
            user_engagement = self.analyze_user_engagement(chunk, user_data)
            
            if user_engagement["attention_drop"]:
                # Розбиваємо чанк на менші частини
                sub_chunks = self.split_chunk_adaptively(chunk)
                optimized_chunks.extend(sub_chunks)
            
            elif user_engagement["seeking_more_detail"]:
                # Додаємо додаткові пояснення
                enhanced_chunk = self.enhance_chunk_detail(chunk)
                optimized_chunks.append(enhanced_chunk)
            
            else:
                optimized_chunks.append(chunk)
        
        return optimized_chunks
```

---

## 💻 ПОВНА РЕАЛІЗАЦІЯ

### Головний клас системи чанкінгу
```python
class VideoLessonChunker:
    """
    Головна система чанкінгу для відео-уроків
    """
    
    def __init__(self, config=None):
        self.config = config or self.get_default_config()
        
        # Ініціалізація компонентів
        self.linguistic_chunker = LinguisticChunker()
        self.semantic_chunker = SemanticChunker()
        self.contextual_chunker = ContextualChunker()
        self.video_synchronizer = VideoSynchronizer()
        self.transition_manager = TransitionManager()
        self.cognitive_analyzer = CognitiveLoadAnalyzer()
        self.dynamic_optimizer = DynamicChunkOptimizer()
        
    def process_lesson_content(self, lesson_script, metadata=None):
        """
        Головна функція обробки контенту уроку
        
        Args:
            lesson_script: Текст сценарію уроку
            metadata: Додаткові дані (рівень аудиторії, мова, тема)
        
        Returns:
            Структурований набір чанків з тайм-лайном
        """
        
        # 1. Первинний аналіз контенту
        content_analysis = self.analyze_content_structure(lesson_script)
        
        # 2. Мульти-алгоритмічне чанкування
        linguistic_chunks = self.linguistic_chunker.analyze_text_structure(lesson_script)
        semantic_chunks = self.semantic_chunker.chunk_by_semantic_similarity(lesson_script)
        contextual_chunks = self.contextual_chunker.chunk_programming_content(lesson_script)
        
        # 3. Об'єднання результатів
        consolidated_chunks = self.consolidate_chunk_results(
            linguistic_chunks, 
            semantic_chunks, 
            contextual_chunks
        )
        
        # 4. Оптимізація під аудиторію
        if metadata and metadata.get("audience_level"):
            audience_chunker = AudienceAdaptiveChunker()
            consolidated_chunks = audience_chunker.adapt_chunks_for_audience(
                consolidated_chunks, 
                metadata["audience_level"]
            )
        
        # 5. Мовна адаптація
        if metadata and metadata.get("language"):
            language_chunker = LanguageSpecificChunker()
            consolidated_chunks = language_chunker.chunk_by_language_patterns(
                consolidated_chunks, 
                metadata["language"]
            )
        
        # 6. Аналіз когнітивного навантаження
        for chunk in consolidated_chunks:
            chunk["cognitive_load"] = self.cognitive_analyzer.calculate_cognitive_load(chunk)
        
        # 7. Створення відео тайм-лайну
        video_timeline = self.video_synchronizer.create_video_timeline(consolidated_chunks)
        
        # 8. Генерація переходів
        for i in range(len(video_timeline) - 1):
            transition = self.transition_manager.select_transition(
                video_timeline[i], 
                video_timeline[i+1]
            )
            video_timeline[i]["transition_out"] = transition
        
        return {
            "chunks": consolidated_chunks,
            "video_timeline": video_timeline,
            "total_duration": sum(chunk["duration"] for chunk in consolidated_chunks),
            "chunk_count": len(consolidated_chunks),
            "content_analysis": content_analysis,
            "optimization_suggestions": self.generate_optimization_suggestions(consolidated_chunks)
        }
    
    def get_default_config(self):
        """Конфігурація за замовчуванням"""
        return {
            "max_chunk_duration": 120,     # секунди
            "min_chunk_duration": 15,      # секунди
            "target_concepts_per_chunk": 2,
            "pause_duration": 1.0,         # секунди між чанками
            "transition_duration": 0.5,    # секунди переходу
            "cognitive_load_threshold": 0.7
        }

# === ПРИКЛАД ВИКОРИСТАННЯ ===

def demo_chunking_system():
    """Демонстрація роботи системи чанкінгу"""
    
    sample_lesson = """
    # Вступ до Python функцій
    
    Привіт! Сьогодні ми вивчимо функції в Python. 
    Функція - це блок коду, який виконує певну задачу.
    
    ## Визначення функції
    
    Щоб створити функцію, використовуємо ключове слово 'def':
    
    def say_hello():
        print("Привіт!")
    
    ## Виклик функції
    
    Щоб використати функцію, просто напишіть її ім'я з дужками:
    
    say_hello()  # Виведе: Привіт!
    
    ## Функції з параметрами
    
    Функції можуть приймати дані (параметри):
    
    def greet(name):
        print(f"Привіт, {name}!")
    
    greet("Анна")  # Виведе: Привіт, Анна!
    """
    
    # Ініціалізація системи
    chunker = VideoLessonChunker()
    
    # Метадані уроку
    metadata = {
        "audience_level": "beginner",
        "language": "ukrainian",
        "topic": "python_functions",
        "estimated_duration": 600  # 10 хвилин
    }
    
    # Обробка контенту
    result = chunker.process_lesson_content(sample_lesson, metadata)
    
    # Виведення результатів
    print("🎬 РЕЗУЛЬТАТ ЧАНКІНГУ")
    print("=" * 50)
    print(f"📊 Загальна кількість чанків: {result['chunk_count']}")
    print(f"⏱️ Загальна тривалість: {result['total_duration']:.1f} сек")
    
    for i, chunk in enumerate(result['chunks']):
        print(f"\n📝 ЧАНК {i+1}:")
        print(f"   Тип: {chunk['type']}")
        print(f"   Тривалість: {chunk['duration']:.1f} сек")
        print(f"   Когнітивне навантаження: {chunk['cognitive_load']['category']}")
        print(f"   Контент: {chunk['content'][:100]}...")

if __name__ == "__main__":
    print("🎬 Система чанкінгу для відео-уроків")
    print("Демонстрація архітектури та можливостей")
    # demo_chunking_system()
```

---

## 🎯 ВИСНОВКИ

### Переваги системи чанкінгу:

1. **✅ Оптимізація сприйняття** - контент розбитий на зручні для засвоєння частини
2. **✅ Адаптивність** - підлаштування під аудиторію та мову
3. **✅ Інтелектуальність** - врахування когнітивного навантаження
4. **✅ Відео-синхронізація** - тайм-лайн оптимізований для відео
5. **✅ Динамічна оптимізація** - покращення в реальному часі

### Застосування в AI Video Generator:

- **Автоматичне створення** структури уроку
- **Оптимізація тривалості** відео сегментів  
- **Інтелектуальні переходи** між темами
- **Адаптація під користувача** (рівень, мова)
- **Когнітивно-оптимізовані** навчальні матеріали

**📋 Ця система забезпечує створення високоякісних, структурованих відео-уроків з оптимальним навчальним досвідом!**
