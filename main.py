import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker")
        self.books = [] # Список для хранения книг в памяти

        # --- Блок 1: Поля ввода ---
        frame_inputs = ttk.LabelFrame(root, text="Добавить книгу")
        frame_inputs.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        ttk.Label(frame_inputs, text="Название:").grid(row=0, column=0, padx=5, pady=2, sticky="e")
        self.title_entry = ttk.Entry(frame_inputs, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(frame_inputs, text="Автор:").grid(row=1, column=0, padx=5, pady=2, sticky="e")
        self.author_entry = ttk.Entry(frame_inputs, width=30)
        self.author_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(frame_inputs, text="Жанр:").grid(row=2, column=0, padx=5, pady=2, sticky="e")
        self.genre_entry = ttk.Entry(frame_inputs, width=30)
        self.genre_entry.grid(row=2, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(frame_inputs, text="Страниц:").grid(row=3, column=0, padx=5, pady=2, sticky="e")
        self.pages_entry = ttk.Entry(frame_inputs, width=10)
        self.pages_entry.grid(row=3, column=1, padx=5, pady=2, sticky="w")

        # Кнопка добавления книги
        ttk.Button(frame_inputs, text="Добавить книгу", command=self.add_book).grid(row=4, columnspan=2, pady=10)

        # --- Блок 2: Таблица для отображения ---
        self.tree = ttk.Treeview(root, columns=(1,2,3), show='headings', height=15)
        self.tree.grid(row=1, column=0, columnspan=2, padx=10)
        
        self.tree.heading(1, text="Название")
        self.tree.heading(2, text="Автор")
        self.tree.heading(3, text="Жанр")
        
        self.tree.column(1, anchor='w', width=250)
        self.tree.column(2, anchor='w', width=150)
        self.tree.column(3, anchor='w', width=150)

        # --- Блок 3: Фильтрация ---
        frame_filter = ttk.LabelFrame(root, text="Фильтр")
        frame_filter.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")

        ttk.Label(frame_filter, text="Жанр:").grid(row=0, column=0, padx=(5,0), pady=2)
        self.genre_filter = ttk.Entry(frame_filter)
        self.genre_filter.grid(row=0, column=1, padx=(0,5), pady=2)

        ttk.Label(frame_filter, text="Страниц >").grid(row=1, column=0, padx=(5,0), pady=(2,8))
        self.pages_filter = ttk.Entry(frame_filter)
        self.pages_filter.grid(row=1, column=1, padx=(0,5), pady=(2,8))

        ttk.Button(frame_filter, text="Применить фильтр", command=self.apply_filter).grid(rowspan=2)

        # --- Блок 4: Кнопки сохранения/загрузки ---
        frame_io = ttk.Frame(root)
        frame_io.grid(row=2, column=1)
        
        ttk.Button(frame_io, text="Сохранить в JSON", command=self.save_to_json).pack(pady=(10, 2))
        ttk.Button(frame_io, text="Загрузить из JSON", command=self.load_from_json).pack(pady=(2, 10))

    # --- Логика добавления книги ---
    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_entry.get().strip()
        pages_raw = self.pages_entry.get().strip()

         # Валидация
         if not title or not author or not genre or not pages_raw:
             messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
             return

         if not pages_raw.isdigit():
             messagebox.showerror("Ошибка", "Количество страниц должно быть числом!")
             return

         pages = int(pages_raw)
         book_data = (title, author, genre)
         
         # Добавление в таблицу и в список в памяти
         self.tree.insert("", tk.END, values=(title[:47] + '...' if len(title) > 50 else title,
                                              author[:47] + '...' if len(author) > 50 else author,
                                              genre[:47] + '...' if len(genre) > 50 else genre))
         
         self.books.append({"title": title, "author": author, "genre": genre, "pages": pages})
         
         # Очистка полей
         self.title_entry.delete(0, tk.END)
         self.author_entry.delete(0, tk.END)
         self.genre_entry.delete(0, tk.END)
         self.pages_entry.delete(0, tk.END)

    # --- Логика фильтрации ---
    def apply_filter(self):
         genre_query = self.genre_filter.get().strip().lower()
         pages_query_raw = self.pages_filter.get().strip()
         
         try:
             min_pages = int(pages_query_raw) if pages_query_raw else -1 # -1 значит "не фильтровать"
         except ValueError:
             messagebox.showerror("Ошибка", "В фильтре страниц должно быть число!")
             return

         for child in self.tree.get_children():
             values = self.tree.item(child)['values']
             title_db = next((b for b in self.books if b['title'] == values[0]), None) # Поиск полной записи

             if title_db is None:
                 continue

             match_genre = (genre_query == "") or (genre_query in title_db['genre'].lower())
             match_pages = (min_pages == -1) or (title_db['pages'] >= min_pages)

             if match_genre and match_pages:
                 self.tree.item(child , tags='') # Показать строку (убрать теги скрытия)
             else:
                 self.tree.item(child , tags='hidden') # Скрыть строку

         self.tree.tag_configure('hidden', elide=True) # Настройка тега для скрытия

    # --- Логика сохранения в JSON ---
    def save_to_json(self):
         if not self.books:
             messagebox.showinfo("Инфо", "Нет книг для сохранения.")
             return

         try:
             with open('books.json', 'w', encoding='utf-8') as f:
                 json.dump(self.books, f, ensure_ascii=False, indent=4)
             messagebox.showinfo("Успех", "Данные сохранены в books.json")
         except Exception as e:
             messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")

    # --- Логика загрузки из JSON ---
    def load_from_json(self):
         try:
             if not os.path.exists('books.json'):
                 messagebox.showinfo("Инфо", "Файл books.json не найден.")
                 return

             with open('books.json', 'r', encoding='utf-8') as f:
                 self.books = json.load(f)

             # Очистка текущей таблицы перед загрузкой
             for item in self.tree.get_children():
                 self.tree.delete(item)
                 
             # Заполнение таблицы из загруженных данных
             for book in self.books:
                 self.tree.insert("", tk.END,
                     values=(book['title'][:47] + '...' if len(book['title']) > 50 else book['title'],
                             book['author'][:47] + '...' if len(book['author']) > 50 else book['author'],
                             book['genre'][:47] + '...' if len(book['genre']) > 50 else book['genre']))
             
             messagebox.showinfo("Успех", "Данные загружены из books.json")
             
         except json.JSONDecodeError:
             messagebox.showerror("Ошибка", "Файл books.json повреждён или имеет неверный формат.")
         except Exception as e:
             messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()