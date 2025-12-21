import docx
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

# Создаём документ Word
doc = Document()

# Настройки ГОСТ
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(14)

# Титульный лист
title = doc.add_heading('ТЕХНИЧЕСКАЯ ДОКУМЕНТАЦИЯ', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_heading('Проект: Шеф-бот для Telegram', 1)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()  # Пустая строка

# Читаем RST файлы
def add_rst_file(filename, heading_level):
    if os.path.exists(filename):
        doc.add_heading(os.path.basename(filename), heading_level)
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                # Упрощаем разметку RST
                line = line.replace('=', '').replace('`', '').replace('.. ', '')
                if line.strip():
                    doc.add_paragraph(line.strip())

# Добавляем разделы
add_rst_file('source/tech_desc/index.rst', 1)
doc.add_page_break()
add_rst_file('source/dev_guide/index.rst', 1)
doc.add_page_break()
add_rst_file('source/user_guide/index.rst', 1)

# Сохраняем
doc.save('Документация_Word.docx')
print("Документ создан: Документация_Word.docx")
