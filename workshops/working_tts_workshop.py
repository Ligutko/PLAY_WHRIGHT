"""
🎤 ПРАЦЮЮЧИЙ TTS WORKSHOP - БЕЗ ПРОБЛЕМ!
Використовує тільки стабільні TTS провайдери
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pygame
import tempfile
import os
import threading
from datetime import datetime

class WorkingTTSWorkshop:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎤 ПРАЦЮЮЧИЙ TTS WORKSHOP")
        self.root.geometry("800x600")
        self.root.configure(bg='#1e1e1e')
        
        self.setup_ui()
        self.log("🎤 ПРАЦЮЮЧИЙ TTS WORKSHOP запущено!")
        self.log("✅ Тільки стабільні TTS провайдери")
        
    def setup_ui(self):
        # Стиль
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#1e1e1e', foreground='white')
        style.configure('TButton', background='#333', foreground='white')
        
        # Заголовок
        title = tk.Label(self.root, text="🎤 ПРАЦЮЮЧИЙ TTS WORKSHOP", 
                        font=('Arial', 18, 'bold'), bg='#1e1e1e', fg='#4CAF50')
        title.pack(pady=10)
        
        # Модель
        model_frame = tk.Frame(self.root, bg='#1e1e1e')
        model_frame.pack(pady=10)
        
        tk.Label(model_frame, text="🤖 TTS Провайдер:", 
                font=('Arial', 12), bg='#1e1e1e', fg='white').pack(side=tk.LEFT)
        
        self.model_var = tk.StringVar(value="Google TTS")
        model_combo = ttk.Combobox(model_frame, textvariable=self.model_var, 
                                  values=["Google TTS", "Pyttsx3 (Локальний)", "Espeak (Швидкий)"])
        model_combo.pack(side=tk.LEFT, padx=10)
        
        # Мова
        lang_frame = tk.Frame(self.root, bg='#1e1e1e')
        lang_frame.pack(pady=5)
        
        tk.Label(lang_frame, text="🌍 Мова:", 
                font=('Arial', 12), bg='#1e1e1e', fg='white').pack(side=tk.LEFT)
        
        self.lang_var = tk.StringVar(value="uk")
        lang_combo = ttk.Combobox(lang_frame, textvariable=self.lang_var, 
                                 values=["uk", "en", "ru", "de", "fr", "es"])
        lang_combo.pack(side=tk.LEFT, padx=10)
        
        # Швидкість
        speed_frame = tk.Frame(self.root, bg='#1e1e1e')
        speed_frame.pack(pady=5)
        
        tk.Label(speed_frame, text="⚡ Швидкість:", 
                font=('Arial', 12), bg='#1e1e1e', fg='white').pack(side=tk.LEFT)
        
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = tk.Scale(speed_frame, from_=0.5, to=2.0, resolution=0.1,
                              orient=tk.HORIZONTAL, variable=self.speed_var,
                              bg='#333', fg='white', highlightthickness=0)
        speed_scale.pack(side=tk.LEFT, padx=10)
        
        # Текст
        text_frame = tk.Frame(self.root, bg='#1e1e1e')
        text_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(text_frame, text="📝 Текст для синтезу:", 
                font=('Arial', 12), bg='#1e1e1e', fg='white').pack(anchor=tk.W)
        
        self.text_widget = tk.Text(text_frame, height=8, font=('Arial', 11),
                                  bg='#333', fg='white', insertbackground='white')
        self.text_widget.pack(fill=tk.BOTH, expand=True, pady=5)
        self.text_widget.insert(tk.END, "Привіт! Це тест працюючого TTS синтезу. Hello! This is a working TTS test.")
        
        # Кнопки
        btn_frame = tk.Frame(self.root, bg='#1e1e1e')
        btn_frame.pack(pady=10)
        
        self.synth_btn = tk.Button(btn_frame, text="🎤 СИНТЕЗУВАТИ", 
                                  command=self.synthesize_speech,
                                  bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'),
                                  width=15, height=2)
        self.synth_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = tk.Button(btn_frame, text="💾 ЗБЕРЕГТИ", 
                                 command=self.save_audio,
                                 bg='#2196F3', fg='white', font=('Arial', 12),
                                 width=12, height=2)
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        # Логи
        log_frame = tk.Frame(self.root, bg='#1e1e1e')
        log_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(log_frame, text="📋 Логи:", 
                font=('Arial', 12), bg='#1e1e1e', fg='white').pack(anchor=tk.W)
        
        self.log_widget = tk.Text(log_frame, height=6, font=('Arial', 9),
                                 bg='#222', fg='#4CAF50', insertbackground='white')
        self.log_widget.pack(fill=tk.X, pady=5)
        
        self.current_audio_file = None
        
    def log(self, message):
        """Додає повідомлення в лог"""
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        self.log_widget.insert(tk.END, f"{timestamp} {message}\n")
        self.log_widget.see(tk.END)
        self.root.update()
        
    def synthesize_speech(self):
        """Синтезує мовлення"""
        text = self.text_widget.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Попередження", "Введіть текст для синтезу!")
            return
            
        self.synth_btn.config(state='disabled', text="⏳ СИНТЕЗ...")
        
        def synthesis_thread():
            try:
                self.log("🚀 Початок синтезу...")
                self.log(f"📋 Провайдер: {self.model_var.get()}")
                self.log(f"🌍 Мова: {self.lang_var.get()}")
                self.log(f"📝 Текст: {text[:50]}...")
                
                # Створюємо тимчасовий файл
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                    self.current_audio_file = tmp.name
                
                # Вибираємо провайдер
                if self.model_var.get() == "Google TTS":
                    self.synthesize_gtts(text)
                elif self.model_var.get() == "Pyttsx3 (Локальний)":
                    self.synthesize_pyttsx3(text)
                else:  # Espeak
                    self.synthesize_espeak(text)
                
                self.log("✅ Синтез завершено!")
                self.play_audio()
                
            except Exception as e:
                self.log(f"❌ Помилка синтезу: {e}")
                messagebox.showerror("Помилка", f"Помилка синтезу: {e}")
            finally:
                self.synth_btn.config(state='normal', text="🎤 СИНТЕЗУВАТИ")
        
        threading.Thread(target=synthesis_thread, daemon=True).start()
        
    def synthesize_gtts(self, text):
        """Google TTS синтез"""
        try:
            from gtts import gTTS
            
            # Конвертуємо .wav в .mp3 для gTTS
            mp3_file = self.current_audio_file.replace('.wav', '.mp3')
            
            tts = gTTS(text=text, lang=self.lang_var.get(), slow=(self.speed_var.get() < 1.0))
            tts.save(mp3_file)
            
            # Конвертуємо в wav для pygame
            self.convert_to_wav(mp3_file, self.current_audio_file)
            os.unlink(mp3_file)
            
        except ImportError:
            self.log("❌ gTTS не встановлено! Встановіть: pip install gtts")
            raise Exception("gTTS не встановлено")
        except Exception as e:
            raise Exception(f"Помилка Google TTS: {e}")
            
    def synthesize_pyttsx3(self, text):
        """Pyttsx3 синтез"""
        try:
            import pyttsx3
            
            engine = pyttsx3.init()
            
            # Налаштування швидкості
            rate = engine.getProperty('rate')
            engine.setProperty('rate', int(rate * self.speed_var.get()))
            
            # Збереження
            engine.save_to_file(text, self.current_audio_file)
            engine.runAndWait()
            
        except ImportError:
            self.log("❌ pyttsx3 не встановлено! Встановіть: pip install pyttsx3")
            raise Exception("pyttsx3 не встановлено")
        except Exception as e:
            raise Exception(f"Помилка Pyttsx3: {e}")
            
    def synthesize_espeak(self, text):
        """Espeak синтез"""
        try:
            import subprocess
            
            # Команда espeak
            cmd = [
                'espeak', 
                '-v', self.lang_var.get(),
                '-s', str(int(150 * self.speed_var.get())),
                '-w', self.current_audio_file,
                text
            ]
            
            subprocess.run(cmd, check=True)
            
        except FileNotFoundError:
            self.log("❌ espeak не встановлено! Встановіть espeak")
            raise Exception("espeak не встановлено")
        except Exception as e:
            raise Exception(f"Помилка espeak: {e}")
            
    def convert_to_wav(self, input_file, output_file):
        """Конвертує mp3 в wav"""
        try:
            # Спробуємо використати pydub
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(input_file)
            audio.export(output_file, format="wav")
        except ImportError:
            # Якщо pydub немає, просто перейменуємо
            import shutil
            shutil.copy(input_file, output_file)
            
    def play_audio(self):
        """Програє аудіо"""
        if not self.current_audio_file or not os.path.exists(self.current_audio_file):
            self.log("❌ Аудіо файл не знайдено")
            return
            
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(self.current_audio_file)
            pygame.mixer.music.play()
            
            self.log("🔊 Програвання...")
            
            # Чекаємо завершення
            def check_playback():
                if pygame.mixer.music.get_busy():
                    self.root.after(100, check_playback)
                else:
                    self.log("✅ Програвання завершено")
                    
            check_playback()
            
        except Exception as e:
            self.log(f"❌ Помилка програвання: {e}")
            
    def save_audio(self):
        """Зберігає аудіо файл"""
        if not self.current_audio_file or not os.path.exists(self.current_audio_file):
            messagebox.showwarning("Попередження", "Спочатку синтезуйте аудіо!")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("WAV files", "*.wav"), ("MP3 files", "*.mp3"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                import shutil
                shutil.copy(self.current_audio_file, file_path)
                self.log(f"💾 Файл збережено: {file_path}")
                messagebox.showinfo("Успіх", f"Файл збережено: {file_path}")
            except Exception as e:
                self.log(f"❌ Помилка збереження: {e}")
                messagebox.showerror("Помилка", f"Помилка збереження: {e}")
                
    def run(self):
        """Запускає програму"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.log("👋 Програма закрита користувачем")
        finally:
            # Очищаємо тимчасові файли
            if self.current_audio_file and os.path.exists(self.current_audio_file):
                try:
                    os.unlink(self.current_audio_file)
                except:
                    pass

if __name__ == "__main__":
    # Ініціалізуємо pygame
    try:
        pygame.mixer.init()
    except:
        pass
        
    app = WorkingTTSWorkshop()
    app.run()
