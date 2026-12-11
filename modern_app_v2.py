import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog, Menu
import threading
import os
import glob
import wave
import io
import sys
import hashlib
import json
import time
import ctypes
import numpy as np
import platform
import re
import ssl
import requests
from bs4 import BeautifulSoup
import gc
import subprocess
import tempfile
import pyperclip
import shutil
import zipfile
import xml.etree.ElementTree as ET

ssl._create_default_https_context = ssl._create_unverified_context
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*tokenizer.*")

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

# ---------- Тёплая пара тем из макета fair-redesign/index.html (Ярослав, 13.11.26) ----------
# Светлая: --bg #FBF8F2 · --panel #FFFDF8 · --surface #F8F3EA · --surface-2 #F0E9DD
#          --line rgba(33,29,24,.10) · --ink #211D18 · --ink2 #6E665A · --ink3 #9C9386
#          --accent #B4552B · --accent-2 #D98E5F · --ok #4E7A54
# Тёмная:  --bg #131210 · --panel #141311 · --surface #191714 · --surface-2 #211E1A
#          --line rgba(255,255,255,.085) · --ink #F2ECE2 · --ink2 #A69C8D · --ink3 #6D655A
#          --accent #E58B57 · --accent-2 #F0B48B · --ok #7FBF8B
# Тёмная тема СКРЫТА (Ярослав, 13.11.26: «тёмная мне не нравится, её убираю пока»).
# Пары ниже остались — чтобы вернуть, достаточно THEMES_ENABLED = True: переключатель
# в шапке появится снова, тёмные цвета уже прописаны.
THEMES_ENABLED = False
# Все цвета — пары (светлая, тёмная); CTk перекрашивает виджеты сам при смене темы.
COLOR_BG = ("#FBF8F2", "#131210")            # фон окна — бумага / тёмная бумага
COLOR_PANEL = ("#FFFDF8", "#141311")         # панели — --panel
COLOR_CARD = ("#F8F3EA", "#191714")          # карточки — --surface
COLOR_CARD2 = ("#FFFDF8", "#211E1A")         # поля ввода и списки — --panel / --surface-2
COLOR_BORDER = ("#DDD6C9", "#2E2B26")        # разделители и обводки — --line / --line-2
COLOR_ACCENT = ("#B4552B", "#E58B57")        # главные кнопки — --accent
COLOR_ACCENT_HOVER = ("#9C4723", "#F0A577")
COLOR_ACCENT_SOFT = ("#F1E2D6", "#2A211B")   # --accent-soft: мягкое выделение
COLOR_SELECT = ("#F3E4D7", "#2A211B")        # выделенная строка / наведение
COLOR_SEG_ON = ("#B4552B", "#E58B57")        # активный пункт переключателя
COLOR_SEG_ON_HOVER = ("#9C4723", "#F0A577")
COLOR_SEG_ON_TEXT = ("#FFFFFF", "#150F0A")
COLOR_SELECT_TEXT = ("#EBD3C1", "#3B2A1E")   # фон выделения текста — accent-soft
COLOR_HEAD = ("#B4552B", "#E58B57")          # заголовки — --accent
COLOR_TEXT_MAIN = ("#211D18", "#F2ECE2")     # --ink
COLOR_TEXT_SEC = ("#6E665A", "#A69C8D")      # --ink2
COLOR_ON_ACCENT = ("#FFFFFF", "#150F0A")     # текст на акцентной кнопке
COLOR_GREEN = ("#4E7A54", "#7FBF8B")         # --ok
COLOR_GREEN_SOFT = ("#EAF1E8", "#1E2A20")    # подложка статуса «Готово»
COLOR_RED = ("#C4432B", "#E98B6A")           # ошибка — тёплый кирпич
COLOR_FILL_SOFT = ("#F0E9DD", "#211E1A")     # вторичные кнопки — --surface-2
COLOR_SWITCH_OFF = ("#D5CEC0", "#2E2B26")
COLOR_BRAND = ("#B4552B", "#E58B57")         # фирменный акцент — главные CTA
COLOR_BRAND_HOVER = ("#9C4723", "#F0A577")
COLOR_GOLD = ("#9A6A3F", "#B98B5E")          # линейки-разделители
# «Книга по голосам» — спокойная зелень --ok (кнопка режима)
COLOR_BOOK = ("#4E7A54", "#7FBF8B")
COLOR_BOOK_HOVER = ("#3F6547", "#9BD0A5")
COLOR_BOOK_TEXT = ("#FFFFFF", "#150F0A")

# ── Редизайн 2.1 ──────────────────────────────────────────────────────────────
# Плоские панели с «волосяными» линиями вместо карточек с рамками и глянцем.
COLOR_HAIR = ("#E7DFD1", "#2A2723")          # тонкая линия-разделитель
COLOR_INSPECTOR = ("#F7F2E9", "#171614")     # фон инспектора — --surface
COLOR_DOC = ("#FFFDF8", "#141311")           # лист документа — --panel
COLOR_PLAYER = ("#FFFCF6", "#1A1815")        # подложка плеера
COLOR_RAIL = ("#F3EDE3", "#131210")          # рейка иконок
R_SOFT = 10                                   # радиус панелей и строк
R_PILL = 99                                   # радиус «пилюль» и чипов

# ---------- «Книга по голосам»: разбор реплик по персонажам ----------
# Основы глаголов речи: по ним ищем слова автора («— сказал Иван», «Марья ответила»).
BOOK_VERB_STEMS = ("сказа", "говор", "ответ", "спрос", "произн", "воскли", "проговор",
                   "прошеп", "шепн", "крикн", "закрич", "заора", "добав", "замет", "возраз",
                   "пробормо", "буркн", "усмехн", "улыбн", "вздохн", "подум", "повтор",
                   "уточн", "соглас", "переб", "заключ", "сообщ", "объясн", "объяв",
                   "поинтересова", "удиви", "испуга", "засме", "хмыкн", "рявкн", "отозва",
                   "откликн", "процед", "протян", "заяв", "призна", "пожалова", "приказ",
                   "попрос", "предлож", "пробубн", "подхват", "продолж", "законч", "спохват",
                   "переспрос", "промолв", "вставил", "произнес",
                   # добавлено 13.11.26: без этих основ «— Рассмеялась Озма»,
                   # «— Заинтересовался соломенный человек» читались как РЕПЛИКА
                   # (вторая часть диалога), а не как слова автора
                   "рассме", "засмея", "расхохота", "хихикн", "ухмыльн", "улыбн",
                   "заинтересова", "заинтригова", "удиви", "изуми", "порази",
                   "успоко", "утеш", "увери", "обнадёж", "взбодри",
                   "кивн", "пожал", "фыркн", "хмыкну", "взвизгн", "вскрич",
                   "гаркну", "рявкну", "процеди", "отреза", "взволнова",
                   "подтверди", "возмути", "обрадова", "огорчи", "испуга",
                   "предупреди", "позвал", "окликну", "призна", "подума",
                   "заключи", "пропел", "пропела", "протяну", "пробубни")
BOOK_VERB = r"(?:%s)[а-яё]{0,5}" % "|".join(BOOK_VERB_STEMS)
BOOK_VERB_RE = re.compile(BOOK_VERB, re.I)
# «сказал Иван» / «сказала она» — имя или местоимение ПОСЛЕ глагола
BOOK_AFTER_RE = re.compile(r"\b(%s)\s+([А-ЯЁ][а-яё\-]{1,20}|[Оо]н|[Оо]на|[Оо]ни)\b" % BOOK_VERB)
# «Иван сказал» — имя ПЕРЕД глаголом
BOOK_BEFORE_RE = re.compile(r"\b([А-ЯЁ][а-яё\-]{1,20})\s+(%s)\b" % BOOK_VERB)
# «заинтересовался соломенный человек» — в сказках Баума персонаж назван не именем,
# а материалом: по эпитету возвращаем имя, иначе реплика уходит «Неизвестному»
BOOK_EPITHET_RE = re.compile(
    r"\b%s\s+(?:[а-яё]+\s+)?(соломенн\w*|железн\w*|труслив\w*|страшил\w*|дровосек\w*)\b"
    % BOOK_VERB, re.I)
BOOK_EPITHETS = {"соломенн": "Страшила", "страшил": "Страшила",
                 "железн": "Дровосек", "дровосек": "Дровосек", "труслив": "Лев"}
# «дядя Нанди», «тётя Марья»: в сказках обращение + имя = имя персонажа.
# Без этого «сказал дядя Нанди» уходило «Неизвестному» (жалоба 14.11.26).
BOOK_TITLES = ("дядя", "дядюшка", "тётя", "тетя", "тётушка", "тетущка", "дедушка",
               "бабушка", "дед", "баба", "брат", "братец", "сестра", "сестрица",
               "отец", "мать", "мама", "папа", "сын", "дочь", "господин", "госпожа",
               "мистер", "миссис", "мисс", "сэр", "леди", "король", "королева",
               "принц", "принцесса", "доктор", "профессор", "капитан", "майор",
               "полковник", "шериф", "судья", "мастер", "старик", "старуха",
               "старушка", "хозяин", "хозяйка", "слуга", "мальчик", "девочка",
               "пан", "пани", "сеньор", "сеньора", "месье", "мадам", "миледи", "милорд")
BOOK_TITLE = "|".join(BOOK_TITLES)
# «сказал дядя Нанди»: группа 1 — глагол, 2 — титул, 3 — имя
BOOK_AFTER_TITLE_RE = re.compile(
    r"\b(%s)\s+(?:[а-яё]+\s+)?(%s)\s+([А-ЯЁ][а-яё\-]{1,20})\b"
    % (BOOK_VERB, BOOK_TITLE), re.I)
# «дядя Нанди» в любом месте текста — для сбора имён
BOOK_TITLE_NAME_RE = re.compile(r"\b(%s)\s+([А-ЯЁ][а-яё\-]{1,20})\b" % BOOK_TITLE, re.I)
# не имена, хоть и с большой буквы
BOOK_STOP = {"Он", "Она", "Они", "Бог", "Боже", "Господи", "Все", "Всё", "Это", "Так",
             # плейсхолдеры из промпта: модель иногда возвращает их буквально
             # («Имя: (радостный) фраза») — это не персонаж (18.11.26)
             "Имя", "Персонаж", "Герой", "Реплика", "Голос",
             "Тогда", "Потом", "Вдруг", "Но", "И", "А", "Нет", "Да", "Однако", "Впрочем",
             "Конечно", "Может", "Разве", "Неужели", "Хорошо", "Ладно",
             # первые слова реплик, которые нейросеть принимает за имя (14.11.26):
             # «— Надо идти, — сказал дядя Нанди.» → персонаж «Надо»
             "Надо", "Нужно", "Пора", "Скорее", "Быстрее", "Тише", "Стой", "Смотри",
             "Слушай", "Погоди", "Постой", "Осторожно", "Помогите", "Караул", "Бежим",
             "Идём", "Пойдём", "Здесь", "Там", "Тут", "Что", "Как", "Где", "Когда",
             "Почему", "Зачем", "Кто", "Ах", "Ох", "Эх", "Ну", "Вот", "Ура", "Эй",
             "Привет", "Здравствуй", "Спасибо", "Прости", "Простите",
             # падежи и формы вопросительных/указательных слов — их тоже принимают за имя
             "Кого", "Кому", "Кем", "Ком", "Чего", "Чему", "Чем", "Чей", "Чья", "Чьё",
             "Чьи", "Какой", "Какая", "Какое", "Какие", "Каких", "Какому", "Какую",
             "Куда", "Откуда", "Сколько", "Разве", "Неужели", "Ага", "Угу", "Ой", "Ай",
             "Давай", "Давайте", "Пошли", "Хватит", "Довольно", "Полно", "Быстро",
             "Осторожней", "Тише-ка", "Сюда", "Туда", "Отсюда", "Оттуда"}

# ---------- шапка окна в цвет приложения (Windows 11, DWM) ----------
# Полоса со свернуть/развернуть/закрыть рисуется Windows, не customtkinter —
# красим её через DwmSetWindowAttribute: фон как бумага, текст чернильный.
def _dwm_titlebar(widget):
    def ref(h):
        h = h.lstrip("#")
        return int(h[4:6] + h[2:4] + h[0:2], 16)        # COLORREF = 0x00BBGGRR

    def at(pair):
        """Цвет пары (светлая, тёмная) под текущую тему."""
        if not isinstance(pair, (tuple, list)):
            return pair
        try:
            return pair[1] if ctk.get_appearance_mode() == "Dark" else pair[0]
        except Exception:
            return pair[0]

    try:
        widget.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(widget.winfo_id()) or widget.winfo_id()
        dwm = ctypes.windll.dwmapi
        for attr, val in ((34, at(COLOR_BORDER)),   # DWMWA_BORDER_COLOR  — край окна
                          (35, at(COLOR_BG)),       # DWMWA_CAPTION_COLOR — сама полоса
                          (36, at(COLOR_TEXT_MAIN))):  # DWMWA_TEXT_COLOR — надпись
            v = ctypes.c_int32(ref(val))
            dwm.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), attr,
                                      ctypes.byref(v), ctypes.sizeof(v))
    except Exception as e:
        print(f"⚠️ цвет шапки окна: {e}")

# все диалоги (CTkToplevel) получают такую же шапку, что и главное окно
_orig_ctk_tl_init = ctk.CTkToplevel.__init__
def _ctk_tl_init_patched(self, *a, **kw):
    _orig_ctk_tl_init(self, *a, **kw)
    self.after(80, lambda: _dwm_titlebar(self))
ctk.CTkToplevel.__init__ = _ctk_tl_init_patched

COMBO_W = 260
R_PANEL = 4
R_CARD = 3
FALLBACK_CHARS = 6000
MIN_CTX = 2048
VOX_BASE_SPEED = 2.0  # базовое ускорение VoxCPM2 через ресемпл
# Дизайн голоса (10.11.26): насколько строго Vox следует описанию тембра.
# Дефолт движка cfg_value=2.0, inference_timesteps=10 (см. voxcpm/core.py).
# По просьбе Ярослава для дизайна поднимаем: тембр послушнее, генерация чуть дольше.
VOX_DESIGN_CFG = 2.7
VOX_DESIGN_STEPS = 20

# Плейбук формулировок для дизайна голоса (10.11.26). VoxCPM2 понимает описание
# тембра по-английски или по-китайски — Usage Guide: «Chinese and English are both
# supported in the instruction». Поэтому в интерфейсе выбор подписан по-русски,
# а в модель уходит английская формулировка. Язык речи при этом русский: модель
# определяет его по самому тексту, тег языка не нужен.
# Формула из Cookbook ModelBest: основа (пол/возраст/роль) + тембр (тон, текстура)
# + подача (эмоция, темп, сценарий) — и не больше 3–4 признаков сразу
# («adding too many complex voice instructions might spoil the broth»).
VOX_DESIGN_PRESETS = [
    ("Диктор",
     "middle-aged male broadcaster, low-pitched, magnetic, confident, speaking calmly"),
    ("Новостной",
     "adult male news anchor, clear steady voice, neutral tone, moderate pace"),
    ("Мягкая",
     "young woman, soft sweet voice, gentle, slightly smiling, relaxed pace"),
    ("Энергичный",
     "energetic young man, bright voice, speaking fast, excited"),
    ("Старушка",
     "quiet raspy elderly woman, low-pitched voice, grainy texture, slow soft tone"),
    ("С хрипотцой",
     "elderly man, low raspy magnetic voice, slow gravitating storytelling tone"),
    ("Блогер",
     "young woman blogger, bright cheerful voice, lively fast rhythm, smiling"),
    ("Закадр тихий",
     "middle-aged narrator, calm low voice, slow quiet tone, documentary storytelling"),
    ("Строгий",
     "adult man, cold formal tone, flat steady delivery, low pitch, serious"),
    ("Подросток",
     "teenage boy, bright energetic voice, fast uneven rhythm, playful"),
    ("Детский",
     "little girl, soft tender child voice, slow gentle speech"),
    ("Бархатный бас",
     "deep velvet male voice, low pitch, smooth resonance, slow confident pace"),
    ("Деловая",
     "professional business woman, crisp clear voice, confident neutral tone, moderate pace"),
    ("Мечтательница",
     "dreamy young woman, airy soft voice, slightly breathy, slow gentle pace"),
    ("Киногерой",
     "gruff cinematic hero, rugged low male voice, intense serious delivery"),
    ("Дед-сказочник",
     "warm grandfather storyteller, gentle aged male voice, unhurried kind tone"),
    ("Мотиватор",
     "motivational coach, powerful projecting voice, energetic punchy rhythm"),
    ("Медитация",
     "soothing meditation guide, calm low voice, very slow relaxed pace, softly breathy"),
    ("Радио-диджей",
     "upbeat radio DJ, warm medium-pitch voice, lively rhythmic delivery, smiling"),
    ("Шёпот",
     "tense whispering voice, close breathy tone, slow suspenseful pace"),
    ("Аристократка",
     "poised aristocratic woman, refined clear voice, measured elegant delivery"),
    ("Весельчак",
     "cheerful easygoing man, medium voice, jovial relaxed tone, casual tempo"),
    ("ИИ-ассистент",
     "calm AI assistant voice, neutral pitch, even pacing, clean articulate delivery"),
    ("Бабушка",
     "kindly village grandmother, warm aged voice, folksy slow speech"),
    ("Профессор",
     "university professor, authoritative steady voice, clear articulate lecture pacing"),
    ("Комментатор",
     "sports commentator, loud energetic voice, fast excited rhythm"),
    ("Колыбельная",
     "lullaby mother, very soft tender female voice, slow gentle whispery tone"),
    ("Нуар-детектив",
     "noir detective, husky low male voice, dry sardonic delivery, unhurried"),
    ("Эксцентричный",
     "eccentric artist, bright theatrical voice, expressive varied intonation, playful"),
    ("Готика",
     "gothic mysterious narrator, dark low female voice, slow ominous pacing"),
    # ---- звери, говорящие по-человечески (просьба Ярослава, 13.11.26) ----
    ("Кот",
     "feline voice speaking human words, purring low velvety timbre, lazy self-important delivery"),
    ("Пёс",
     "friendly dog voice speaking human words, bright barking edge, eager happy delivery, medium pitch"),
    ("Лев",
     "lion voice speaking human words, deep rumbling roar-tinged timbre, slow regal delivery"),
    ("Медведь",
     "big bear voice speaking human words, deep rumbling low pitch, slow heavy delivery"),
    ("Лиса",
     "sly fox voice speaking human words, light nasal tone, playful teasing delivery, quick rhythm"),
    ("Ворона",
     "crow voice speaking human words, raspy croaking texture, sharp mocking delivery"),
    ("Попугай",
     "parrot voice speaking human words, bright squawky timbre, fast repetitive rhythm"),
    ("Лягушка",
     "frog voice speaking human words, croaky deep gulping tone, comic slow delivery"),
    ("Мышонок",
     "tiny mouse voice speaking human words, very high thin squeaky pitch, fast nervous rhythm"),
    ("Сова",
     "wise owl voice speaking human words, soft hooting low tone, slow measured delivery"),
]


def _gguf_raw_meta(path):
    """Читает метаданные GGUF (KV-секцию заголовка) без ggml: работают любые
    квантизации, в т.ч. те, что llama_cpp не умеет грузить (PTQ1_0 и др.).
    Возвращает dict; {} при ошибке."""
    import struct

    def rs(f):
        n = struct.unpack("<Q", f.read(8))[0]
        return f.read(n).decode("utf-8", "replace")

    FMT = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i",
           6: "<f", 7: "<B", 10: "<Q", 11: "<q", 12: "<d"}

    def rv(f):
        t = struct.unpack("<I", f.read(4))[0]
        if t == 8:
            return rs(f)
        if t == 9:
            at = struct.unpack("<I", f.read(4))[0]
            n = struct.unpack("<Q", f.read(8))[0]
            if at == 8:                          # массив строк: идём по длинам,
                for _ in range(n):               # не сохраняя (vocab ~260k шт.)
                    ln = struct.unpack("<Q", f.read(8))[0]
                    f.seek(ln, 1)
                return None
            fm = FMT.get(at)
            if fm is None:
                raise ValueError("gguf type %d" % at)
            sz = struct.calcsize(fm)
            if n * sz > 4096:                    # большие числа нам не нужны
                f.seek(n * sz, 1)
                return None
            return [struct.unpack(fm, f.read(sz))[0] for _ in range(n)]
        fm = FMT.get(t)
        if fm is None:
            raise ValueError("gguf type %d" % t)
        return struct.unpack(fm, f.read(struct.calcsize(fm)))[0]

    try:
        with open(path, "rb") as f:
            if f.read(4) != b"GGUF":
                return {}
            f.read(4 + 8)                       # версия, число тензоров
            nkv = struct.unpack("<Q", f.read(8))[0]
            out = {}
            for _ in range(nkv):
                k = rs(f)                  # порядок важен: в 3.12 правая часть
                out[k] = rv(f)             # присваивания вычисляется первой
            return out
    except Exception:
        return {}


def _gguf_kv_est(md):
    """Размер KV-кэша контекста: (байт на токен, фиксированных байт).
    Считается по точным размерностям модели (head_count_kv, key/value_length),
    а не на глазок. Слои со скользящим окном (gemma-семейство) с контекстом
    не растут — за них берётся окно × группа слоёв один раз."""
    arch = md.get("general.architecture") or ""

    def g(key, d=0):
        return md.get(arch + "." + key, d)

    try:
        n = int(g("block_count"))
        kvh = int(g("attention.head_count_kv"))
        kl = int(g("attention.key_length"))
        vl = int(g("attention.value_length"))
    except Exception:
        n = kvh = kl = vl = 0
    if not n or not kvh:
        return 131072, 0                        # запас для неизвестных архитектур
    if not kl or not vl:
        heads, emb = int(g("attention.head_count")), int(g("embedding_length"))
        kl = vl = (emb // heads) if heads and emb else 128
    win = int(g("attention.sliding_window"))
    pat = g("attention.sliding_window_pattern", [])
    nswa = 0
    mult = 1
    if win and isinstance(pat, list) and pat:
        run = best = 0
        for x in pat:
            run = run + 1 if x else 0
            best = max(best, run)
        mult = max(2, best)                     # llama.cpp держит окно × группа
        nswa = sum(1 for i in range(n) if i != n - 1 and pat[i % len(pat)])
    per = (n - nswa) * kvh * (kl + vl) * 2      # полные слои: растут с контекстом
    kl2 = int(g("attention.key_length_swa", kl))
    vl2 = int(g("attention.value_length_swa", vl))
    fixed = nswa * win * mult * kvh * (kl2 + vl2) * 2 if nswa else 0
    return per, fixed

# ---------------------------------------------------------------------------
# Эмоции для правки голоса (VoxCPM2 Style Control).
# name -> (инструкция для Vox на английском, фраза для записи образца).
# Официальной схеме тегов эмоций у VoxCPM2 нет: в docs Style Control управляется
# свободным описанием на естественном языке в скобках перед текстом. Значит
# «поддерживается» та эмоция, для которой у нас подобрана внятная инструкция;
# список в интерфейсе строится ровно из этих названий -> выбрать
# нерабочее нельзя.
# ---------------------------------------------------------------------------
def _emo_key(word):
    """Основа названия эмоции: «радостный», «радостно», «радость» -> «радос»."""
    w = re.sub(r"[^а-яёa-z]", "", (word or "").lower().replace("ё", "е"))
    return w[:5] if len(w) >= 5 else w


# ---------------------------------------------------------------------------
# Qwen3-TTS — третий движок озвучки (версия 1.5). Модели лежат в models_qwen\
# рядом с программой: CustomVoice — встроенные голоса, Base — клон по образцу,
# VoiceDesign — голос из текстового описания.
# Base (1.7B) — русско-ударный файн-тюн siriusfreak (Apache-2.0): модель слушает
# знаки ударения U+0301 в тексте («за́мок/замо́к»), голая Qwen-база следовала им
# лишь в 65% случаев. Репозиторий сам содержит speech_tokenizer.
# ---------------------------------------------------------------------------
QWEN_MODELS = {
    "base":   "siriusfreak/qwen3-tts-12hz-1.7b-ru-stress-cf",
    "custom": "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    "design": "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
}
# лёгкий движок: 0.6B — дешевле по GPU, но без режима «Дизайн голоса»
QWEN_MODELS_06 = {
    "base":   "Qwen/Qwen3-TTS-12Hz-0.6B-Base",
    "custom": "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice",
}
QWEN_GB = {"base": 4.5, "custom": 4.5, "design": 4.5}   # примерно, для предупреждения
QWEN_GB_06 = {"base": 2.6, "custom": 2.6}
QWEN_HF_TREE = "https://huggingface.co/api/models/{repo}/tree/main?recursive=true"
QWEN_HF_FILE = "https://huggingface.co/{repo}/resolve/main/{file}"
QWEN_EXT = (".safetensors", ".json", ".model", ".tiktoken", ".txt", ".py")
QWEN_BASE_SPEED = 1.0   # Qwen говорит в естественном темпе — ускорение только с ползунка

# --- Windows: не даём дочерним процессам (воркер nano, triton/ptxas и пр.) мигать
# чёрными консольными окнами. Патч живёт и в воркере: spawn-ребёнок переимпортирует
# этот файл как __mp_main__, поэтому подпись наследуется всем процессам-потомкам.
if sys.platform == "win32":
    try:
        import _winapi as _wa

        _wa_CreateProcess = _wa.CreateProcess

        def _wa_CreateProcess_quiet(applicationName, commandLine, processAttributes,
                                    threadAttributes, bInheritHandles, dwCreationFlags,
                                    newEnvironment, currentDirectory, startupinfo):
            return _wa_CreateProcess(applicationName, commandLine, processAttributes,
                                     threadAttributes, bInheritHandles,
                                     (dwCreationFlags or 0) | 0x08000000,   # CREATE_NO_WINDOW
                                     newEnvironment, currentDirectory, startupinfo)

        _wa.CreateProcess = _wa_CreateProcess_quiet
    except Exception:
        pass
QWEN_LANGS = ["auto", "Russian", "English", "Chinese", "German", "French", "Spanish",
              "Portuguese", "Italian", "Japanese", "Korean"]
# встроенный голос CustomVoice: id модели -> (русское имя, род, описание)
QWEN_SPEAKERS = {
    "Vivian":   ("Вивиан", "женский", "яркий молодой женский, чуть резковатый"),
    "Serena":   ("Серена", "женский", "тёплый мягкий женский"),
    "Uncle_Fu": ("Дядюшка Фу", "мужской", "зрелый мужской, низкий бархатный"),
    "Dylan":    ("Дилан", "мужской", "чистый молодой мужской (Пекин)"),
    "Eric":     ("Эрик", "мужской", "живой мужской с лёгкой хрипотцой (Чэнду)"),
    "Ryan":     ("Райан", "мужской", "динамичный мужской, сильный ритм"),
    "Aiden":    ("Эйдан", "мужской", "солнечный американский мужской"),
    "Ono_Anna": ("Оно-Анна", "женский", "игривый лёгкий женский"),
    "Sohee":    ("Сонхи", "женский", "тёплый выразительный женский"),
}
QWEN_DISPLAY = {disp for _sid, (disp, _g, _d) in QWEN_SPEAKERS.items()}
QWEN_BY_DISPLAY = {disp: (sid, gen, desc) for sid, (disp, gen, desc) in QWEN_SPEAKERS.items()}

# Плейбук перевода описания голоса для Qwen3-TTS (просьба Ярослава, 11.11.26).
# Голос у Qwen проектируется текстовой инструкцией, и примеры `instruct` в
# документации/карточке модели — английские: «support excels in Chinese and
# English», остальные языки принимаются, но управляемость тембра хуже. Русский
# для модели — язык РЕЧИ (его она берёт из текста), поэтому описание тембра
# держим английским, а русские формулировки, уже записанные в паспорта голосов,
# переводим по этому словарю. Неизвестные слова остаются как есть — их видно в
# карточке, поэтому врать про перевод нечем.
# Ключи — нижний регистр и «е» вместо «ё» (вход нормализуем так же).
QWEN_DESIGN_RU2EN = [
    ("с легкой хрипотцой", "with slight rasp"),
    ("легкой хрипотцой", "with slight rasp"),
    ("с хрипотцой", "slightly raspy"),
    ("с придыханием", "breathy"),
    ("с улыбкой", "smiling"),
    ("с акцентом", "with an accent"),
    ("быстрая речь", "fast speech"),
    ("медленная речь", "slow speech"),
    ("быстрый темп", "fast pace"),
    ("медленный темп", "slow pace"),
    ("нейтральный тон", "neutral tone"),
    ("деловой тон", "professional tone"),
    ("спокойный тон", "calm tone"),
    ("говорит быстро", "speaks fast"),
    ("говорит медленно", "speaks slowly"),
    ("низкий бархатный", "low velvety"),
    ("чуть резковатый", "slightly sharp"),
]
# Основа слова без окончания: охватывает падежи («энергичный/энергичная/энергичным»).
QWEN_DESIGN_RU2EN_STEMS = [
    ("дружелюбн", "friendly"), ("выразительн", "expressive"), ("интеллигентн", "refined"),
    ("аристократич", "refined"), ("харизматичн", "magnetic"), ("экспрессивн", "expressive"),
    ("эмоциональн", "emotional"), ("обаятельн", "charming"), ("добродушн", "good-natured"),
    ("таинственн", "mysterious"), ("неуверенн", "hesitant"), ("монотонн", "monotone"),
    ("уверенн", "confident"), ("энергичн", "energetic"), ("динамичн", "dynamic"),
    ("спокойн", "calm"), ("бархатн", "velvety"), ("воздушн", "airy"), ("придых", "breathy"),
    ("резковат", "slightly sharp"), ("дерзковат", "cheeky"), ("мистич", "mysterious"),
    ("комментатор", "commentator"), ("рассказчик", "storyteller"), ("профессор", "professor"),
    # сказочные и звериные роли: голос по описанию персонажа (паспорт «гном» у Ярослава)
    ("чудовищ", "monster"), ("монстр", "monster"), ("дракон", "dragon"), ("тролл", "troll"),
    ("гном", "dwarf"), ("эльф", "elf"), ("скрипуч", "creaky"),
    ("существ", "creature"), ("медвед", "bear"), ("волч", "wolf"), ("лисиц", "fox"),
    ("лягуш", "frog"), ("белк", "squirrel"), ("мышк", "mouse"), ("птиц", "bird"),
    ("звер", "animal"), ("собак", "dog"), ("котя", "kitten"), ("кот", "cat"),
    ("пискляв", "squeaky"), ("писк", "squeaky"), ("коренаст", "sturdy"), ("худощав", "thin"),
    ("маленьк", "small"), ("крошечн", "tiny"), ("мелк", "small"), ("толст", "chubby"),
    ("милок", "cute"), ("милая", "cute"), ("милый", "cute"),
    ("диктор", "announcer"), ("ведущ", "presenter"), ("блогер", "blogger"),
    ("новостн", "news"), ("персонаж", "character"), ("герой", "hero"),
    ("мужчин", "male"), ("женщин", "female"), ("мужск", "male"), ("женск", "female"),
    ("подростк", "teenager"), ("ребенк", "child"), ("детск", "child"), ("мальчик", "boy"),
    ("девочк", "girl"), ("парен", "young man"), ("девушк", "young woman"),
    ("старик", "old man"), ("старух", "old woman"), ("дедушк", "elderly man"),
    ("бабушк", "elderly woman"), ("пожил", "elderly"), ("зрел", "mature"), ("молод", "young"),
    ("глубок", "deep"), ("характерн", "distinctive"), ("узнаваем", "distinctive"),
    ("тепл", "warm"), ("холодн", "cold"), ("мягк", "soft"), ("громк", "loud"),
    ("тих", "quiet"), ("низк", "low"), ("высок", "high-pitched"), ("быстр", "fast"),
    ("медлен", "slow"), ("весел", "cheerful"), ("игрив", "playful"), ("серьезн", "serious"),
    ("строг", "stern"), ("сух", "dry"), ("сочн", "rich"), ("ярк", "bright"),
    ("чист", "clear"), ("легк", "light"), ("сильн", "strong"), ("слаб", "weak"),
    ("густ", "thick"), ("хрипл", "hoarse"), ("сипл", "husky"), ("приглуш", "muted"),
    ("носов", "nasal"), ("устал", "tired"), ("сонн", "sleepy"), ("мрачн", "dark"),
    ("коротк", "short"), ("длинн", "long"), ("улыб", "smiling"), ("хрипот", "rasp"),
    ("акцент", "accent"), ("речь", "speech"), ("темп", "pace"), ("голос", ""),
    ("тембр", ""), ("манер", "manner"), ("возраст", "age"),
]
# Служебные слова: союзы/предлоги выбрасываем, усилительные — в английский аналог.
QWEN_DESIGN_STOP = {"с", "со", "в", "во", "у", "и", "на", "о", "об", "по", "для", "как",
                    "это", "такой", "такая", "очень", "немного", "слегка", "чуть"}

EMOTION_TAB = {
    # --- светлая часть ---
    "радостный": ("very cheerful, joyful, excited tone, almost laughing",
                  "Ура! Наконец-то получилось! Это же здорово, правда?"),
    "весёлый": ("cheerful, upbeat, smiling, energetic tone",
                "Ой, как здорово! Обожаю такие дни, просто праздник какой-то!"),
    "восторженный": ("deeply delighted and amazed, wonder-filled tone",
                     "Невероятно! Это лучшая новость за весь месяц!"),
    "нежный": ("gentle, soft, affectionate and warm tone",
               "Как же я тебя люблю… Ты мой самый родной человек."),
    "заботливый": ("caring, warm, protective tone",
                   "Ты поел? Надень шапку, на улице холодно. И шарф не забудь."),
    # --- тёмная часть ---
    "грустный": ("very sad, sorrowful, quiet tone, on the verge of tears",
                 "Мне так грустно… Всё как будто потухло, и ничего не радует."),
    "печальный": ("melancholic, wistful, slow and quiet tone",
                  "Как же это всё печально… Ничего уже не вернуть."),
    "плачущий": ("crying, tearful, voice breaking with tears",
                 "Ну как же так… Я не могу, я просто плачу от этого."),
    "злой": ("angry, sharp, irritated tone",
             "Сколько можно! Я уже сто раз это повторял!"),
    "гневный": ("furious, forceful tone, almost shouting",
                "Это возмутительно! Так с людьми поступать нельзя!"),
    "испуганный": ("frightened, scared, shaky voice",
                   "Господи… Что это было? Там кто-то есть, я слышала!"),
    "тревожный": ("nervous, anxious, slightly trembling tone",
                  "А вдруг не получится? Мне правда очень неспокойно."),
    # --- деловая и нейтральная часть ---
    "строгий": ("strict, stern, commanding, teacher-like tone",
                "Проверь за собой. Сделай как следует, потом я проверю."),
    "серьёзный": ("serious, firm, businesslike tone",
                  "Давай по делу. Вопрос серьёзный, и решать его будем сейчас."),
    "командный": ("firm commanding tone, decisive and authoritative",
                  "Все остановились и слушают. Работаем по плану, время пошло."),
    "спокойный": ("calm, relaxed, steady tone",
                  "Так. Спокойно. Всё под контролем, всё будет хорошо."),
    "монотонный": ("bored, flat, monotone delivery",
                   "Сегодня обычный день. Утро, работа, вечер. Всё своим чередом."),
    "усталый": ("tired, slow, drained tone",
                "Я выжат полностью… Давай отложим это до завтра."),
    "шёпотом": ("quiet whispering, intimate tone",
                "Тссс… Говорю совсем тихо, чтобы никто случайно не услышал."),
    # --- окраска речи ---
    "удивлённый": ("surprised, astonished, expressive tone",
                   "Не может быть! Это правда ты? Вот так сюрприз!"),
    "саркастичный": ("sarcastic, mocking, ironical tone",
                     "Ну конечно. Гениально. Как же я сразу не догадался."),
    "драматичный": ("dramatic, expressive storytelling tone",
                    "И тогда всё рухнуло… Осталось только ждать, что будет дальше."),
    # синонимы той же окраски — чтобы привычные названия не терялись
    "ироничный": ("sarcastic, mocking, ironical tone",
                  "Отличная работа. Просто идеально. В следующий раз будет лучше."),
    "ласковый": ("affectionate, warm, loving tone",
                 "Иди ко мне, родной. Я согрею тебя, всё уже хорошо."),
    "тоскливый": ("heavy-hearted, longing, mournful tone",
                  "Эх… Так не хватает прошлого вечера, всё как будто не так."),
    "возмущённый": ("indignant, outraged, firm disapproving tone",
                    "Это ни в какие ворота! Так поступать просто недопустимо."),
}

# названия для раскрывающихся списков в панели эмоций
EMOTION_NAMES = list(EMOTION_TAB)


def emotion_marker_rule(names):
    """Просьба к модели разметить текст эмоциями: только те имена, что есть у голоса."""
    return ("РАЗМЕТКА ЭМОЦИЯМИ: перед фразами, которые нужно прочитать с чувством, ставь маркер "
            "в круглых скобках и пробел: (имя_эмоции) текст. "
            "Разрешены ТОЛЬКО эти имена: " + ", ".join(names) + ". "
            "Ставь один-два маркера на абзац и только там, где эмоция уместна по смыслу; "
            "маркер действует до конца предложения. Придумывать другие имена в скобках нельзя.")


# маркеры эмоций в тексте: скобка с именем из справочника (с учётом словоформ).
# Разбивка на чанки использует это правило: предложение с эмоцией не разрывается
# и ЗАВЕРШАЕТ свой чанк (просьба Ярослава, 09.11.26).
_EMOTION_KEYS = frozenset(_emo_key(n) for n in EMOTION_NAMES)
_EMO_IN_TEXT_RE = re.compile(r"\(([^()\n]{1,40})\)")


def has_emotion_marker(s):
    """True, если в тексте есть маркер эмоции вида (радостный) из справочника."""
    return any(_emo_key(m) in _EMOTION_KEYS for m in _EMO_IN_TEXT_RE.findall(s or ""))


# CUDA-колесо torch для дополнения Vox: качаем сами, чтобы видеть проценты
TORCH_CU_WHL_NAME = "torch-2.5.1+cu121-cp312-cp312-win_amd64.whl"
TORCH_CU_WHL_URL = ("https://download.pytorch.org/whl/cu121/"
                    "torch-2.5.1%2Bcu121-cp312-cp312-win_amd64.whl")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Версия 2.1 живёт рядом с 1.11 ────────────────────────────────────────────
# Своё у неё — только состояние: settings.json, библиотека, журнал (DATA_DIR).
# Всё тяжёлое (модели ИИ, голоса, vox, tools, кэш книг) читается из общей папки
# данных 1.11 (BASE_DIR): иначе 2.1 пришлось бы заново качать 6 ГБ моделей.
APP_VERSION = "2.3"
APP_TITLE = "FAIR 2.3"
DATA_DIR_NAME = "FAIR21"     # %LOCALAPPDATA%\FAIR21 — настройки версии 2.1
SHARED_DIR_NAME = "FAIR"     # %LOCALAPPDATA%\FAIR  — модели и инструменты 1.11

FROZEN = bool(getattr(sys, "frozen", False))
DATA_DIR = BASE_DIR
if FROZEN:
    _local = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    BASE_DIR = os.path.join(_local, SHARED_DIR_NAME)    # общие модели/голоса/инструменты
    DATA_DIR = os.path.join(_local, DATA_DIR_NAME)      # свои настройки и библиотека
    try:
        for _sub in ("", "models", "models_llm", "voices"):
            os.makedirs(os.path.join(BASE_DIR, _sub), exist_ok=True)
        for _sub in ("", "library"):
            os.makedirs(os.path.join(DATA_DIR, _sub), exist_ok=True)
    except Exception as _e:
        print(f"⚠️ папка данных: {_e}")

def _flog(msg):
    """Журнал первого запуска — чтобы потом было видно, что и почему не сработало."""
    try:
        with open(os.path.join(DATA_DIR, "fair_log.txt"), "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
    except Exception:
        pass


def _sox_stub_if_needed():
    """Пакет sox при импорте запускает os.popen('sox -h'); в pythonw без валидного
    stderr-хендла DuplicateHandle даёт OSError WinError 50 и рвёт весь импорт
    qwen_tts (проверено живым логом 05.11.26). Бинарного SoX в системе всё равно
    нет, а qwen_tts трогает sox.Transformer() только в конструкторе токенизатора
    v1 — путь синтеза его не дёргает (дымы CustomVoice/VoiceDesign/Clone прошли).
    поэтому при сбое импорта подставляем безобидную заглушку."""
    if "sox" in sys.modules:
        return
    try:
        import sox  # noqa: F401
    except Exception:
        import types
        fake = types.ModuleType("sox")

        class _NoSox:           # конструктор без требований (как у настоящего
            pass                # Transformer); вызовы методов дадут явную ошибку


        fake.Transformer = _NoSox
        fake.SoXController = _NoSox
        sys.modules["sox"] = fake


FONT_FAMILY = "Segoe UI Variable Text" if platform.system() == "Windows" else "San Francisco"
FONT_HEADER = (FONT_FAMILY, 18, "bold")
FONT_SUBHEADER = (FONT_FAMILY, 13, "bold")
FONT_NORMAL = (FONT_FAMILY, 12)
FONT_SMALL = (FONT_FAMILY, 11)
FONT_TINY = (FONT_FAMILY, 10)
# Редизайн 2.1: в документе — засечный шрифт (Literata, если стоит; иначе Georgia),
# в интерфейсе — тот же гротеск, но с «мелкими капителями» для названий разделов.
FONT_READ = ("Georgia", 15)
FONT_DISPLAY = ("Georgia", 26)
FONT_SECTION = (FONT_FAMILY, 9, "bold")

# Масштаб интерфейса (08.12.26, просьба Ярослава): 100 % — текущий, шаг 10 %, максимум 200 %.
# Меняется кнопками на рейке, применяется при старте до создания виджетов (CTk scaling).
UI_SCALE_MIN = 1.0
UI_SCALE_MAX = 2.0
UI_SCALE_STEP = 0.1


def _no_wheel_slider(widget):
    """
    Отвязать ползунок от колеса мыши. CTk сам навешивает <MouseWheel> на
    CTkSlider (ctk_slider.py::_build -> _mouse_scroll_event), поэтому колесо
    над ползунком меняло значение вместо прокрутки списка (просьба Ярослава,
    11.11.26).

    Простой unbind не помогает: CTk навешивает заново/через обёртку, поэтому
    ещё ставим свой bindtag ПЕРЕД виджетом и «съедаем» событие (return break).
    """
    def _block(_e=None):
        return "break"

    for seq in ("<MouseWheel>", "<MouseWheel-Up>", "<MouseWheel-Down>",
                "<Button-4>", "<Button-5>"):
        for target in (getattr(widget, "_canvas", None), widget):
            try:
                if target is not None:
                    target.unbind(seq)
            except Exception:
                pass
    for target in (widget, getattr(widget, "_canvas", None)):
        if target is None:
            continue
        try:
            tag = "NoWheelSlider"
            if tag not in target.bindtags():
                target.bindtags((tag,) + tuple(target.bindtags()))
            for seq in ("<MouseWheel>", "<MouseWheel-Up>", "<MouseWheel-Down>",
                        "<Button-4>", "<Button-5>"):
                target.bind_class(tag, seq, _block)
        except Exception:
            pass


def _style_tk_menu(menu):
    """Системное контекстное меню — в стиле сайта: бумага, чернила, золото."""
    try:
        menu.configure(bg="#fdf6e8", fg="#2b231c", bordercolor="#d8cdb6",
                       activebackground="#e0ac42", activeforeground="#2b231c")
    except Exception:
        pass


def _style_book_menu(menu):
    """Контекстное меню в цветах выпадающих списков (как выбор голоса/автора)."""
    try:
        menu.configure(bg=_mode_color(COLOR_CARD2), fg=_mode_color(COLOR_TEXT_MAIN),
                       activebackground=_mode_color(COLOR_SELECT),
                       activeforeground=_mode_color(COLOR_TEXT_MAIN),
                       bd=0, relief="flat", activeborderwidth=0)
    except Exception:
        pass


def _hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _blend(c1, c2, t):
    r1, g1, b1 = _hex_rgb(c1)
    r2, g2, b2 = _hex_rgb(c2)
    return "#%02x%02x%02x" % (int(r1 + (r2 - r1) * t),
                              int(g1 + (g2 - g1) * t),
                              int(b1 + (b2 - b1) * t))


class Cancelled(Exception):
    pass


class TooLong(Exception):
    pass


try:
    import sounddevice as sd

    SD_AVAILABLE = True
except ImportError:
    SD_AVAILABLE = False

try:
    from num2words import num2words

    NUM2WORDS_AVAILABLE = True
except ImportError:
    NUM2WORDS_AVAILABLE = False

try:
    from pypdf import PdfReader

    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    from docx import Document

    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from piper import PiperVoice
except ImportError:
    print("❌ pip install piper-tts")
    exit(1)

try:
    from llama_cpp import Llama
except ImportError:
    print("❌ pip install llama-cpp-python")
    exit(1)

EN_RU_GLOSSARY = [
    ("ChatGPT", "Чат-джи-пи-ти"), ("GitHub", "Гитхаб"), ("Google", "Гугл"),
    ("YouTube", "Ютуб"), ("Microsoft", "Майкрософт"), ("Apple", "Эпл"),
    ("iPhone", "айфон"), ("Windows", "Виндовс"), ("Python", "Пайтон"),
    ("Discord", "Дискорд"), ("Twitter", "Твиттер"), ("Facebook", "Фейсбук"),
    ("Instagram", "Инстаграм"), ("TikTok", "ТикТок"), ("Steam", "Стим"),
    ("online", "онлайн"), ("offline", "офлайн"),
]

VOX_CANDIDATES = ["openbmb/VoxCPM2"]

# Дополнительные варианты Vox (вкладка «⚙ Настройки Vox»): тот же классический
# движок, другой чекпоинт. Tiny — маленькая русская VoxCPM-0.5B (ALEKAS) со своим
# обученным голосом (16 кГц). Vox EN/中文 — базовая openbmb/VoxCPM-0.5B: только
# английский и китайский, 16 кГц.
VOX_EXTRA_VARIANTS = {
    "tiny": {
        "repo": "ALEKAS/VoxCPM-0.5B-Russian-5600",
        "cache": "models--ALEKAS--VoxCPM-0.5B-Russian-5600",
        "local": "models_vox_tiny",
        "title": "🐣 Vox Tiny",
        "short": " · Vox Tiny",
        "hint": "маленькая русская модель (4 ГБ)",
        "dl": "Скачиваю Vox Tiny, ≈3 ГБ…",
        "done": "Vox Tiny установлен ✅",
    },
    # Базовая VoxCPM-0.5B (openbmb): только английский и китайский, 16 кГц.
    # Отдельный вариант, чтобы не путать с русской сборкой Tiny.
    "voxen": {
        "repo": "openbmb/VoxCPM-0.5B",
        "cache": "models--openbmb--VoxCPM-0.5B",
        "local": "models_vox_en",
        "title": "🌍 Vox EN/中文",
        "short": " · Vox EN/中文",
        "hint": "только английский и китайский (4 ГБ)",
        "dl": "Скачиваю Vox EN/中文, ≈1,6 ГБ…",
        "done": "Vox EN/中文 установлен ✅",
        "sr": 16000,
    },
}
VOX_TINY_SPEED = 16000.0 / 24000.0   # родной поток ALEKAS 16 кГц → эталонные 24 кГц FAIR

# voxcpm ставим ТОЛЬКО с GitHub — на коммит рабочей сборки (2.0.3.post23+gee8161e9e).
# PyPI-релиз 2.0.3 устарел и в приложении НЕ используется (правило Ярослава, 08.11.26).
# Архив без .git — версию для setuptools_scm подсказываем через SETUPTOOLS_SCM_PRETEND_VERSION.
VOXCPM_GIT_COMMIT = "ee8161e9e1b7b082cb5721a3a9980da4204401e6"
VOXCPM_SCM_VERSION = "2.0.3.post23+gee8161e9e"
VOXCPM_PIP_SPEC = "voxcpm @ https://github.com/OpenBMB/VoxCPM/archive/" + VOXCPM_GIT_COMMIT + ".zip"

# --- Vox Turbo: быстрый четвёртый движок (nano-vllm-voxcpm) — те же веса VoxCPM2, но CUDA-графы.
# На Windows flash_attn не собирается через pip — берём готовый wheel cp312/cu121/torch2.5.1.
NANO_PKG_PINS = ["nano-vllm-voxcpm==2.0.5", "triton-windows==3.4.0.post21"]
FLASH_ATTN_WIN_URL = ("https://github.com/Wisdawn/flash-attention-windows/releases/"
                      "download/v2.7.4.post1_py312_cu121_torch251/"
                      "flash_attn-2.7.4.post1-cp312-cp312-win_amd64.whl")

# --- Vox Turbo: быстрый четвёртый движок (nano-vllm-voxcpm) — те же веса VoxCPM2, но CUDA-графы.
# На Windows flash_attn не собирается через pip — берём готовый wheel cp312/cu121/torch2.5.1.
NANO_PKG_PINS = ["nano-vllm-voxcpm==2.0.5", "triton-windows==3.4.0.post21"]
FLASH_ATTN_WIN_URL = ("https://github.com/Wisdawn/flash-attention-windows/releases/"
                      "download/v2.7.4.post1_py312_cu121_torch251/"
                      "flash_attn-2.7.4.post1-cp312-cp312-win_amd64.whl")


DONATE_URL = "https://www.donationalerts.com/r/yaroslav_khmelev"

# варианты оценки: название, пояснение, цена для RU, цена для EN
DONATE_TIERS = [
    ("Спасибо за труд", "Мелочь, а приятно: поддерживаю разработку.", "10 ₽", "$0.10"),
    ("Читать стало легче", "Слушаю то, на что раньше не хватало времени.", "100 ₽", "$1"),
    ("Помогает в работе", "Читаю документы и статьи по делу, а не по ночам.", "500 ₽", "$5"),
    ("На развитие", "Пусть будет ещё больше голосов и движков.", "1000 ₽", "$10"),
]


def _mode_color(color):
    """Цвет из пары (светлый, тёмный) для обычного tk-холста."""
    if isinstance(color, (tuple, list)):
        return color[1] if ctk.get_appearance_mode() == "Dark" else color[0]
    return color


def _apply_dialog_icon(win):
    """Диалог: один и тот же значок FAIR — и в шапке окна, и в панели задач.

    Раньше в шапке ставилась пустая иконка, и Windows подставляла запасной значок Tk —
    он выглядел как «значок из старого приложения».
    """
    try:
        win.update_idletasks()
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.GetParent.restype = ctypes.c_void_p
        user32.GetParent.argtypes = [ctypes.c_void_p]
        user32.SendMessageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                        ctypes.c_void_p, ctypes.c_void_p]
        hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        LR_LOADFROMFILE, IMAGE_ICON, WM_SETICON = 0x0010, 1, 0x0080
        ico = os.path.join(base, "app.ico")
        if os.path.isfile(ico):
            # главное: Tk ставит значок сам и надёжно, WM_SETICON ниже — подстраховка
            try:
                win.iconbitmap(ico)
            except Exception:
                pass
        small = user32.LoadImageW(None, ico, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        big = user32.LoadImageW(None, ico, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
        if small:
            user32.SendMessageW(hwnd, WM_SETICON, 0, ctypes.c_void_p(small))   # шапка окна
        if big:
            user32.SendMessageW(hwnd, WM_SETICON, 1, ctypes.c_void_p(big))     # панель задач
    except Exception:
        pass


def _http_get(url, **kwargs):
    """GET с проверкой сертификата, а при подмене сертификата прокси — без неё.

    Антивирусы и корпоративные прокси подсовывают свой корневой сертификат,
    и requests падает с CERTIFICATE_VERIFY_FAILED — в этом случае повторяем
    без проверки (данные всё равно сверяются по размеру и работают локально).
    """
    kwargs.setdefault("timeout", 60)
    kwargs.setdefault("allow_redirects", True)
    try:
        return requests.get(url, **kwargs)
    except requests.exceptions.SSLError:
        try:
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        except Exception:
            pass
        kwargs["verify"] = False
        return requests.get(url, **kwargs)


def _center_on_parent(win):
    """Поставить окно по центру главного окна программы, не выпуская его за его пределы.
    Размер берётся из уже заданной geometry — окно СРАЗУ появляется по центру,
    без мигания в углу (Ярослав, 05.11: окно сначала мелькало слева)."""
    try:
        g = (win.geometry() or "").strip()
        gm = re.fullmatch(r"(\d+)x(\d+)(?:[+-]\d+[+-]\d+)?", g)
        if gm:
            w, h = int(gm.group(1)), int(gm.group(2))
        else:
            w = max(win.winfo_width(), win.winfo_reqwidth())
            h = max(win.winfo_height(), win.winfo_reqheight())
        root = getattr(win, "master", None)
        if root is None or not root.winfo_exists() or root.winfo_width() < 10:
            return
        rx, ry = root.winfo_x(), root.winfo_y()
        rw, rh = root.winfo_width(), root.winfo_height()
        x = rx + (rw - w) // 2
        y = ry + (rh - h) // 2
        if w <= rw:
            x = max(rx, min(x, rx + rw - w))
        if h <= rh:
            y = max(ry, min(y, ry + rh - h))
        win.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    except Exception:
        pass


def _piper_pretty(name):
    """Имя голоса Piper в виде «EN-Ryan-high»: язык — большими буквами,
    имя — с большой, уровень — как есть (просьба Ярослава 09.12.26)."""
    low = str(name or "").lower()
    if "ljspeech" in low:
        # ljspeech — это диктор Linda Johnson из датасета LJSpeech;
        # «Ljspeech» в списке выглядело ребусом (09.12.26)
        lvl = str(name).split("-")[-1] if "-" in str(name) else "high"
        return f"EN-Linda-{lvl}"
    parts = str(name or "").split("-")
    if len(parts) < 2:
        return str(name or "")
    lang = (parts[0].split("_")[0] or "").upper()
    who = parts[1][:1].upper() + parts[1][1:] if parts[1] else ""
    rest = "-".join(parts[2:]) if len(parts) > 2 else ""
    return "-".join(x for x in (lang, who, rest) if x)


def _voice_pretty(name):
    """Красивое имя голоса для списка: файлы Piper → EN-Ryan-high, остальное как есть."""
    s = str(name or "")
    if re.match(r"^[a-z]{2,3}_[A-Z]{2}-", s):
        return _piper_pretty(s)
    return s


class _VoiceOptionMenu(ctk.CTkOptionMenu):
    """Выпадающий список голосов: показывает «EN-Ryan-high», а get()/set()
    и вся логика приложения работают с именем файла (en_US-ryan-high)."""

    def __init__(self, master, **kwargs):
        self._disp_to_raw = {}
        self._raw_values = []
        super().__init__(master, **kwargs)

    @staticmethod
    def _pretty(value):
        return _voice_pretty(value)

    def configure(self, require_redraw=False, **kwargs):
        if "values" in kwargs:
            raws = list(kwargs.get("values") or [])
            self._raw_values = raws
            self._disp_to_raw = {self._pretty(r): r for r in raws}
            kwargs["values"] = [self._pretty(r) for r in raws]
        super().configure(require_redraw=require_redraw, **kwargs)

    def cget(self, attribute_name):
        if attribute_name == "values":
            return list(self._raw_values)
        return super().cget(attribute_name)

    def _dropdown_callback(self, value):
        raw = self._disp_to_raw.get(value, value)
        self._current_value = raw
        self._text_label.configure(text=self._pretty(raw))
        if self._variable is not None:
            self._variable_callback_blocked = True
            self._variable.set(raw)
            self._variable_callback_blocked = False
        if self._command is not None:
            self._command(raw)

    def set(self, value):
        self._current_value = value
        self._text_label.configure(text=self._pretty(value))
        if self._variable is not None:
            self._variable_callback_blocked = True
            self._variable.set(value)
            self._variable_callback_blocked = False


class DonateDialog(ctk.CTkToplevel):
    """Оценка приложения и переход на страницу донатов."""

    def __init__(self, parent, on_pay):
        super().__init__(parent)
        self.title(_tr("Благодарить"))
        self.geometry("440x430")
        _center_on_parent(self)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.after(0, lambda: _apply_lang(self))
        _apply_dialog_icon(self)                       # сразу, чтобы не мигал системный
        self.after(150, lambda: _apply_dialog_icon(self))
        self.configure(fg_color=COLOR_BG)
        self.on_pay = on_pay
        self._choice = ctk.IntVar(value=2)      # по умолчанию — «Экономит время»

        body = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(body, text="Понравился Free AI Reader?", font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(14, 2))
        ctk.CTkLabel(body, text="Выбери, насколько он тебе помог.", font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC).pack(pady=(0, 12))

        prices = [t[2] if UI_LANG == "ru" else t[3] for t in DONATE_TIERS]
        for i, tier in enumerate(DONATE_TIERS):
            row = ctk.CTkFrame(body, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=4)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkRadioButton(row, text=tier[0], variable=self._choice, value=i,
                               font=FONT_NORMAL).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(row, text=prices[i], font=FONT_SUBHEADER,
                         text_color=COLOR_TEXT_MAIN).grid(row=0, column=1, sticky="e")
            ctk.CTkLabel(row, text=tier[1], font=FONT_TINY,
                         text_color=COLOR_TEXT_SEC, justify="left",
                         wraplength=330).grid(row=1, column=0, columnspan=2,
                                              sticky="w")

        ctk.CTkButton(body, text="Оплатить", height=36, corner_radius=R_PANEL,
                      font=FONT_SUBHEADER, fg_color="#c6763a", hover_color="#a95f2c",
                      text_color="#1f1f1f", command=self._pay).pack(fill="x", padx=16,
                                                                    pady=(14, 4))
        ctk.CTkLabel(body, text="Это добровольная поддержка: приложение остаётся бесплатным.",
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, wraplength=390,
                     justify="center").pack(pady=(0, 14))

        # высота окна по содержимому: длинные подписи уровней выпихивали
        # кнопку «Оплатить» за нижний край окна (09.12.26)
        try:
            self.update_idletasks()
            h = max(430, self.winfo_reqheight() + 4)
            self.geometry(f"460x{min(h, int(self.winfo_screenheight() * 0.9))}")
            _center_on_parent(self)
        except Exception:
            pass

    def _pay(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
        self.on_pay()


class _EmoCombo(ctk.CTkComboBox):
    """Название эмоции: выбор из списка ИЛИ свой текст. CTkComboBox в 6.0 не умеет
    insert/delete — добавляю, чтобы строки эмоций работали как раньше."""

    def insert(self, index, text):
        self._entry.insert(index, text)

    def delete(self, first=0, last="end"):
        self._entry.delete(first, last)


class VoiceRecorderDialog(ctk.CTkToplevel):
    """Запись/выбор образца голоса с сохранением в слот.

    Открывается заново — показывает то, что уже лежит в слоте: файл, длительность
    и текст образца. Переключение слота подгружает его содержимое.
    """

    DEFAULT_TEXT = "Привет! Это образец моего голоса для синтеза речи."
    # фразы для записи эмоции: не общие, а сразу с нужной интонацией
    EMOTION_SAMPLE_TEXT = {_emo_key(n): p for n, (_, p) in EMOTION_TAB.items()}
    # те же фразы по-английски: если нейтральный образец голоса на английском,
    # эмоциональные образцы тоже пишем по-английски — так Vox передаёт эмоцию точнее
    EMOTION_SAMPLE_TEXT_EN = {_emo_key(n): p for n, p in (
        ("радостный", "We actually did it! I still can't believe how happy I am."),
        ("весёлый", "Ha! You really should have seen your own face then."),
        ("восторженный", "This is the most incredible thing I have ever seen!"),
        ("нежный", "Come here, everything is going to be all right."),
        ("заботливый", "Did you eat anything today? Please take care of yourself."),
        ("грустный", "I miss him so much that it actually hurts."),
        ("печальный", "It's over now, and nothing will ever be the same."),
        ("плачущий", "I'm sorry, I just can't stop crying about this."),
        ("тоскливый", "Another grey day, and nothing ever happens here."),
        ("злой", "How could you do this to me? Look at me and answer!"),
        ("гневный", "I am furious, and you deserve every single word."),
        ("возмущённый", "This is absolutely unacceptable, do you understand me?"),
        ("испуганный", "Please don't come any closer, I'm really scared."),
        ("тревожный", "Something is wrong, and I can't stop worrying."),
        ("строгий", "Sit down, stay quiet, and listen to me carefully."),
        ("серьёзный", "We need to talk about this, right now, seriously."),
        ("командный", "Everyone out through the side exit. Move, now!"),
        ("спокойный", "Let's take a breath and sort this out calmly."),
        ("монотонный", "The report is due on monday, the review on tuesday, then lunch."),
        ("усталый", "I'm so tired I can barely keep my eyes open."),
        ("шёпотом", "Keep your voice down, they might be listening to us."),
        ("удивлённый", "Wait, you actually remembered my birthday?"),
        ("саркастичный", "Oh, brilliant. Exactly what we needed more of."),
        ("ироничный", "Well, that went exactly as planned. Not at all."),
        ("ласковый", "Hey you, my favourite person in the entire world."),
        ("драматичный", "And then, in one awful moment, everything was gone."),
    )}
    _EMO_FALLBACK_RU = ("Вот так я говорю, когда во мне слышится эта эмоция. "
                        "Повтори эту фразу своей интонацией.")
    _EMO_FALLBACK_EN = ("This is how my voice sounds when it carries this feeling. "
                        "Say it your own way.")

    @staticmethod
    def _is_english(text):
        """Английский ли текст: примитив, но надёжный — латиницы больше, чем кириллицы."""
        text = text or ""
        cyr = sum(1 for ch in text if "а" <= ch.lower() <= "я" or ch.lower() == "ё")
        lat = sum(1 for ch in text if ch.lower() in "abcdefghijklmnopqrstuvwxyz")
        return lat > cyr and lat >= 3

    def _sample_lang(self):
        """Язык нейтрального образца текущего голоса: по нему подбираем и фразы эмоций."""
        try:
            info = self._cur_info() or {}
        except Exception:
            info = {}
        return "en" if self._is_english(info.get("text")) else "ru"

    @classmethod
    def _emo_sample_text(cls, label, lang="ru"):
        """Фраза для записи эмоции — под подобранную эмоцию, а не общая."""
        table = cls.EMOTION_SAMPLE_TEXT_EN if lang == "en" else cls.EMOTION_SAMPLE_TEXT
        low = (label or "").lower().replace("ё", "е")
        for stem, phrase in table.items():
            if stem in low:
                return phrase
        return cls._EMO_FALLBACK_EN if lang == "en" else cls._EMO_FALLBACK_RU

    @staticmethod
    def _emotion_filename(slot_id, label):
        """Отдельный файл образца эмоции — нейтральный my_voice_<слот>.wav не перезаписываем."""
        slug = re.sub(r"[^\w.-]+", "_", (label or "").strip().lower()).strip("_")[:24] or "emotion"
        return f"my_voice_{slot_id}_{slug}.wav"

    def __init__(self, parent, on_save, slot_id=None, initial_name=None, existing=None,
                 emotion_mode=False, voice_label=None, initial_text=None):
        super().__init__(parent)
        self.emotion_mode = bool(emotion_mode)
        self.voice_label = voice_label or ""
        self._pending_text = (initial_text or "").strip()
        # в режиме эмоции initial_name — это название эмоции, voice_label — имя голоса
        self._emo_hint_label = (initial_name or "") if self.emotion_mode and initial_name else (voice_label or "")
        self.title("Эмоция голоса" if emotion_mode else "Свой голос")
        self._emo_open = False    # раскрыта ли правая колонка эмоций
        self._emo_frame = None
        self._emo_rows = []
        self._emo_need = 0
        self._base_geo = "470x656" if not emotion_mode else "470x612"
        self.geometry(self._base_geo)
        _center_on_parent(self)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.after(0, lambda: _apply_lang(self))
        _apply_dialog_icon(self)                       # сразу, чтобы не мигал системный
        self.after(150, lambda: _apply_dialog_icon(self))
        _p = parent
        while getattr(_p, "master", None) is not None:
            _p = _p.master
        self.app = _p if hasattr(_p, "emotion_synth") else None
        self.configure(fg_color=COLOR_BG)

        self.on_save = on_save
        self.existing = existing or {}
        self.rec_fs = 24000
        self.recording = False
        self.stream = None
        self.frames = []
        self.audio_int16 = None
        self.selected_path = None
        self._loaded_path = None
        self._emo_playing = None      # эмоция, которая сейчас прослушивается (кнопка ▶)
        self.slot_id = str(slot_id) if slot_id is not None else None

        body = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=R_PANEL,
                            border_width=1, border_color=COLOR_BORDER)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0, minsize=470)   # левая часть не сжимается
        self.grid_columnconfigure(1, weight=1)
        body.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self._body = body

        ctk.CTkLabel(body, text=("Эмоция голоса" if self.emotion_mode else "Образец голоса"),
                     font=(FONT_FAMILY, 16, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=18, pady=(16, 2))
        _sub = ("5–15 секунд чистой речи. Образец добавится к голосу."
                if self.emotion_mode and not voice_label else
                (f"5–15 секунд чистой речи. Образец добавится к голосу «{voice_label}»."
                 if self.emotion_mode else
                 "5–15 секунд чистой речи. Образец и текст сохраняются в слоте."))
        ctk.CTkLabel(body, text=_sub, font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                     anchor="w", wraplength=360).pack(fill="x", padx=18, pady=(0, 12))

        ctk.CTkLabel(body, text=("Название эмоции" if self.emotion_mode else "Название голоса"),
                     font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                     anchor="w").pack(fill="x", padx=18)
        self.entry_name = ctk.CTkEntry(body, height=32, corner_radius=3, font=FONT_NORMAL,
                                       placeholder_text=("Например: радостный" if self.emotion_mode
                                                         else "Например: Мой голос"),
                                       fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                                       text_color=COLOR_TEXT_MAIN)
        self.entry_name.pack(fill="x", padx=18, pady=(4, 10))
        try:
            self.entry_name._entry.configure(selectbackground="#e0ac42", selectforeground="#2b231c")
        except Exception:
            pass
        if initial_name:
            self.entry_name.insert(0, initial_name)

        sample_card = ctk.CTkFrame(body, fg_color=COLOR_CARD2, corner_radius=4,
                                   border_width=1, border_color=COLOR_BORDER)
        sample_card.pack(fill="x", padx=18, pady=(0, 10))

        self.lbl_sample = ctk.CTkLabel(sample_card, text="Образец ещё не записан", font=FONT_SMALL,
                                       text_color=COLOR_TEXT_SEC, anchor="w",
                                       wraplength=360)
        self.lbl_sample.pack(fill="x", padx=14, pady=(10, 6))

        row = ctk.CTkFrame(sample_card, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(0, 12))
        row.grid_columnconfigure(0, weight=1)

        self.btn_rec = ctk.CTkButton(row, text="●  Начать запись", command=self.toggle_recording,
                                     height=34, corner_radius=3, font=(FONT_FAMILY, 12, "bold"),
                                     fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                                     text_color=COLOR_ON_ACCENT)
        self.btn_rec.grid(row=0, column=0, sticky="ew")

        self.btn_play_sample = ctk.CTkButton(row, text="▶", width=40, height=34, corner_radius=3,
                                             font=FONT_NORMAL, fg_color=COLOR_FILL_SOFT,
                                             hover_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                                             command=self.play_sample)
        self.btn_play_sample.grid(row=0, column=1, padx=(6, 0))

        # ГРОМКОСТЬ ГОЛОСА: регулятор для всего голоса вместо подписи
        # «Нажмите и говорите 5–15 секунд» (просьба Ярослава, 14.11.26)
        self.gain_slider = None
        self.gain_val_lbl = None
        if not self.emotion_mode:
            gain_row = ctk.CTkFrame(sample_card, fg_color="transparent")
            gain_row.pack(fill="x", padx=14, pady=(2, 0))
            ctk.CTkLabel(gain_row, text=_tr("Громкость голоса"), font=FONT_TINY,
                         text_color=COLOR_TEXT_SEC, anchor="w").pack(side="left")
            self.gain_val_lbl = ctk.CTkLabel(gain_row, text="0",
                                             font=(FONT_FAMILY, 12, "bold"),
                                             text_color=COLOR_TEXT_MAIN)
            self.gain_val_lbl.pack(side="right")
            self.gain_slider = ctk.CTkSlider(sample_card, from_=-5, to=5, number_of_steps=10,
                                             height=16, button_color=COLOR_BRAND,
                                             progress_color=COLOR_BRAND,
                                             command=self._on_gain_change)
            self.gain_slider.pack(fill="x", padx=14, pady=(2, 6))
            _info0 = self._cur_info() or {}
            _g0 = self.app._voice_gain(_info0.get("name")
                                       or (self.entry_name.get() or "").strip())
            self.gain_slider.set(max(-5, min(5, _g0)))
            self._on_gain_change(_g0)
        self.lbl_rec_time = ctk.CTkLabel(sample_card, text="", font=FONT_TINY,
                                         text_color=COLOR_TEXT_SEC)
        self.lbl_rec_time.pack(fill="x", padx=14, pady=(0, 10))

        self.btn_file = ctk.CTkButton(body, text="Выбрать WAV-файл", command=self.choose_file,
                                      height=34, corner_radius=3, font=FONT_NORMAL,
                                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                      text_color=COLOR_TEXT_MAIN)
        self.btn_file.pack(fill="x", padx=18, pady=(0, 12))

        ctk.CTkLabel(body, text="Текст образца — что именно произнесено", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=18)
        self.entry_text = ctk.CTkTextbox(body, height=76, corner_radius=3, font=FONT_NORMAL, wrap="word",
                                         fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                                         text_color=COLOR_TEXT_MAIN)
        self.entry_text.pack(fill="x", padx=18, pady=(4, 14))
        self.entry_text.insert("1.0", self._sample_hint())

        # переключатель Vox/Qwen из окна убран (Ярослав, 05.11): голос сам
        # привяжется к тому движку, под которым открыто окно
        self.engine_toggle = None

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=(0, 10))
        btns.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(btns, text="Сохранить", command=self.save_voice, height=36, corner_radius=3,
                      font=(FONT_FAMILY, 12, "bold"), fg_color=COLOR_ACCENT,
                      hover_color=COLOR_ACCENT_HOVER, text_color=COLOR_ON_ACCENT).grid(row=0, column=0,
                                                                                       sticky="ew", padx=(0, 5))
        ctk.CTkButton(btns, text="Отмена", command=self.destroy, height=36, corner_radius=3,
                      font=FONT_NORMAL, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # «🔁 Передать в Вокс» — низ окна под Qwen: образец, записанный для Qwen,
        # копиируется ещё и в список голосов Вокс (просьба Ярослава, 09.11.26)
        self.btn_to_vox = None
        if (not self.emotion_mode and getattr(self.app, "current_engine", "") == "Qwen"
                and (self._cur_info() or {}).get("path")):
            self.btn_to_vox = ctk.CTkButton(body, text="🔁  " + _tr("Передать в Вокс"),
                                            height=30, corner_radius=3, font=FONT_SMALL,
                                            fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                                            text_color=COLOR_TEXT_MAIN, border_width=1,
                                            border_color=COLOR_BORDER,
                                            command=self._transfer_to_vox)
            self.btn_to_vox.pack(fill="x", padx=18, pady=(0, 8))
            self._base_geo = "470x" + str(int(self._base_geo.split("x")[1]) + 42)
            self.geometry(self._base_geo)

        # «🗑 Удалить голос» — прямо в окне образца (Ярослав, 05.11.26): видно,
        # когда слот уже заполнен и движок Vox/Qwen
        self.btn_del = None
        if (not self.emotion_mode and self.slot_id is not None
                and getattr(self.app, "current_engine", "") in ("Vox", "Qwen")
                and (self._cur_info() or {}).get("path")):
            self.btn_del = ctk.CTkButton(body, text="🗑  " + _tr("Удалить голос"),
                                         height=30, corner_radius=3, font=FONT_SMALL,
                                         fg_color="transparent", hover_color=COLOR_SELECT,
                                         text_color=COLOR_RED, border_width=1,
                                         border_color=COLOR_BORDER,
                                         command=self._delete_from_dialog)
            self.btn_del.pack(fill="x", padx=18, pady=(0, 8))
            self._base_geo = "470x" + str(int(self._base_geo.split("x")[1]) + 42)
            self.geometry(self._base_geo)

        self._build_emotion_column(body)   # доп. опция под «Сохранить»: кнопка + выезжающая колонка

        tb = self.entry_text._textbox
        tb.configure(selectbackground="#e0ac42", selectforeground="#2b231c",
                     inactiveselectbackground="#e0ac42")
        tb.bind("<Button-3>", self._text_menu, add="+")
        for seq in ("<Control-v>", "<Control-V>", "<Control-Shift-v>", "<Control-Shift-V>",
                    "<Shift-Insert>", "<Control-Insert>"):
            tb.bind(seq, self._paste_event, add="+")
        tb.bind("<KeyPress>", self._paste_by_keycode, add="+")
        self._load_slot()
        self.after(120, self._focus_text)
        # Окно под содержимое: при масштабе интерфейса > 100 % фиксированная
        # высота 656 px обрезала нижние кнопки (кнопка «Эмоции» пропадала, 09.12.26)
        try:
            self.update_idletasks()
            w = max(int(self._base_geo.split("x")[0]), int(self.winfo_reqwidth()) + 4)
            h = max(int(self._base_geo.split("x")[1]), int(self.winfo_reqheight()) + 4)
            h = min(h, int(self.winfo_screenheight() * 0.9))
            self._base_geo = f"{w}x{h}"
            self.geometry(self._base_geo)
            _center_on_parent(self)
        except Exception:
            pass

    # ---------- правая колонка эмоций ----------

    def _sample_hint(self):
        """Фраза-подсказка в поле текста: для эмоции — подобранная под эмоцию."""
        if self.emotion_mode:
            return self._pending_text or self._emo_sample_text(self._emo_hint_label,
                                                               lang=self._sample_lang())
        return _tr(self.DEFAULT_TEXT)

    _EMO_COL_W = 470        # сколько добавляем справа при раскрытии колонки
    # что можно выбрать в раскрывающемся списке: каждое имя подбирает свою фразу-образец
    EMO_CHOICES = EMOTION_NAMES  # из справочника EMOTION_TAB

    @staticmethod
    def _emo_btn_text(is_open):
        return "😊  " + _tr("Эмоции") + ("   ▾" if is_open else "   ▸")

    def _build_emotion_column(self, parent):
        """Компактная кнопка под «Сохранить» + правая колонка эмоций."""
        if self.emotion_mode:
            return
        if getattr(self.app, "current_engine", "") == "Qwen":
            # у Qwen эмоции задаёт движок (инструкция/маркеры в тексте) —
            # эмоциональных образцов не нужно (Ярослав, 04.11.26)
            return
        self.btn_emos = ctk.CTkButton(
            parent, text=self._emo_btn_text(False), width=260, height=32, corner_radius=4,
            font=(FONT_FAMILY, 11, "bold"), fg_color=COLOR_BRAND,
            hover_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT,
            command=self._toggle_emotions)
        self.btn_emos.pack(anchor="center", pady=(14, 20))
        self._emo_frame = ctk.CTkFrame(self, width=self._EMO_COL_W, fg_color=COLOR_PANEL,
                                       corner_radius=R_PANEL, border_width=1,
                                       border_color=COLOR_BORDER)
        self._emo_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self._emo_frame, text="😊  " + _tr("Эмоции голоса"),
                     font=(FONT_FAMILY, 15, "bold"), text_color=COLOR_TEXT_MAIN).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 2))
        # ✨ «Записать все эмоции» — вверху справа (просьба Ярослава, 14.11.26):
        # ставит в очередь ВСЕ эмоции из таблицы и синтезирует их подряд
        self.btn_emo_all = ctk.CTkButton(
            self._emo_frame, text="✨ " + _tr("Синтезировать все"), width=158, height=28,
            corner_radius=3, font=FONT_TINY, fg_color=COLOR_BRAND,
            hover_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT,
            border_width=0, command=self._emo_synth_all)
        # ниже подписи «Эмоции голоса»: верх кнопки на 20 px от края, у подписи — 14
        self.btn_emo_all.grid(row=0, column=1, sticky="ne", padx=(8, 12), pady=(34, 0))
        ctk.CTkLabel(self._emo_frame,
                     text=_tr("Маркер в тексте: (радостный) фраза.\n"
                              "Без маркера — нейтральный голос. Запиши или синтезируй."),
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left").grid(
            row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 10))
        # строк может быть до 10 — площадь с прокруткой, чтобы окно оставалось прежней высоты
        self._emo_rows_box = ctk.CTkScrollableFrame(self._emo_frame, fg_color="transparent",
                                                    height=524)
        # columnspan=2: кнопка «Записать все» живёт в col 1, но строки эмоций
        # должны занимать всю ширину панели, иначе они становятся узкими (14.11.26)
        self._emo_rows_box.grid(row=2, column=0, columnspan=2, sticky="nsew",
                                padx=(10, 10), pady=(0, 6))
        self._emo_rows_box.grid_columnconfigure(0, weight=1)
        try:    # меняем ширину окна — линии громкости пересчитываются под кнопку
            self._emo_rows_box.bind(
                "<Configure>",
                lambda e: self.app is not None and self.app._schedule_gain_layout())
        except Exception:
            pass
        self._emo_frame.grid_rowconfigure(2, weight=1)
        self._emo_rows = []
        # сразу ВЕСЬ справочник эмоций: строки не перескакивают при записи,
        # список прокручивается колесом (просьба Ярослава, 15.11.26)
        for i in range(len(self.EMO_CHOICES) + 1):
            self._make_emo_row(i)
        ctk.CTkLabel(self._emo_frame,
                     text=_tr("Запись с микрофона в этот же голос.") + "\n"
                          + _tr("Нейросинтез эмоции из нейтрального образца этого голоса.") + "\n"
                          + _tr("Список эмоций прокручивается; свою впишите в пустую строку внизу."),
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left").grid(
            row=3, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 6))
        self._fill_existing_labels()
        self._rows_visibility()
        try:    # стрелка раскрывающегося списка подсвечивается при наведении, как в окне
            if self.app and hasattr(self.app, "_polish_cursors"):
                self.app._polish_cursors(self)
        except Exception:
            pass

    def _emo_wheel(self, event):
        """
        Колесо мыши над ползунком громкости крутит СПИСОК эмоций, а не
        громкость (просьба Ярослава, 11.11.26). Сам CTkScrollableFrame
        прокручивать отказывается, если под курсором CTkSlider
        (ctk_scrollable_frame.py::_check_if_valid_scroll), поэтому прокручиваем
        сами — ровно так же, как это делает CTk.
        """
        box = self._emo_rows_box
        if box is None:
            return "break"
        try:
            cv = box._parent_canvas
            if getattr(event, "num", 0) in (4, 5):        # linux
                cv.yview_scroll(-1 if event.num == 4 else 1, "units")
            else:
                d = int(getattr(event, "delta", 0) or 0) // 6
                if d:
                    cv.yview("scroll", -d, "units")
        except Exception:
            pass
        return "break"

    def _make_emo_row(self, i):
        """Одна строка эмоций: название + статус + кнопки. Строки создаются по
        мере надобности — список эмоций не ограничен в длине."""
        rowf = ctk.CTkFrame(self._emo_rows_box, fg_color=COLOR_CARD, corner_radius=8)
        rowf.grid(row=i, column=0, sticky="ew", padx=6, pady=(0, 10))
        self._emo_rows_box.grid_rowconfigure(i, weight=0)
        ent = _EmoCombo(
            rowf, values=list(self.EMO_CHOICES), font=FONT_SMALL, height=32,
            corner_radius=3, border_width=1, border_color=COLOR_BORDER,
            fg_color=COLOR_CARD2, button_color=COLOR_BRAND,
            button_hover_color=COLOR_BRAND_HOVER, dropdown_fg_color=COLOR_CARD2,
            dropdown_hover_color=COLOR_SELECT, dropdown_text_color=COLOR_TEXT_MAIN,
            text_color=COLOR_TEXT_MAIN,
            command=lambda val, i=i: self._combo_pick(i))
        try:    # подсказка как у остальных полей окна
            ent._entry.configure(
                placeholder_text=_tr("название эмоции (например: радостный)"))
        except Exception:
            pass
        ent.pack(fill="x", padx=10, pady=(10, 4))
        # CTkComboBox по умолчанию пишет в поле ПЕРВОЕ значение списка («радостный») —
        # из-за этого новые строки выглядели заполненными, а список «переезжал»
        # (нашёл 15.11.26). Строка должна начинаться пустой.
        ent.set("")
        srow = ctk.CTkFrame(rowf, fg_color="transparent")
        srow.pack(fill="x", padx=12)
        stat = ctk.CTkLabel(srow, text="— " + _tr("не задана"), font=FONT_TINY,
                            text_color=COLOR_TEXT_SEC, anchor="w")
        stat.pack(side="left")
        # «▶» у статуса — прослушать записанную эмоцию (просьба Ярослава, 09.11.26):
        # видна только когда эмоция записана — показом управляет refresh_emotion_rows
        play = ctk.CTkButton(srow, text="▶", width=26, height=18, corner_radius=3,
                             font=FONT_TINY, fg_color="transparent",
                             hover_color=COLOR_SELECT, border_width=1,
                             border_color=COLOR_BORDER, text_color=COLOR_TEXT_SEC,
                             command=lambda i=i: self._emo_play(i))
        # 🔊 ползунок громкости эмоции (просьба Ярослава, 11.11.26): 5 шагов влево —
        # тише, середина — как записано, 5 шагов вправо — громче. Берёт остаток строки,
        # то есть ширину кнопки «Синтезировать». Показом и значением заправляет
        # app.refresh_emotion_rows; сама громкость — в прослушке и в озвучке фраз.
        gain = ctk.CTkSlider(srow, from_=-5, to=5, number_of_steps=10, height=14,
                             progress_color=COLOR_BRAND, button_color=COLOR_BRAND,
                             button_hover_color=COLOR_BRAND_HOVER, fg_color=COLOR_BORDER,
                             command=lambda v, i=i: self._emo_gain_set(i, v))
        gain.set(0)
        # значок сбоку: сразу видно, что полоска — это громкость и в какую сторону
        # (кегль в 1.5 раза крупнее подписи строки — просьба Ярослава, 11.11.26)
        gico = ctk.CTkLabel(srow, text="🔊", font=(FONT_FAMILY, 15), width=30,
                            anchor="w", text_color=COLOR_TEXT_SEC)
        # колесо мыши над ползунком НЕ меняет громкость и НЕ рвёт прокрутку
        _no_wheel_slider(gain)
        gain._canvas.bind("<MouseWheel>", self._emo_wheel)
        gain._canvas.bind("<Button-4>", self._emo_wheel)
        gain._canvas.bind("<Button-5>", self._emo_wheel)
        brow = ctk.CTkFrame(rowf, fg_color="transparent")
        brow.pack(fill="x", padx=10, pady=(4, 10))
        brow.grid_columnconfigure(1, weight=1)
        rec = ctk.CTkButton(brow, text="🎙  " + _tr("Записать"), width=104, height=30,
                            corner_radius=3, font=FONT_SMALL,
                            fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                            text_color=COLOR_TEXT_MAIN,
                            command=lambda i=i: self._emo_record(i))
        rec.grid(row=0, column=0, padx=(0, 6))
        syn = ctk.CTkButton(brow, text="✨  " + _tr("Синтезировать"), height=30,
                            corner_radius=3, font=FONT_SMALL,
                            fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                            text_color=COLOR_ON_ACCENT,
                            command=lambda i=i: self._emo_synth(i))
        syn.grid(row=0, column=1, sticky="ew")
        dlt = ctk.CTkButton(brow, text="🗑", width=36, height=30, corner_radius=3,
                            fg_color="transparent", hover_color=COLOR_SELECT,
                            border_width=1, border_color=COLOR_BORDER,
                            text_color=COLOR_TEXT_SEC,
                            command=lambda i=i: self._emo_delete(i))
        dlt.grid(row=0, column=2, padx=(6, 0))
        # имена строкам раздаёт _fill_existing_labels: весь справочник + пустая под свою
        ent.bind("<KeyRelease>", lambda e: (self._rows_visibility(),
                                            self._refresh_emotions()))
        self._emo_rows.append({"frame": rowf, "ent": ent, "stat": stat, "play": play,
                               "gain": gain, "gico": gico,
                               "rec": rec, "syn": syn, "del": dlt, "label": ""})

    def _ensure_rows(self, n):
        """Достроить строк, чтобы их было не меньше n (списка-потолка нет)."""
        while len(self._emo_rows) < n:
            self._make_emo_row(len(self._emo_rows))

    def _fill_existing_labels(self):
        """Строки эмоций: весь справочник сверху вниз (порядок всегда один и тот же),
        затем записанные эмоции не из справочника, затем пустая строка под свою.

        Раньше записанные эмоции поднимались в начало — строки «переезжали» после
        каждой новой записи (жалоба Ярослава 15.11.26)."""
        have = list((self._cur_info().get("samples") or {}).keys())
        names = list(self.EMO_CHOICES)
        names += [n for n in have if n not in names]
        self._ensure_rows(len(names) + 1)
        for row in self._emo_rows:      # иначе в скрытых строках остаются прошлые имена
            row["ent"].delete(0, "end")
            row["label"] = ""
        for i, nm in enumerate(names):
            row = self._emo_rows[i]
            row["ent"].delete(0, "end")
            row["ent"].insert(0, nm)
            row["label"] = nm

    def _rows_visibility(self):
        """Показать все строки справочника (список прокручивается) + пустую под свою.

        Если свою вписали в последнюю пустую — достраивается ещё одна. Прокрутка
        прыгает вниз только когда строка реально добавилась, а не на каждый ввод."""
        if not self._emo_rows:
            self._emo_need = 0
            return
        base = len(self.EMO_CHOICES) + 1
        filled = sum(1 for r in self._emo_rows if (r["ent"].get() or "").strip())
        need = max(base, filled + 1)
        prev = int(getattr(self, "_emo_need", 0) or 0)
        self._ensure_rows(need)
        self._emo_need = need
        for i, r in enumerate(self._emo_rows):
            if i < self._emo_need:
                r["frame"].grid()
            else:
                r["frame"].grid_remove()
        self._update_combo_values()
        try:    # без свежей площади прокрутка не доходит до конца списка
            if self.app and hasattr(self.app, "_emo_scroll_refresh"):
                self.app._emo_scroll_refresh(self._emo_rows)
            if prev and need > prev:
                self._emo_rows_box._parent_canvas.yview_moveto(1.0)
        except Exception:
            pass

    def _visible_rows(self):
        return self._emo_rows[:getattr(self, "_emo_need", 0)]

    def _combo_pick(self, i):
        """Выбрали эмоцию из списка: пересобираем списки и проверяем новую строку."""
        self._rows_visibility()
        self._refresh_emotions()

    def _update_combo_values(self):
        """В раскрывающемся списке каждой строки — весь справочник.

        Раньше «занятые» эмоции прятались, потому что строк было мало и они
        подставлялись по мере ввода. Теперь строки — фиксированный список
        эмоций, прятать нечего (15.11.26)."""
        vals = list(self.EMO_CHOICES)
        for r in self._emo_rows:
            try:
                r["ent"].configure(values=vals)
            except Exception:
                pass

    def _geo_now(self):
        """(ширина, высота) текущего окна — без позиции."""
        m = re.fullmatch(r"(\d+)x(\d+)(?:([+-]\d+)([+-]\d+))?", (self.geometry() or "").strip())
        if m:
            return int(m.group(1)), int(m.group(2))
        bw, bh = self._base_geo.split("x")
        return int(bw), int(bh)

    def _set_width(self, target):
        """Меняем ширину окна, НЕ перескакивая: колонка эмоций выезжает справа,
        а левая часть окна остаётся на месте (просьба Ярослава, 07.11).
        У самого края экрана сдвигаем лишь настолько, чтобы окно влезло."""
        try:
            _w, h = self._geo_now()
            base_w = int(self._base_geo.split("x")[0])
            sw, sh = int(self.winfo_screenwidth()), int(self.winfo_screenheight())
            target = max(int(target), base_w)
            x, y = int(self.winfo_x()), int(self.winfo_y())
            if x + target > sw - 16:
                x = max(12, sw - target - 16)
            # ctk 6.0 после смены DPI держит min=max прежнего размера — снимаем
            # оковы, иначе новая ширина молча отклоняется (проверено 07.11)
            try:
                self.minsize(base_w, h)
                self.maxsize(sw, sh)
            except Exception:
                pass
            self.geometry(f"{target}x{h}+{x}+{y}")
        except Exception:
            pass

    def _toggle_emotions(self):
        """Развернуть/свернуть правую колонку эмоций — окно плавно выезжает вправо."""
        if self._emo_frame is None:
            self._build_emotion_column(self._body)
        base_w = int(self._base_geo.split("x")[0])
        if self._emo_open:
            self._emo_open = False
            self.btn_emos.configure(text=self._emo_btn_text(False))
            self._emo_frame.grid_forget()
            self._set_width(base_w)
        else:
            self._emo_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
            self._emo_open = True
            self.btn_emos.configure(text=self._emo_btn_text(True))
            self._refresh_emotions()
            self._set_width(min(base_w + self._EMO_COL_W,
                                int(self.winfo_screenwidth()) - 40))

    def _refresh_emotions(self):
        if self.app and self._emo_rows and hasattr(self.app, "refresh_emotion_rows"):
            self.app.refresh_emotion_rows(self._visible_rows(), self.slot_id)

    def _on_gain_change(self, v):
        """Ползунок «Громкость голоса»: −5…+5, 1 шаг = 10%; пишем в паспорт голоса."""
        try:
            steps = max(-5, min(5, int(round(float(v)))))
        except Exception:
            steps = 0
        self._gain_steps = steps
        try:
            if self.gain_val_lbl is not None:
                self.gain_val_lbl.configure(
                    text=f"{steps:+d}" if steps else "0",
                    text_color=COLOR_TEXT_MAIN if not steps else COLOR_BRAND)
        except Exception:
            pass
        return steps

    def _cur_info(self):
        """Инфо слота в этом окне: ключи custom_voices — строки, slot_id — число."""
        return (self.existing.get(self.slot_id)
                or self.existing.get(str(self.slot_id)) or {})

    def _transfer_to_vox(self):
        """Копия образца Qwen в список голосов Вокс: новый слот с меткой engine=Vox.
        Файл копируется, а не ссылка: удаление голоса на одном движке не должно
        ломать образец на другом (просьба Ярослава, 09.11.26)."""
        app = self.app
        info = self._cur_info() or {}
        src = (info.get("path") or "").strip()
        if not src or not os.path.exists(src):
            self.lbl_rec_time.configure(text=_tr("У голоса нет образца — сначала запишите его."),
                                        text_color=COLOR_RED)
            return
        try:
            vid = app._first_empty_voice()[0] or app._next_voice_id()
            dst = os.path.join(BASE_DIR, f"my_voice_{vid}_vox.wav")
            shutil.copyfile(src, dst)
        except Exception as e:
            print(f"❌ Передать в Вокс: {e}")
            self.lbl_rec_time.configure(text=_tr("Не удалось скопировать образец") + f": {e}",
                                        text_color=COLOR_RED)
            return
        text = (self.entry_text.get("1.0", "end-1c").strip() or info.get("text")
                or self.DEFAULT_TEXT)
        name = ((self.entry_name.get() or "").strip() or (info.get("name") or "").strip()
                or "Мой голос")
        app._apply_custom_voice(dst, text, str(vid), name, engine="Vox")
        self.lbl_rec_time.configure(
            text=_tr("✅ Образец передан в Вокс — он появился в списке голосов Vox."),
            text_color=COLOR_TEXT_MAIN)

    def _delete_from_dialog(self):
        """Удалить голос прямо из окна «Образец голоса» (Ярослав, 05.11.26).
        Спросит один раз сам _delete_voice — не плодим второе подтверждение."""
        info = self._cur_info() or {}
        nm = info.get("name") or self.entry_name.get() or ""
        try:
            if self.app._delete_voice(vid=self.slot_id, name=nm):
                self.destroy()   # закрыли — удалили; отменил подтверждение — окно живёт
        except Exception:
            pass

    def _emo_has_neutral(self):
        info = self._cur_info()
        return bool(info.get("path")) and os.path.exists(info.get("path") or "")

    def _emo_record(self, idx):
        """Запись эмоции с микрофона — в тот же слот голоса."""
        if not self._emo_has_neutral():
            messagebox.showinfo(_tr("Внимание"),
                                _tr("Сначала запишите нейтральный образец голоса."),
                                parent=self)
            return
        info = self._cur_info()
        row = self._emo_rows[idx]
        pre = (row["ent"].get() or "").strip() or row["label"] or ""
        self._stop_emo_play()      # открылась запись — прежнее прослушивание глушим
        VoiceRecorderDialog(self, self._emotion_saved, self.slot_id, pre or None,
                            self.existing, emotion_mode=True,
                            voice_label=info.get("name") or "",
                            initial_text=self._emo_sample_text(pre, lang=self._sample_lang()))

    def _emotion_saved(self, path, text, slot_id, label):
        """Микрофонная запись эмоции: сначала persist в настройки голоса, потом колонка.
        Без _apply_emotion_voice запись уходила в файл, но в слот не попадала (баг 06.11.26)."""
        if self.app:
            try:
                self.app._apply_emotion_voice(path, text, slot_id, label)
            except Exception:
                pass
            self.existing = self.app.custom_voices
        row = next((r for r in self._emo_rows if (r["ent"].get() or "").strip() == label), None)
        if row is None:      # новой эмоции нет среди строк — берём первую пустую
            row = next((r for r in self._emo_rows if not (r["ent"].get() or "").strip()), None)
        if row is None:      # все строки заняты — достраиваем ещё одну
            self._ensure_rows(len(self._emo_rows) + 1)
            row = self._emo_rows[-1]
        if row is not None:
            row["ent"].delete(0, "end")
            row["ent"].insert(0, label)
        self._rows_visibility()
        self._refresh_emotions()

    def _emo_synth(self, idx):
        row = self._emo_rows[idx]
        label = (row["ent"].get() or "").strip()
        if not label:
            messagebox.showinfo(_tr("Внимание"),
                                _tr("Сначала выберите голос и впишите название эмоции."),
                                parent=self)
            return
        if self.app is None:
            return
        if not self._emo_has_neutral():
            messagebox.showinfo(
                _tr("Внимание"),
                _tr("Нейтральный образец не записан — не из чего синтезировать эмоцию."),
                parent=self)
            return
        self.app.emotion_synth(self.slot_id, label)

    def _emo_synth_all(self):
        """Кнопка «Записать все»: синтезировать все эмоции подряд на движке голоса."""
        if self.app is None:
            return
        if not self._emo_has_neutral():
            messagebox.showinfo(_tr("Внимание"),
                                _tr("Сначала запишите нейтральный образец голоса."), parent=self)
            return
        if getattr(self.app, "current_engine", "") != "Vox":
            messagebox.showinfo(_tr("Внимание"),
                                _tr("Эмоции синтезирует движок Vox — переключитесь на него."),
                                parent=self)
            return
        labels = list(EMOTION_TAB.keys())
        if not messagebox.askyesno(
                _tr("Записать все эмоции"),
                _tr("Синтезировать все эмоции этого голоса?") + f"\n\n{len(labels)} "
                + _tr("эмоций подряд — это займёт время."), parent=self):
            return
        self.app.emo_synth_batch(self.slot_id, labels)

    def _emo_delete(self, idx):
        row = self._emo_rows[idx]
        label = (row["ent"].get() or "").strip()
        if not label or self.app is None:
            return
        if not messagebox.askyesno(_tr("Удалить"),
                                   _tr("Удалить") + f" «{label}»? "
                                   + _tr("Образец эмоции будет стёрт с диска."), parent=self):
            return
        self._stop_emo_play()      # удаляем — глушим её прослушивание
        self.app.delete_emotion(self.slot_id, label)
        self._refresh_emotions()


    # ---------- слоты и образец ----------

    @staticmethod
    def _duration(path):
        try:
            with wave.open(path) as w:
                return w.getnframes() / float(w.getframerate())
        except Exception:
            return 0.0

    @staticmethod
    def _short_name(name, keep=46):
        """Имя файла для подписи: у длинных режем середину, иначе карточка растягивает окно
        и кнопки «▶» / «Отмена» уезжают за его край."""
        name = name or ""
        if len(name) <= keep:
            return name
        stem, ext = os.path.splitext(name)
        if len(ext) > 8:
            ext = ext[:8]
        room = max(12, keep - len(ext) - 1)
        head, tail = (room + 1) // 2, room // 2
        return f"{stem[:head]}…{stem[-tail:]}{ext}"

    def _load_slot(self):
        self._stop_recording()
        self.audio_int16 = None
        self.selected_path = None
        self._loaded_path = None

        info = self.existing.get(self.slot_id) or {}
        path = None if self.emotion_mode else info.get("path")

        if path and os.path.exists(path):
            self._loaded_path = path
            self.lbl_sample.configure(
                text=f"Текущий образец: {self._short_name(os.path.basename(path))} · {self._duration(path):.1f} с",
                text_color=COLOR_TEXT_MAIN)
        elif path:
            self.lbl_sample.configure(
                text=_tr(f"Файл не найден: {self._short_name(os.path.basename(path))}"), text_color=COLOR_RED)
        else:
            self.lbl_sample.configure(text=_tr("Образец ещё не записан"), text_color=COLOR_TEXT_SEC)

        self.entry_text.delete("1.0", "end")
        self.entry_text.insert("1.0", self._sample_hint() if self.emotion_mode
                             else (info.get("text") or _tr(self.DEFAULT_TEXT)))
        self.btn_rec.configure(text=_tr("●  Начать запись"))
        self.lbl_rec_time.configure(text="")

    # ---------- запись ----------

    def toggle_recording(self):
        if not SD_AVAILABLE:
            messagebox.showerror("Микрофон", "Запись недоступна.\nУстановите: pip install sounddevice", parent=self)
            return
        self._stop_sample_play()      # новая запись — прежнее прослушивание ни к чему
        self._stop_emo_play()
        if not self.recording:
            self.frames = []
            try:
                self.stream = sd.InputStream(samplerate=self.rec_fs, channels=1, dtype="int16",
                                             callback=self._audio_callback)
                self.stream.start()
            except Exception as e:
                messagebox.showerror("Микрофон", f"Не удалось открыть микрофон:\n{e}", parent=self)
                return
            self.recording = True
            self.rec_start = time.time()
            self.btn_rec.configure(text=_tr("■  Остановить запись"))
            self._tick()
        else:
            self._stop_recording()
            if self.frames:
                self.audio_int16 = np.concatenate(self.frames)
                self.selected_path = None
                secs = len(self.audio_int16) / self.rec_fs
                self.lbl_sample.configure(text=_tr(f"Записано {secs:.1f} с с микрофона"), text_color=COLOR_GREEN)
                self.lbl_rec_time.configure(text="")
            self.btn_rec.configure(text=_tr("●  Записать заново"))

    def _stop_recording(self):
        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None
        self.recording = False

    def _audio_callback(self, indata, frames_count, t, status):
        self.frames.append(indata.copy())

    def _tick(self):
        if self.recording:
            try:
                self.lbl_rec_time.configure(
                    text=_tr("Идёт запись") + f"… {time.time() - self.rec_start:.1f} " + _tr("с"))
            except Exception:
                pass
            self.after(200, self._tick)

    def choose_file(self):
        path = filedialog.askopenfilename(title="WAV-файл (5–15 секунд чистой речи)",
                                          filetypes=[("WAV files", "*.wav"), ("All files", "*.*")], parent=self)
        if path:
            self.selected_path = path
            self.audio_int16 = None
            self.lbl_sample.configure(
                text=_tr(f"Файл: {self._short_name(os.path.basename(path))} · {self._duration(path):.1f} с"),
                text_color=COLOR_TEXT_MAIN)
            self.lbl_rec_time.configure(text="")

    def play_sample(self):
        """Прослушать образец: запись с микрофона (ещё не сохранена — в памяти)
        или файл. Повторное нажатие ⏹ останавливает (Ярослав, 06.11.26)."""
        if getattr(self, "_sample_playing", False):
            self._stop_sample_play()
            return
        if self.audio_int16 is not None:
            if SD_AVAILABLE:
                threading.Thread(target=self._play_worker,
                                 args=(self.audio_int16, self.rec_fs),
                                 daemon=True).start()
                self._sample_playing = True
                try:
                    self.btn_play_sample.configure(text="⏹")
                except Exception:
                    pass
                return
            # нет sounddevice — пишем временный wav и открываем системный плеер
            try:
                tmp = os.path.join(BASE_DIR, "preview_sample_tmp.wav")
                with wave.open(tmp, "wb") as f:
                    f.setnchannels(1)
                    f.setsampwidth(2)
                    f.setframerate(self.rec_fs)
                    f.writeframes(self.audio_int16.tobytes())
                os.startfile(tmp)
            except Exception as e:
                messagebox.showerror("Звук", str(e), parent=self)
            return
        path = self.selected_path or self._loaded_path
        if not path or not os.path.exists(path):
            messagebox.showinfo("Образец", "Сначала запишите голос или выберите файл.", parent=self)
            return
        try:
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Звук", str(e), parent=self)

    def _play_worker(self, data, fs):
        try:
            sd.play(data, samplerate=fs, blocking=True)
        except Exception:
            pass
        try:
            self.after(0, self._sample_done)
        except Exception:
            pass

    def _sample_done(self):
        self._sample_playing = False
        try:
            if self.winfo_exists():
                self.btn_play_sample.configure(text="▶")
        except Exception:
            pass

    def _stop_sample_play(self):
        if not getattr(self, "_sample_playing", False):
            return
        self._sample_playing = False
        try:
            sd.stop()
        except Exception:
            pass
        self._sample_done()

    # ---------- прослушивание записанной эмоции (просьба Ярослава, 09.11.26) ----------

    def _emo_sample_path(self, label):
        """Путь к записанному образцу эмоции этого слота (или None)."""
        for src in (getattr(self.app, "custom_voices", None), self.existing):
            try:
                info = (src or {}).get(str(self.slot_id)) or {}
            except Exception:
                info = {}
            smp = (info.get("samples") or {}).get(label) or {}
            path = smp.get("path") or ""
            if path and os.path.exists(path):
                return path
        return None

    # ---------- громкость эмоции: ползунок -5..+5 (просьба Ярослава, 11.11.26) ----------

    def _emo_gain_steps(self, label):
        """Шаги громкости эмоции из паспорта голоса: -5 (тише) .. 0 (как записано) .. +5."""
        for src in (getattr(self.app, "custom_voices", None), self.existing):
            try:
                info = (src or {}).get(str(self.slot_id)) or {}
            except Exception:
                info = {}
            try:
                g = int(((info.get("samples") or {}).get(label) or {}).get("gain") or 0)
            except (TypeError, ValueError):
                g = 0
            if g:
                return max(-5, min(5, g))
        return 0

    @staticmethod
    def _apply_gain(data, steps):
        """Громкость как множитель: 1 шаг ползунка = 10%. Без шагов — как есть."""
        if not steps:
            return data
        try:
            f = np.asarray(data, dtype=np.float32) * (1.0 + 0.1 * max(-5, min(5, int(steps))))
            return np.clip(f, -32768.0, 32767.0).astype(np.int16)
        except Exception:
            return data

    def _emo_gain_set(self, idx, val):
        """Куда поставили ползунок: шаг -5..+5 хранится в паспорте эмоции и
        применяется при прослушке и при озвучке фраз с этой эмоцией."""
        row = self._emo_rows[idx]
        label = (row["ent"].get() or "").strip()
        if not label or self.app is None:
            return
        steps = max(-5, min(5, int(round(float(val)))))
        info = getattr(self.app, "custom_voices", {}) or {}
        smp = ((info.get(str(self.slot_id)) or {}).get("samples") or {}).get(label)
        if not isinstance(smp, dict):
            return                       # эмоции ещё нет — ползунка и так нет
        smp["gain"] = steps
        try:
            self.app._emo_gain_mark(row, steps)
        except Exception:
            pass
        try:
            self.app.save_settings()
        except Exception:
            pass
        # озвучка того же текста до перестановки больше не переигрывается из кэша:
        # в файле записана старая громкость
        try:
            self.app._last_audio = None
        except Exception:
            pass
        try:
            self.app.update_status(_tr("🔊 Громкость эмоции")
                                   + f" «{label}»: {'+' if steps > 0 else ''}{steps * 10}%")
        except Exception:
            pass

    def _emo_play_btns(self, playing=""):
        """«⏹» — на кнопке играющей эмоции, «▶» — на остальных."""
        for r in self._emo_rows:
            try:
                r["play"].configure(
                    text="⏹" if playing and (r["ent"].get() or "").strip() == playing
                    else "▶")
            except Exception:
                pass

    def _emo_play(self, idx):
        """«▶» у статуса «записана»: прослушать образец эмоции.
        Повторное нажатие — стоп, как у прослушивания образца."""
        row = self._emo_rows[idx]
        label = (row["ent"].get() or "").strip()
        if not label:
            return
        if self._emo_playing == label:
            self._stop_emo_play()
            return
        path = self._emo_sample_path(label)
        if not path:
            messagebox.showinfo(
                _tr("Внимание"),
                _tr("Образец эмоции не найден — запишите или синтезируйте её заново."),
                parent=self)
            return
        if not SD_AVAILABLE:
            try:
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("Звук", str(e), parent=self)
            return
        self._stop_sample_play()      # звучит что-то одно
        self._stop_emo_play()
        try:
            with wave.open(path) as w:
                fs = w.getframerate() or self.rec_fs
                data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        except Exception as e:
            messagebox.showerror("Звук", str(e), parent=self)
            return
        if len(data) == 0:
            return
        # 🔊 куда поставлен ползунок громкости — так эмоция и звучит
        data = self._apply_gain(data, self._emo_gain_steps(label))
        self._emo_playing = label
        self._emo_play_btns(label)
        threading.Thread(target=self._emo_play_worker, args=(data, fs, label),
                         daemon=True).start()

    def _emo_play_worker(self, data, fs, label):
        try:
            sd.play(data, samplerate=fs, blocking=True)
        except Exception:
            pass
        try:
            self.after(0, lambda: self._emo_done(label))
        except Exception:
            pass

    def _emo_done(self, label):
        """Поток доиграл — вернуть «▶», если всё ещё играет та же эмоция."""
        if self._emo_playing != label:
            return
        self._emo_playing = None
        self._emo_play_btns("")

    def _stop_emo_play(self):
        """Заглушить прослушивание эмоции (если что-то играет)."""
        if self._emo_playing is None:
            return
        self._emo_playing = None
        try:
            sd.stop()
        except Exception:
            pass
        self._emo_play_btns("")

    def destroy(self):
        # закрыть окно — заглушить незавершённое прослушивание записи и эмоции
        try:
            self._stop_sample_play()
        except Exception:
            pass
        try:
            self._stop_emo_play()
        except Exception:
            pass
        super().destroy()

    # ---------- буфер обмена ----------

    def _paste(self):
        try:
            text = pyperclip.paste()
        except Exception:
            text = ""
        if not text:
            return
        try:
            self.entry_text._textbox.delete("sel.first", "sel.last")
        except Exception:
            pass
        self.entry_text._textbox.insert("insert", text)

    def _paste_event(self, event=None):
        self._paste()
        return "break"

    def _paste_by_keycode(self, event):
        """Ctrl+V / Shift+Insert независимо от раскладки (VK_V=86, VK_INSERT=45)."""
        ctrl = bool(event.state & 0x0004)
        shift = bool(event.state & 0x0001)
        if (event.keycode == 86 and ctrl) or (event.keycode == 45 and (ctrl or shift)):
            return self._paste_event(event)
        return None

    def _focus_text(self):
        try:
            self.entry_text.focus_set()
            self.entry_text._textbox.mark_set("insert", "end-1c")
            self.entry_text._textbox.see("end-1c")
        except Exception:
            pass

    def _text_menu(self, event):
        menu = Menu(self, tearoff=0)
        _style_tk_menu(menu)
        menu.add_command(label=_tr("Вставить"), command=self._paste)
        menu.add_command(label=_tr("Выделить всё"),
                         command=lambda: self.entry_text._textbox.tag_add("sel", "1.0", "end-1c"))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    # ---------- сохранение ----------

    def save_voice(self):
        text = self.entry_text.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("Внимание", "Введите текст образца.", parent=self)
            return

        name = (self.entry_name.get() or "").strip()
        if not name:
            messagebox.showwarning("Внимание",
                                   "Введите название эмоции." if self.emotion_mode
                                   else "Введите название голоса.", parent=self)
            return

        if self.selected_path:
            final_path = self.selected_path
        elif self.audio_int16 is not None:
            secs = len(self.audio_int16) / self.rec_fs
            if secs < 2:
                messagebox.showwarning("Внимание", "Запись слишком короткая — нужно 5–15 секунд речи.", parent=self)
                return
            fn = (self._emotion_filename(self.slot_id, name) if self.emotion_mode
                  else f"my_voice_{self.slot_id}.wav")
            final_path = os.path.join(BASE_DIR, fn)
            with wave.open(final_path, "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(self.rec_fs)
                f.writeframes(self.audio_int16.tobytes())
        elif self._loaded_path:
            final_path = self._loaded_path
        else:
            messagebox.showwarning("Внимание", "Запишите голос с микрофона\nили выберите WAV-файл.", parent=self)
            return

        eng = self.engine_toggle.get() if getattr(self, "engine_toggle", None) is not None else None
        if eng is not None:
            self.on_save(final_path, text, self.slot_id, name, eng)
        else:
            self.on_save(final_path, text, self.slot_id, name)
        # громкость голоса из ползунка — в паспорт голоса
        if self.gain_slider is not None:
            try:
                steps = max(-5, min(5, int(round(float(self.gain_slider.get())))))
                info = self.app.custom_voices.get(str(self.slot_id))
                if isinstance(info, dict):
                    if steps:
                        info["gain"] = steps
                    else:
                        info.pop("gain", None)
                else:
                    # встроенный голос (Piper) — громкость в отдельной таблице
                    vname = (self.entry_name.get() or "").strip()
                    if vname:
                        if steps:
                            self.app.voice_gains[vname] = steps
                        else:
                            self.app.voice_gains.pop(vname, None)
                self.app.save_settings()
            except Exception as e:
                print(f"⚠️ Громкость голоса: {e}")
        self.destroy()


class _SubCancelled(Exception):
    """Пользователь отменил выбор дорожки субтитров."""


class PdfArticlesDialog(ctk.CTkToplevel):
    def __init__(self, parent, articles, on_pick, win_title=None, count_text=None):
        super().__init__(parent)
        self.title(win_title or "Статьи в журнале")
        self.geometry("600x540")
        _center_on_parent(self)
        self.transient(parent)
        self.grab_set()
        self.after(0, lambda: _apply_lang(self))
        _apply_dialog_icon(self)                       # сразу, чтобы не мигал системный
        self.after(150, lambda: _apply_dialog_icon(self))
        self.configure(fg_color=COLOR_BG)

        body = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=R_PANEL,
                            border_width=1, border_color=COLOR_BORDER)
        body.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(body, text=count_text or f"Найдено статей: {len(articles)}", font=(FONT_FAMILY, 16, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=18, pady=(16, 2))
        ctk.CTkLabel(body, text="Выберите, что вставить в поле текста", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=18, pady=(0, 10))

        scroll = ctk.CTkScrollableFrame(body, fg_color=COLOR_CARD, corner_radius=4,
                                        border_width=1, border_color=COLOR_BORDER,
                                        scrollbar_button_color=COLOR_BORDER)
        scroll.pack(fill="both", expand=True, padx=18, pady=(0, 16))

        for a in articles:
            ctk.CTkButton(scroll, text=a["title"][:90], anchor="w", height=34, corner_radius=3,
                          fg_color="transparent", hover_color=COLOR_ACCENT_SOFT,
                          text_color=COLOR_TEXT_MAIN, font=FONT_SMALL,
                          command=lambda a=a: (on_pick(a), self.destroy())).pack(fill="x", pady=2)


class SegmentToggle(ctk.CTkFrame):
    """Переключатель из 2+ пунктов: активный — тёмная заливка и белый текст."""

    def __init__(self, master, values, command=None, height=32, btn_width=None,
                 labels=None, **kwargs):
        super().__init__(master, fg_color=COLOR_CARD2, corner_radius=3, border_width=1,
                         border_color=COLOR_BORDER, **kwargs)
        self._values = list(values)
        self._labels = list(labels) if labels else list(values)
        self._command = command
        self._buttons = {}
        self._current = self._values[0] if self._values else None
        self._height = max(20, height - 4)
        for i, val in enumerate(self._values):
            btn = ctk.CTkButton(self, text=self._labels[i], height=self._height, corner_radius=2,
                                font=FONT_TINY, border_width=0,
                                width=140 if btn_width is None else btn_width,
                                fg_color="transparent", hover_color=COLOR_SELECT,
                                text_color=COLOR_TEXT_SEC,
                                command=lambda v=val: self._choose(v))
            btn.grid(row=0, column=i, sticky="nsew", padx=2, pady=2)
            self.grid_columnconfigure(i, weight=1)
            self._buttons[val] = btn
        self._refresh()

    def _choose(self, value):
        if value == self._current:
            return
        self._current = value
        self._refresh()
        if self._command:
            self._command(value)

    def _refresh(self):
        for val, btn in self._buttons.items():
            if val == self._current:
                btn.configure(fg_color=COLOR_SEG_ON, text_color=COLOR_SEG_ON_TEXT,
                              hover_color=COLOR_SEG_ON_HOVER)
            else:
                btn.configure(fg_color="transparent", text_color=COLOR_TEXT_SEC,
                              hover_color=COLOR_SELECT)

    def set(self, value):
        """Принять и полное значение («Vox (GPU)»), и короткое («Vox»)."""
        target = value if value in self._buttons else None
        if target is None:
            head = str(value).split(" ")[0].lower()
            for v in self._values:
                if v.split(" ")[0].lower() == head:
                    target = v
                    break
        if target is not None:
            self._current = target
            self._refresh()

    def get(self):
        return self._current


class PresetDialog(ctk.CTkToplevel):
    """Свой уровень сжатия: название, доля объёма и промпт."""

    def __init__(self, parent, name="", ratio=0.5, prompt="", on_save=None, on_delete=None):
        super().__init__(parent)
        self.on_save = on_save
        self.on_delete = on_delete

        self.title("Свой уровень сжатия")
        self.geometry("480x520")
        _center_on_parent(self)
        self.configure(fg_color=COLOR_BG)
        self.transient(parent)
        self.grab_set()
        self.after(0, lambda: _apply_lang(self))
        _apply_dialog_icon(self)                       # сразу, чтобы не мигал системный
        self.after(150, lambda: _apply_dialog_icon(self))
        self.attributes("-topmost", True)

        ctk.CTkLabel(self, text="Свой уровень сжатия", font=FONT_SUBHEADER,
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=18, pady=(16, 10))

        body = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=6,
                            border_width=1, border_color=COLOR_BORDER)
        body.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        ctk.CTkLabel(body, text="Название в списке", font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                     anchor="w").pack(fill="x", padx=14, pady=(12, 0))
        self.entry_name = ctk.CTkEntry(body, height=30, corner_radius=3, font=FONT_NORMAL,
                                       fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                                       text_color=COLOR_TEXT_MAIN)
        self.entry_name.pack(fill="x", padx=14, pady=(4, 10))
        self.entry_name.insert(0, name)
        try:
            self.entry_name._entry.configure(selectbackground=COLOR_SELECT_TEXT[0],
                                             selectforeground="#2b231c")
        except Exception:
            pass

        ctk.CTkLabel(body, text="Сжатие до, % исходного текста", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=14)
        self.entry_pct = ctk.CTkEntry(body, height=30, corner_radius=3, font=FONT_NORMAL,
                                      fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                                      text_color=COLOR_TEXT_MAIN)
        self.entry_pct.pack(fill="x", padx=14, pady=(4, 10))
        self.entry_pct.insert(0, str(max(5, min(100, int(round(ratio * 100))))))

        ctk.CTkLabel(body, text="Промпт — что сделать с текстом", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=14)
        self.text_prompt = ctk.CTkTextbox(body, height=210, corner_radius=3, font=FONT_SMALL,
                                          wrap="word", fg_color=COLOR_CARD2, border_width=1,
                                          border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN)
        self.text_prompt.pack(fill="both", expand=True, padx=14, pady=(4, 10))
        if prompt:
            self.text_prompt.insert("1.0", prompt)
        try:
            self.text_prompt._textbox.configure(selectbackground=COLOR_SELECT_TEXT[0],
                                                selectforeground="#2b231c")
        except Exception:
            pass

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", padx=14, pady=(0, 12))

        ctk.CTkButton(btns, text="Сохранить", height=32, corner_radius=3, font=FONT_NORMAL,
                      fg_color=COLOR_TEXT_MAIN, hover_color=COLOR_ACCENT_HOVER, text_color=COLOR_ON_ACCENT,
                      command=self._save).pack(side="right", fill="x", expand=True, padx=(6, 0))
        ctk.CTkButton(btns, text="Отмена", height=32, corner_radius=3, font=FONT_NORMAL,
                      fg_color=COLOR_CARD2, hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                      border_width=1, border_color=COLOR_BORDER,
                      command=self.destroy).pack(side="right", fill="x", expand=True, padx=(6, 0))
        if on_delete:
            ctk.CTkButton(btns, text="Удалить", height=32, corner_radius=3, font=FONT_NORMAL,
                          fg_color=COLOR_CARD2, hover_color="#ecd6c8", text_color="#7d3418",
                          border_width=1, border_color=COLOR_BORDER,
                          command=self._delete).pack(side="left", fill="x", expand=True)

    def _save(self):
        name = (self.entry_name.get() or "").strip()
        if not name:
            messagebox.showwarning("Внимание", "Введите название.", parent=self)
            return
        try:
            pct = int(float((self.entry_pct.get() or "").strip().replace("%", "").replace(",", ".")))
        except Exception:
            messagebox.showwarning("Внимание", "Укажите процент числом, например 40.", parent=self)
            return
        if pct < 5 or pct > 100:
            messagebox.showwarning("Внимание", "Процент должен быть от 5 до 100.", parent=self)
            return
        prompt = self.text_prompt.get("1.0", "end-1c").strip()
        if not prompt:
            messagebox.showwarning("Внимание", "Напишите промпт — что сделать с текстом.", parent=self)
            return
        if self.on_save:
            self.on_save(name, pct / 100.0, prompt)
        self.destroy()

    def _delete(self):
        if messagebox.askyesno("Удалить", "Удалить этот уровень сжатия?", parent=self):
            if self.on_delete:
                self.on_delete()
            self.destroy()


# ==================== ЯЗЫК ИНТЕРФЕЙСА (RU / EN) ====================
# Переводится только интерфейс: надписи, кнопки, меню, окна сообщений и статусы.
# Название Free AI Reader, аббревиатура FAIR, имена голосов, пресеты и промпты
# модели остаются без изменений.
UI_LANG = "ru"

_PAIRS = [('ИСТОЧНИК', 'SOURCE'), ('МОДЕЛЬ ИИ', 'AI MODEL'), ('ОЗВУЧКА', 'VOICE'),
          ('ВР', 'VRAM'), ('ОЗУ', 'RAM'), ('нет', 'n/a'),
    ('Видеопамять занята', 'Video memory in use'),
    ('Видеопамять почти вся занята другой программой.', 'Video memory is almost entirely held by another program.'),
    ('Свободно', 'Free'), ('нужно', 'needed'),
    ('Если загрузить сейчас, видеокарта начнёт делить память между программами: загрузка и озвучка будут очень долгими, а чужое приложение будет тормозить.',
     'If you load now, the GPU starts splitting memory between programs: loading and speech become very slow, and the other app stalls.'),
    ('Закрой то, что держит видеокарту (LM Studio, ComfyUI, серверы моделей), или выбери движок Piper.',
     'Close whatever holds the GPU (LM Studio, ComfyUI, model servers), or pick the Piper engine.'),
    ('Всё равно попробовать загрузить?', 'Try loading anyway?'),
    ('Vox не загружен: мало видеопамяти', 'Vox not loaded: not enough video memory'),
    ('Не удалось загрузить VoxCPM2: видеокарту держит другое приложение (CUDA out of memory). Освободи видеопамять и попробуй снова.',
     'Failed to load VoxCPM2: the graphics card is held by another app (CUDA out of memory). Free video memory and try again.'), ('Ссылка на статью', 'Article link'), ('Вставьте ссылку на статью или видео, текст или файл — либо наберите текст в поле справа.', 'Paste an article or video link, text or file — or type in the field on the right.'), ('Вставьте ссылку на статью или видео, текст или файл — или просто печатайте здесь.\n\n', 'Paste an article or video link, text or file — or just type here.\n\n'), ('Вставьте текст или ссылку', 'Paste text or a link'), ('Выберите, что вставить в поле текста', 'Choose what to insert into the text field'), ('Вставить', 'Paste'), ('Копировать', 'Copy'), ('Вырезать', 'Cut'), ('Выделить всё', 'Select all'), ('Поставить ударение…', 'Add a stress mark…'), ('Ударение', 'Stress'), ('Куда поставить ударение?', 'Where to put the stress?'), ('✅ Ударение поставлено', '✅ Stress mark added'), ('⚠ Поставьте курсор на слово, где нужно ударение', '⚠ Put the cursor on the word that needs a stress mark'), ('⚠ В этом слове нет гласных', '⚠ This word has no vowels'), ('Другая модель', 'Another model'), ('Новый…', 'New…'), ('Удалить', 'Delete'), ('Контекст', 'Context'), ('Сжатие', 'Compression'), ('Скорость', 'Speed'), ('Запустить анализ', 'Run analysis'), ('Остановить', 'Stop'), ('Очистить', 'Clear'), ('Готово', 'Ready'), ('Сохранить', 'Save'), ('Отмена', 'Cancel'), ('Файл', 'File'), ('Промпт — что сделать с текстом', 'Prompt — what to do with the text'), ('Свой уровень сжатия', 'Custom compression level'), ('Сжатие до, % исходного текста', 'Compress to, % of the original text'), ('Название голоса', 'Voice name'), ('Название в списке', 'Name in the list'), ('Например: Мой голос', 'For example: My voice'), ('5–15 секунд чистой речи. Образец и текст сохраняются в слоте.', '5–15 seconds of clean speech. The sample and its text are saved in the slot.'), ('Нажмите и говорите 5–15 секунд', 'Press and speak for 5–15 seconds'), ('Образец ещё не записан', 'No sample recorded yet'), ('Образец голоса', 'Voice sample'), ('Текст образца — что именно произнесено', 'Sample text — what exactly is spoken'), ('Озвучивать сразу после анализа', 'Speak right after the analysis'), ('Добавить эмоции', 'Add emotions'), ('🎙  Образец голоса', '🎙  Voice sample'), ('📂  Свой голос Piper…', '📂  Your Piper voice…'), ('Импорт голоса Piper', 'Import Piper voice'), ('Модель Piper (.onnx)', 'Piper model (.onnx)'), ('Все файлы', 'All files'), ('●  Начать запись', '●  Start recording'), ('■  Остановить запись', '■  Stop recording'),        ('Озвучить', 'Speak'), ('■  Стоп', '■  Stop'), ('Пауза', 'Paused'), ('↩ Исходный текст', '↩ Original text'), ('Процессор', 'CPU'), ('Видеокарта', 'GPU'), ('Piper: процессор, видеокарта не нужна', 'Piper: CPU, no graphics card needed'), ('⚠ Vox требует видеокарту с 8 ГБ видеопамяти', '⚠ Vox needs a graphics card with 8 GB of video memory'), ('ОЗУ: —', 'RAM: —'), ('✅ Готово. Вставьте ссылку на статью или видео, текст или файл.', '✅ Ready. Paste an article or video link, text or file.'), ('✅ Ссылка вставлена', '✅ Link inserted'), ('↩ Возвращён исходный текст', '↩ Original text restored'), ('Обработка…', 'Processing…'), ('Генерация текста…', 'Generating text…'), ('Воспроизведение…', 'Playing…'), ('Остановлено', 'Stopped'), ('Отменено', 'Cancelled'), ('Ошибка звука', 'Audio error'), ('⏳ Синтез...', '⏳ Synthesizing...'), ('❌ Ошибка', '❌ Error'), ('Загрузка статьи…', 'Loading the article…'), ('Анализ вашего текста…', 'Analyzing your text…'), ('Анализ нейросетью…', 'Neural analysis…'), ('Загрузка модели', 'Loading the model'), ('Загрузка на GPU', 'Loading to GPU'), ('Загрузка модели на видеокарту…', 'Loading the model onto the GPU…'), ('Загрузка модели на видеокарту', 'Loading the model onto the GPU'), ('Модель загружена', 'Model loaded'), ('Анализ завершён', 'Analysis finished'), ('Синтез завершён', 'Synthesis finished'), ('Модель GGUF', 'GGUF model'), ('Модель на GPU', 'Model on GPU'), ('Модель ИИ не загружена.', 'The AI model is not loaded.'), ('Модель для анализа не выбрана.', 'No analysis model selected.'), ('Выбрана модель. Загрузится при анализе.', 'Model selected. It loads when the analysis starts.'), ('Сканирование моделей…', 'Scanning models…'), ('Подготовка текста', 'Preparing the text'), ('Проверка объёма', 'Checking the length'), ('⏳ Загрузка VoxCPM2...', '⏳ Loading VoxCPM2...'), ('⏳ Загрузка VoxCPM2 (веса ~5 ГБ)...', '⏳ Loading VoxCPM2 (~5 GB of weights)...'), ('⏳ Подготовка текста…', '⏳ Preparing the text…'), ('⏹ Анализ отменён', '⏹ Analysis cancelled'), ('⏹ Синтез отменён', '⏹ Synthesis cancelled'), ('⏹ Остановлено', '⏹ Stopped'), ('♻️ Модель уже в памяти — переиспользую', '♻️ The model is already in memory — reusing it'), ('✅ VoxCPM2 готова (GPU)', '✅ VoxCPM2 ready (GPU)'), ('❌ VoxCPM2 недоступна', '❌ VoxCPM2 unavailable'), ('❌ Ошибка загрузки', '❌ Loading error'), ('❌ Файл голоса не найден', '❌ Voice file not found'), ('🧹 Видеопамять освобождена после анализа', '🧹 Video memory freed after the analysis'), ('🚀 GPU-сервер:', '🚀 GPU server:'), ('Режим: видеокарта (CUDA)', 'Mode: GPU (CUDA)'), ('Режим: процессор (CUDA выключена)', 'Mode: CPU (CUDA off)'), ('Движок: VoxCPM2 (GPU).', 'Engine: VoxCPM2 (GPU).'), ('Не выбран голос для озвучки: запишите образец «🎙 Образец голоса».', 'No voice selected for speech: record a sample with “🎙 Voice sample”.'), ('Воспроизведение недоступно.', 'Playback is unavailable.'), ('Запись невозможна.', 'Recording is unavailable.'), ('Внимание', 'Warning'), ('Ошибка TTS', 'TTS error'), ('Ошибка VoxCPM2', 'VoxCPM2 error'), ('Микрофон', 'Microphone'), ('Звук', 'Audio'), ('Буфер обмена', 'Clipboard'), ('Образец', 'Sample'), ('Анализ', 'Analysis'), ('Слишком длинный текст', 'Text too long'), ('WAV-файл (5–15 секунд чистой речи)', 'WAV file (5–15 seconds of clean speech)'), ('Выберите модель .gguf для анализа текста', 'Choose a .gguf model for text analysis'), ('Выберите файл (pdf, docx, epub, fb2, rtf, html, txt, md)', 'Choose a file (pdf, docx, epub, fb2, rtf, html, txt, md)'), ('Нечего анализировать', 'Nothing to analyze'), ('Текст слишком короткий или пустой', 'The text is too short or empty'), ('Буфер обмена пуст', 'The clipboard is empty'), ('Буфер пуст. Скопируйте текст для озвучки.', 'The clipboard is empty. Copy the text you want spoken.'), ('Нет текста для озвучки.', 'There is no text to speak.'), ('Голос не выбран.', 'No voice is selected.'), ('Сначала запишите голос или выберите файл.', 'Record a voice first or choose a file.'), ('Введите название голоса.', 'Enter the voice name.'), ('Введите название.', 'Enter a name.'), ('Введите текст образца.', 'Enter the sample text.'), ('Введите новый процент сжатия.', 'Enter the new compression percentage.'), ('Напишите промпт — что сделать с текстом.', 'Write a prompt — what to do with the text.'), ('Процент должен быть от 5 до 100.', 'The percentage must be from 5 to 100.'), ('Укажите процент числом, например 40.', 'Write the percentage as a number, for example 40.'), ('Выберите модель ИИ в карточке «МОДЕЛЬ ИИ»', 'Choose an AI model in the “AI MODEL” card'), ('Запись слишком короткая — нужно 5–15 секунд речи.', 'The recording is too short — 5–15 seconds of speech are needed.'), ('Запишите голос с микрофона\nили выберите WAV-файл.', 'Record a voice with the microphone\nor choose a WAV file.'), ('Запишите голос: «🎙 Образец голоса»', 'Record a voice: “🎙 Voice sample”'), ('Запись недоступна.\nУстановите: pip install sounddevice', 'Recording is unavailable.\nInstall: pip install sounddevice'), ('Старый формат .doc не поддерживается.\nСохраните документ как .docx.', 'The old .doc format is not supported.\nSave the document as .docx.'), ('Установите: pip install pypdf', 'Install: pip install pypdf'), ('Установите: pip install python-docx', 'Install: pip install python-docx'), ('В файле не найден текст (возможно, скан без текстового слоя).', 'No text found in the file (possibly a scan without a text layer).'), ('Нужен файл модели в формате .gguf', 'A model file in .gguf format is required'), ('Удалить этот уровень сжатия?', 'Delete this compression level?'), ('Нужен текст: вставьте ссылку на статью или видео, текст или файл.', 'Text is required: paste an article or video link, text or file.'), ('Хорошо', 'OK'), ('Голос Алсу установлен', 'Alsu voice installed'), ('Встроенный голос добавлен', 'Built-in voice added'), ('Озвучка сохранена', 'Spoken audio saved'), ('Нет озвучки для сохранения — сначала нажмите «Озвучить».', 'Nothing to save yet — press “Speak” first.'), ('Сохранить озвучку', 'Save spoken audio'), ('⏳ Синтез речи…', '⏳ Synthesizing speech…'),
('Ссылка на статью или видео (YouTube, Rutube, VK)', 'Article or video link (YouTube, Rutube, VK)'),
('⏳ Загрузка субтитров видео…', '⏳ Loading video subtitles…'),
('Видео', 'Video'),
('Субтитры — выберите язык', 'Subtitles — choose a language'),
('Субтитры пустые или слишком короткие — озвучивать нечего.',
 'Subtitles are empty or too short — nothing to speak.'),
('YouTube не отдал субтитры: у видео их нет, оно приватное или с возрастным ограничением.',
 'YouTube returned no subtitles: the video has none, is private or age-restricted.'),
('У этого видео на YouTube нет субтитров.', 'This YouTube video has no subtitles.'),
('Не найден модуль youtube-transcript-api. Установите: pip install youtube-transcript-api',
 'The youtube-transcript-api module is missing. Install: pip install youtube-transcript-api'),
('На Rutube у этого видео нет субтитров — Rutube почти не отдаёт субтитры. Попробуйте ссылку на этот же ролик с YouTube.',
 'This Rutube video has no subtitles — Rutube rarely provides them. Try the same clip on YouTube.'),
('Rutube: видео не найдено или недоступно.', 'Rutube: video not found or unavailable.'),
('Rutube: сервис недоступен.', 'Rutube: service unavailable.'),
('Для ВК нужен модуль yt-dlp. Установите: pip install yt-dlp',
 'VK needs the yt-dlp module. Install: pip install yt-dlp'),
('ВК: не удалось получить данные видео — ссылка неверная, ролик приватный или сервис недоступен.',
 'VK: could not fetch the video — bad link, private video, or the service is down.'),
('На ВК у этого видео нет доступных субтитров. Попробуйте ссылку на этот же ролик с YouTube.',
 'This VK video has no available subtitles. Try the same clip on YouTube.'),
('ВК: не удалось скачать файл субтитров.', 'VK: could not download the subtitle file.')]

_PAIRS += [
    # заголовки отдельных окон и динамические подписи (с образцом значений —
    # числа, имена файлов и имена в кавычках подставляются вместо #)
    ("Свой голос", "Custom voice"),
    ("Статьи в журнале", "Articles in the journal"),
    ("📖 Весь журнал целиком", "📖 The whole journal"),
    ("Найдено статей: 3", "Articles found: 3"),
    ("Текущий образец: sample.wav · 6.4 с", "Current sample: sample.wav · 6.4 s"),
    ("Файл не найден: sample.wav", "File not found: sample.wav"),
    ("Файл: sample.wav · 6.4 с", "File: sample.wav · 6.4 s"),
    ("Записано 5.0 с с микрофона", "Recorded 5.0 s from the microphone"),
    ("Идёт запись… 3.2 с", "Recording… 3.2 s"),
    ("Голос «Мой голос» не найден. Нажмите «🎙 Образец голоса».",
     "Voice “My voice” not found. Press “🎙 Voice sample”."),
    ("✅ Голос «Мой голос» сохранён", "✅ Voice “My voice” saved"),
    ("✅ Голос «Мой голос» активен", "✅ Voice “My voice” is active"),
    ("✅ Уровень сжатия «Мой уровень» сохранён", "✅ Compression level “My level” saved"),
    ("🗑 Уровень «Мой уровень» удалён", "🗑 Level “My level” deleted"),
    ("Синтез 2/5", "Synthesis 2/5"),
    ("✅ Вставлено: article.txt. Анализ пойдёт по этому тексту.",
     "✅ Inserted: article.txt. The analysis will use this text."),
    ("✅ Воспроизводится (Vox, ×1.00)", "✅ Playing (Vox, ×1.00)"),
    ("Слот «Мой голос» пуст — запишите образец голоса.",
     "The slot “My voice” is empty — record a voice sample."),
    ("Уровень сжатия «Мой уровень»", "Compression level “My level”"),
]

_PAIRS += [
    ("●  Записать заново", "●  Record again"),
    ("ОЗУ: 7 ГБ (своб. 3)", "RAM: 7 GB (free 3)"),
    ("1 024 ток. · ≈ 1.2 ГБ", "1 024 tok · ≈ 1.2 GB"),
    ("1 234 зн.", "1 234 chars"),
    ("0 зн.", "0 chars"),
    ("✅ Воспроизводится (Piper, ×1.00)", "✅ Playing (Piper, ×1.00)"),
]

_PAIRS += [
    ("⚠️ Текст длиннее контекста модели", "⚠️ The text is longer than the model context"),
    ("Vox не синтезировал ни одной фразы — проверьте голос-образец.",
     "Vox did not synthesize a single phrase — check the voice sample."),
    ("Нет свободного порта для GPU-сервера (8123–8126 заняты)",
     "No free port for the GPU server (8123–8126 are busy)"),
]

_PAIRS += [
    ("Документы", "Documents"),
    ("Все файлы", "All files"),
    ("WAV-файлы", "WAV files"),
    ("Модель ИИ", "AI model"),
    ("Главы книги", "Book chapters"),
    ("📖 Вся книга целиком", "📖 The whole book"),
    ("Найдено глав: 3", "Chapters found: 3"),
    ("В файле EPUB не найдено текста глав.", "No chapter text found in the EPUB file."),
    ("Файл EPUB повреждён: не читается ZIP-контейнер.", "The EPUB file is damaged: the ZIP container cannot be opened."),
    ("Файл EPUB повреждён: не найден контейнер.", "The EPUB file is damaged: container not found."),
    ("Файл EPUB повреждён: ошибка разбора OPF.", "The EPUB file is damaged: error parsing OPF."),
    ("В файле FB2 не найдено текста глав.", "No chapter text found in the FB2 file."),
    ("Файл FB2 повреждён: ошибка разбора XML.", "The FB2 file is damaged: XML parsing error."),
]

# —— названия уровней сжатия, слоты голосов, пример текста образца ——
_PAIRS += [
    ("Только суть (10%)", "Main point only (10%)"),
    ("Очень кратко (30%)", "Very short (30%)"),
    ("Кратко (50%)", "Short (50%)"),
    ("Подробно (80%)", "Detailed (80%)"),
    ("Речь для озвучки (100%)", "Speech for narration (100%)"),
    ("Перевод на английский (100%)", "Translate into English (100%)"),
    ("Без изменений", "Leave unchanged"),
    ("✅ Текст без изменений — нейросеть не вызывалась",
     "✅ Text left unchanged — the neural network was not called"),
    ("без изменений", "unchanged"),
    ("Новый 1", "New 1"),
    ("Свой 1", "Custom 1"),
    ("Привет! Это образец моего голоса для синтеза речи.",
     "Hello! This is a sample of my voice for speech synthesis."),
    ("Благодарить", "Donate"),
    ("Поддержка", "Support"),
    ("Понравился Free AI Reader?", "Like Free AI Reader?"),
    ("Выбери, насколько он тебе помог.", "Choose how much it helped you."),
    ("Работает как надо", "It works fine"),
    ("Без нареканий: открываю и слушаю.", "No complaints: I open it and listen."),
    ("Очень удобно", "Very convenient"),
    ("Озвучка статей каждый день.", "I listen to articles every day."),
    ("Экономит время", "It saves me time"),
    ("Сжатие и озвучка делают своё дело.", "Compression and narration do their job."),
    ("Восторг", "Delighted"),
    ("Такого больше нигде нет, спасибо!", "Nothing like this anywhere else, thank you!"),
    ("Оплатить", "Pay"),
    ("Это добровольная поддержка: приложение остаётся бесплатным.",
     "This is voluntary support: the app stays free."),
    ("10 ₽", "$0.10"),
    ("100 ₽", "$1"),
    ("500 ₽", "$5"),
    ("1000 ₽", "$10"),
    ("❤️ Открыта страница поддержки", "❤️ Support page opened"),
]

_PAIRS += [
    ("ТЕКСТ", "TEXT"),
    ("Контекст: 4096 токенов", "Context: 4096 tokens"),
    ("Движок: Piper (CPU). Голос: «Маша»", "Engine: Piper (CPU). Voice: “Masha”"),
    ("Движок: Piper (CPU).", "Engine: Piper (CPU)."),
    ("✅ Настройки восстановлены: Piper (CPU), «Маша».",
     "✅ Settings restored: Piper (CPU), “Masha”."),
    ("✅ Настройки восстановлены: Vox (GPU), «Маша».",
     "✅ Settings restored: Vox (GPU), “Masha”."),
    ("Вставьте ссылку на статью или видео, текст или файл — или просто печатайте здесь.\n\n"
     "Ctrl+V — вставить из буфера. Всё, что есть в этом поле, считается источником:\n"
     "анализ пойдёт по нему, а не по ссылке.",
     "Paste an article or video link, text or file — or just type here.\n\n"
     "Ctrl+V — paste from the clipboard. Whatever is in this box is the source:\n"
     "the analysis uses it, not the link."),
    ("Модель для анализа: model.gguf — загрузится при запуске анализа.",
     "Analysis model: model.gguf — it loads when the analysis starts."),
    ("✅ Голос 'Маша' активен", "✅ Voice 'Masha' is active"),
]

_PAIRS += [
    # ---- v10: статусы и ошибки, которые оставались на русском
    ("✅ Настройки восстановлены: Vox, «Свой 1».",
     "✅ Settings restored: Vox, “Custom 1”."),
    ("✅ Настройки восстановлены: Piper, «Свой 1».",
     "✅ Settings restored: Piper, “Custom 1”."),
    ("⏳ Загрузка VoxCPM2 (cuda)...", "⏳ Loading VoxCPM2 (cuda)..."),
    ("⏳ Загрузка VoxCPM2 (auto)...", "⏳ Loading VoxCPM2 (auto)..."),
    ("✅ Модель на видеокарте (порт 8123)", "✅ Model is on the GPU (port 8123)"),
    ("Загрузка модели «Гугл» · контекст 8192…",
     "Loading model “Google” · context 8192…"),
    ("⏳ Синтез VoxCPM2 (GPU, ×1.00)...", "⏳ VoxCPM2 synthesis (GPU, ×1.00)..."),
    ("✅ Анализ завершён · 421 зн. · 30% от исходного",
     "✅ Analysis done · 421 chars · 30% of original"),
    ("421 зн. · 30% от исходного", "421 chars · 30% of original"),
    ("1234 токенов", "1234 tokens"),
    ("1.0 с", "1.0 s"),
    ("12.3 ток/с", "12.3 tok/s"),
    ("1234 зн.", "1234 chars"),
    ("123 ток. · ≈ 1.0 ГБ", "123 tok. · ≈ 1.0 GB"),
    ("Синтез 1/9", "Synthesis 1/9"),
    ("Анализ (видеокарта)", "Analysis (GPU)"),
    ("Записано 1.0 с с микрофона", "Recorded 1.0 s from the microphone"),
    ("Идёт запись… 1.0 с", "Recording… 1.0 s"),
    ("Файл: sample.wav · 1.0 с", "File: sample.wav · 1.0 s"),
    ("Голос «Свой 1» не найден. Нажмите «🎙 Образец голоса».",
     "Voice “Custom 1” not found. Click “🎙 Voice sample”."),
    ("Слот «Свой 1» пуст — запишите образец голоса.",
     "Slot “Custom 1” is empty — record a voice sample."),
    ("Модель уже в памяти", "Model is already in memory"),
    ("Piper не сгенерировал аудио", "Piper produced no audio"),
    ("Не удалось загрузить VoxCPM2", "Failed to load VoxCPM2"),
    ("GPU-сервер не ответил за 180 секунд",
     "The GPU server did not respond within 180 seconds"),
    ("Не удалось подключиться к серверу модели (CUDA). Проверьте, что он запущен.",
     "Could not connect to the model server (CUDA). Make sure it is running."),
]


_PAIRS += [
    ("VoxCPM не установлен.\n\npip install git+https://github.com/OpenBMB/VoxCPM.git@"
     "ee8161e9e1b7b082cb5721a3a9980da4204401e6",
     "VoxCPM is not installed.\n\npip install git+https://github.com/OpenBMB/VoxCPM.git@"
     "ee8161e9e1b7b082cb5721a3a9980da4204401e6"),
]

_PAIRS += [
    ("🎙 Образец голоса", "🎙 Voice sample"),
    ("🗑 Удалить голос", "🗑 Delete voice"),
    ("Удалить голос", "Delete voice"),
    ("Голос удалён", "Voice deleted"),
    ("(образец-файл тоже удалён)", "(sample file deleted too)"),
    # ---- эмоции образцов голоса ----
    ("Эмоция голоса", "Voice emotion"),
    ("Название эмоции", "Emotion name"),
    ("Например: радостный", "e.g. cheerful"),
    ("5–15 секунд чистой речи. Образец добавится к голосу.", "5–15 seconds of clean speech. The sample is added to the voice."),
    ("Введите название эмоции.", "Enter the emotion name."),
    ("Сначала выберите голос, к которому добавить эмоцию.", "Select a voice first to add an emotion to."),
    ("Сначала запишите нейтральный образец голоса.", "Record the neutral voice sample first."),
    # ---- колонка эмоций в окне «Образец голоса» ----
    ("Эмоции синтезирует движок Vox — переключитесь на него.", "Emotions are synthesized by the Vox engine — switch to it."),
    ("Не знаю такую эмоцию. Напиши: радостный, грустный, злой…", "Unknown emotion. Try: joyful, sad, angry…"),
    ("Эмоция не синтезирована", "Emotion not synthesized"),
    ("Сначала выберите голос и впишите название эмоции.", "Choose the voice first and type an emotion name."),
    ("Нейтральный образец не записан — не из чего синтезировать эмоцию.", "No neutral sample recorded — nothing to synthesize an emotion from."),
    ("Запись с микрофона в этот же голос.", "Microphone recording into the same voice."),
    ("Нейросинтез эмоции из нейтрального образца этого голоса.", "Neural synthesis of the emotion from this voice's neutral sample."),
    ("Сколько угодно эмоций — новая строка появляется сама.", "Any number of emotions — a new row appears by itself."),
    ("не записана", "not recorded"),
    ("удалена", "deleted"),
    ("Маркер в тексте: (радостный) фраза.\nБез маркера — нейтральный голос. Запиши или синтезируй.", "Marker in text: (joyful) phrase.\nWithout a marker — neutral voice. Record or synthesize."),
    ("Эмоции голоса", "Voice emotions"),
    ("Эмоции", "Emotions"),
    ("Записать эмоцию нейросинтезом из нейтрального образца.",
     "Synthesize an emotion sample from the neutral sample."),
    ("Синтезировать", "Synthesize"),
    ("Записать", "Record"),
    ("название эмоции (например: радостный)", "emotion name (e.g. cheerful)"),
    ("не задана", "not set"),
    ("записана", "recorded"),
    ("Образец эмоции не найден — запишите или синтезируйте её заново.",
     "The emotion sample was not found — record or synthesize it again."),
    ("синтезирована", "synthesized"),
    ("Синтез идёт — подожди.", "Synthesis is running — wait."),
    ("Синтез эмоции доступен для движка Vox.", "Emotion synthesis works with the Vox engine."),
    ("Название эмоции не в словаре. Опиши эмоцию по-английски для нейросети\n(например: very cheerful tone):",
     "The emotion name is unknown. Describe the emotion in English for the model\n(e.g. very cheerful tone):"),
    ("Описание эмоции", "Emotion description"),
    ("Удалить эмоцию", "Delete the emotion"),
    ("Синтез эмоции...", "Synthesizing emotion..."),
    ("VoxCPM2 недоступна", "VoxCPM2 is unavailable"),
    # ---- диалог загрузки модели Gemma ----
    ("Модель ИИ", "AI model"),
    ("Нужна модель для анализа текста", "A model is needed for text analysis"),
    ("Модель не скачана", "Model not downloaded"),
    ("Нет модели — нажмите «Другая модель»", "No model — press “Another model”"),
    # ---- шестерёнка в шапке: первичные настройки заново (13.11.26) ----
    ("Настройки", "Settings"),
    ("Увеличить интерфейс", "Increase interface size"),
    ("Уменьшить интерфейс", "Decrease interface size"),
    # ---- окно «О приложении» и обновления (08.12.26) ----
    ("О приложении", "About"),
    ("Версия", "Version"),
    ("Сокращает статьи, документы и книги с помощью ИИ и озвучивает их: Vox, Qwen и Piper. "
     "Клон голоса по образцу, эмоции, книга по голосам.",
     "Uses AI to shorten articles, documents and books, then reads them aloud with Vox, Qwen "
     "and Piper. Voice cloning from a sample, emotions, narration by voices."),
    ("Автор приложения", "App author"),
    ("Ярослав Хмелёв", "Yaroslav Khmelev"),
    ("Независимый разработчик PlannerTaTe, FAIR и Paste Pen.",
     "Independent developer of PlannerTaTe, FAIR and Paste Pen."),
    ("Другие приложения автора", "More apps by the author"),
    ("Граф-планировщик: задачи, связи и напоминания на одном холсте. "
     "Версии для ПК и Android, синхронизация с телефоном.",
     "Graph planner: tasks, links and reminders on one canvas. "
     "Desktop and Android versions, phone sync."),
    ("Рисование поверх любых окон: заметки от руки, фигуры, текст и картинки, "
     "скриншоты с удалением фона.",
     "Draw over any window: freehand notes, shapes, text and images, "
     "screenshots with background removal."),
    ("Скачать", "Download"),
    ("Сайт", "Website"),
    ("Благодарить", "Donate"),
    ("Обновления", "Updates"),
    ("Установлена актуальная версия.", "Your version is up to date."),
    ("Установить и перезапустить", "Install and restart"),
    ("Скачиваю обновление…", "Downloading the update…"),
    ("Скачано, проверяю файл…", "Downloaded, verifying the file…"),
    ("Обновление готово — программа закроется и перезапустится.",
     "Update is ready — the app will close and restart."),
    ("Не удалось скачать обновление: ", "Could not download the update: "),
    ("Файл обновления не прошёл проверку — скачайте заново.",
     "The update file failed verification — please download it again."),
    ("В релизе нет установщика — открою страницу загрузки.",
     "The release has no installer — opening the download page."),
    ("Доступна версия", "Version available"),
    ("· нажмите, чтобы обновить", "· click to update"),
    ("Настройки моделей и движков", "Models and engines"),
    ("Применить и докачать", "Apply and download"),
    # ---- голоса Piper ----
    ("Голоса Piper", "Piper voices"),
    ("Установлен", "Installed"),
    ("Загрузка…", "Downloading…"),
    ("Закрыть", "Close"),
    ("Голос установлен", "Voice installed"),
    ("Свой Piper (.onnx)…", "Your Piper voice (.onnx)…"),
    ("Импорт голоса Piper", "Import Piper voice"),
    ("Модель Piper (.onnx)", "Piper model (.onnx)"),
    ("Для импорта голоса нужны два файла рядом: name.onnx и name.onnx.json — стандартный набор Piper.",
     "To import a voice you need two files side by side: name.onnx and name.onnx.json — the standard Piper set."),
    ("Конфиг голоса повреждён", "Voice config is corrupt"),
    ("Голос импортирован", "Voice imported"),
    ("Голоса Irina и Ruslan — CC BY-NC-SA: только для личного использования, "
     "в публичную сборку не входят.",
     "Irina and Ruslan voices are CC BY-NC-SA: personal use only, "
     "not part of the public build."),
    ("Ирина · женский, русский", "Irina · female, Russian"),
    ("Руслан · мужской, русский", "Ruslan · male, Russian"),
    ("Amy · женский, английский", "Amy · female, English"),
    ("Alan · мужской, английский", "Alan · male, English"),
    ("Thorsten · мужской, немецкий", "Thorsten · male, German"),
    ("Устанавливаются голоса", "Installing voices"),
    ("Ирина и Руслан, ≈126 МБ — один раз, дальше работают без интернета.",
     "Irina and Ruslan, ≈126 MB — once, then they work offline."),
    ("Отменено", "Cancelled"),
    ("Голоса Ирина и Руслан установлены", "Irina and Ruslan voices are installed"),
    ("Установить дополнение Vox", "Install the Vox add-on"),
    ("Прошло", "Elapsed"),
    ("Vox установлен", "Vox installed"),
    ("Движок Vox", "Vox engine"),
    ("Дополнение Vox", "Vox add-on"),
    ("Устанавливается дополнение Vox", "Installing the Vox add-on"),
    ("Не получилось", "Failed"),
    ("Python, torch и VoxCPM ставятся в папку приложения. "
     "Первый раз это занимает 5–15 минут (для Vox достаточно 8 ГБ видеопамяти).",
     "Python, torch and VoxCPM are installed into the app folder. "
     "The first run takes 5–15 minutes (8 GB of VRAM is enough for Vox)."),
    ("Vox — нейроголос по образцу с микрофона.\n\n"
     "Нужен пакет дополнения: переносимый Python + torch + VoxCPM, "
     "≈1,5 ГБ загрузки и ~3 ГБ на диске.\n\nСкачать сейчас?",
     "Vox is a neural voice cloned from a microphone sample.\n\n"
     "It needs an add-on package: portable Python + torch + VoxCPM, "
     "≈1.5 GB download and ~3 GB on disk.\n\nDownload now?"),
    ("Для Vox нужно дополнение (переносимый Python + torch + VoxCPM, ≈1,5–2,5 ГБ).\n\n"
     "Скачать и установить сейчас?",
     "Vox needs an add-on (portable Python + torch + VoxCPM, ≈1.5–2.5 GB).\n\n"
     "Download and install it now?"),
    ("Дополнение Vox не установлено.\n\n"
     "Переключите «Озвучка» на Vox — приложение предложит скачать "
     "пакет (переносимый Python + torch + VoxCPM, ≈1,5–2,5 ГБ). "
     "До этого работает Piper с голосами Ирина и Руслан.",
     "The Vox add-on is not installed.\n\n"
     "Switch “Voice” to Vox — the app will offer to download the package "
     "(portable Python + torch + VoxCPM, ≈1.5–2.5 GB). "
     "Until then Piper works with the Irina and Ruslan voices."),
    ("Модель скачана", "Model downloaded"),
    ("Модель уже скачана", "Model already downloaded"),
    ("Скачать", "Download"),
    ("Позже", "Later"),
    ("Отмена", "Cancel"),
    ("Отмена…", "Cancelling…"),
    ("Продолжить", "Resume"),
    ("Повторить", "Retry"),
    ("МБ", "MB"),
    ("Ошибка загрузки", "Download failed"),
    ("Больше не предлагать", "Don't ask again"),
    ("Загрузка остановлена — можно продолжить позже", "Download stopped — you can resume later"),
    ("Gemma 4 E4B, ≈5 ГБ — скачивается один раз с Hugging Face.\n"
     "Дальше анализ идёт без интернета. Если прервать, докачается с места.",
     "Gemma 4 E4B, ≈5 GB — downloaded once from Hugging Face.\n"
     "Analysis then runs offline. If you stop, it resumes where it left off."),
]



def _shape(s):
    """Каркас строки и значения: числа, файлы и имена в кавычках -> #.

    Так одна и та же фраза со своими цифрами ("Синтез 3/9") узнаёт шаблон
    перевода ("Synthesis #/#"), а значения подставляются обратно по порядку.
    """
    vals = []

    def _put(m):
        vals.append(m.group(0))
        return "#"

    s = re.sub(r"[«\"'“]([^«»\"'”“]{1,80})[»\"'”]", _put, s)
    s = re.sub(r"[\w./\\:%-]+\.(wav|gguf|onnx|pdf|docx|txt|mp3|doc)", _put, s, flags=re.I)
    s = re.sub(r"\d[\d\s.,]*", _put, s)
    s = re.sub(r"\s+", " ", s)
    return s.strip(), vals


def _fill(shape, vals):
    """Вставляет значения обратно в каркас по порядку."""
    parts = shape.split("#")
    if len(parts) - 1 != len(vals):
        return shape
    out = parts[0]
    for v, p in zip(vals, parts[1:]):
        out += v + p
    return out




# Фразы-«обёртки»: после них идёт свободный текст (сообщение об ошибке и т.п.)
_PREFIX_PAIRS = [
    ("❌ Ошибка: ", "❌ Error: "),
    ("🧹 Модель озвучки выгружена из памяти: ",
     "🧹 Voice model unloaded from memory: "),   # имена движков не переводим
    ("Не удалось загрузить VoxCPM2: ", "Failed to load VoxCPM2: "),
    ("VoxCPM2 generate не сработал: ", "VoxCPM2 generate failed: "),
    ("Не удалось запустить GPU-сервер: ", "Failed to start the GPU server: "),
    ("Ошибка сервера модели: ", "Model server error: "),
    ("Файл модели не найден: ", "Model file not found: "),
    ("Файл не найден: ", "File not found: "),
    ("Не удалось открыть микрофон:\n", "Could not open the microphone:\n"),
    ("CUDA-сборка llama.cpp не найдена:\n", "The CUDA build of llama.cpp was not found:\n"),
    ("Нужна CUDA-сборка llama.cpp", "The CUDA build of llama.cpp is required"),
    ("llama.cpp для видеокарт NVIDIA, ≈630 МБ — докачивается автоматически и только один раз.\n"
     "Можно отменить: тогда режим вернётся на процессор.",
     "llama.cpp for NVIDIA graphics cards, ≈630 MB — downloaded automatically, only once.\n"
     "You may cancel: the mode then returns to the processor."),
    ("Сборка не скачана", "The build is not downloaded"),
    ("Распаковка…", "Extracting…"),
    ("CUDA-сборка установлена", "The CUDA build is installed"),
    ("Сборка не найдена после распаковки", "The build was not found after extraction"),
    ("Gemma 4 E4B и сборка для видеокарты NVIDIA, ≈5,6 ГБ — скачиваются один раз "
     "(Hugging Face и GitHub).\nДальше приложение работает без интернета. "
     "Если прервать, докачается с места.",
     "Gemma 4 E4B plus the NVIDIA GPU build, ≈5.6 GB — downloaded once "
     "(Hugging Face and GitHub).\nAfter that the app works offline. "
     "If interrupted, it resumes where it stopped."),
    ("Видеокарта · ", "GPU · "),
    ("Модель скачана — докачиваю сборку видеокарты…",
     "Model downloaded — fetching the GPU build…"),
    ("Модель и сборка для видеокарты установлены", "The model and the GPU build are installed"),
    ("Сборка видеокарты не докачана — приложение докачает её при включении GPU",
     "The GPU build is incomplete — the app will fetch it when the GPU mode is switched on"),
    ("Видеокарта", "Video card"),
    ("Для режима «Видеокарта» нужна видеокарта NVIDIA — она не найдена.\n"
     "Режим возвращён на процессор.",
     "The “Video card” mode requires an NVIDIA graphics card — none was found.\n"
     "The mode has been returned to the processor."),
    ("GPU-сервер завершился при загрузке модели.\n",
     "The GPU server stopped while loading the model.\n"),
    ("VoxCPM не установлен.\n\npip install git+https://github.com/OpenBMB/VoxCPM.git@ee8161e9e1b7b082cb5721a3a9980da4204401e6\n",
     "VoxCPM is not installed.\n\npip install git+https://github.com/OpenBMB/VoxCPM.git@ee8161e9e1b7b082cb5721a3a9980da4204401e6\n"),
]

_GEN_PAT = (("Свой ", "Custom "), ("Новый ", "New "))


def _tr_gen(word):
    """Системные имена по образцу: Свой 3 <-> Custom 3, Новый 2 <-> New 2."""
    for ru, en in _GEN_PAT:
        if UI_LANG == "en" and word.startswith(ru) and word[len(ru):].isdigit():
            return en + word[len(ru):]
        if UI_LANG == "ru" and word.startswith(en) and word[len(en):].isdigit():
            return ru + word[len(en):]
    return None


def _tr_val(val):
    """Системное имя в статусе переводим, имя, которое придумал пользователь, оставляем."""
    if not isinstance(val, str) or len(val) < 3:
        return val
    table = TR_RU_EN if UI_LANG == "en" else TR_EN_RU
    for q_open, q_close in (("«", "»"), ("“", "”"), ('"', '\"'), ("'", "'")):
        if val.startswith(q_open) and val.endswith(q_close):
            inner = val[1:-1]
            hit = table.get(inner) or _tr_gen(inner)
            if hit:
                n_open, n_close = ("“", "”") if UI_LANG == "en" else ("«", "»")
                return n_open + hit + n_close
            return val
    return table.get(val) or _tr_gen(val) or val


_PAIRS += [
    ("2. Голосовой движок VoxCPM2 — три варианта: обычный, Turbo и Tiny; можно поставить любой набор "
     "(классические веса ≈4,5 ГБ, Tiny — свои ≈3 ГБ)",
     "2. VoxCPM2 speech engine — three variants: regular, Turbo and Tiny; any combination "
     "(classic weights ≈4.5 GB, Tiny has its own ≈3 GB)"),
    ("Vox Tiny — маленькая русская модель (≈3 ГБ), говорит своим голосом; нужно 4 ГБ видеопамяти",
     "Vox Tiny — a small Russian model (~3 GB); speaks with its own voice; needs 4 GB of video memory"),
    ("2 · Vox Tiny: веса ≈3 ГБ…", "2 · Vox Tiny: weights ≈3 GB…"),
    ("Vox Tiny не установлен: ", "Vox Tiny was not installed: "),
    ("Vox Turbo — быстрее на ~50%; нужно 12 ГБ видеопамяти",
     "Vox Turbo is ~50% faster; needs 12 GB of video memory"),
    ("Vox (рекомендуется) — обычный вариант; достаточно 8 ГБ видеопамяти",
     "Vox (recommended) — the regular variant; 8 GB of video memory is enough"),
    ("видеопамяти меньше 8 ГБ — Vox не запустится: ему нужно 8 ГБ, Turbo — 12 ГБ, "
     "Tiny хватает 4 ГБ",
     "less than 8 GB of video memory — Vox will not run: it needs 8 GB, Turbo needs 12 GB; "
     "Tiny needs 4 GB"),
    ("⚠ Для Turbo нужно 12 ГБ видеопамяти (Vox хватает 8 ГБ)",
     "⚠ Turbo needs 12 GB of video memory (8 GB is enough for Vox)"),
    ("Vox уже установлен", "Vox is already installed"),
    ("Vox Turbo уже установлен", "Vox Turbo is already installed"),
    ("2 · Голосовой движок Vox: GPU-среда…", "2 · Vox speech engine: setting up the GPU environment…"),
    ("2 · Vox Turbo: установка быстрого варианта…", "2 · Vox Turbo: installing the fast variant…"),
    ("Vox Turbo не установлен: ", "Vox Turbo was not installed: "),
    ("GPU-среда не установлена — сначала нужен движок Vox",
     "The GPU environment is not installed — the Vox engine is required first"),
    ("GPU-среда не установлена — сначала нужен движок Vox.",
     "The GPU environment is not installed — the Vox engine is required first."),
    ("Vox Turbo не удалось загрузить", "Vox Turbo failed to load"),
    ("Vox Turbo не удалось загрузить — проверь видеопамять и видеокарту",
     "Vox Turbo failed to load — check your video memory and graphics card"),
    ("Vox Turbo нужен NVIDIA GPU с 12+ ГБ видеопамяти.",
     "Vox Turbo requires an NVIDIA GPU with at least 12 GB of VRAM."),
    ("Vox Turbo вернул пустой фрагмент", "Vox Turbo returned an empty clip"),
    ("Движок Vox не загружен", "The Vox engine is not loaded"),
    ("Установка Vox Turbo", "Installing Vox Turbo"),
    ("Устанавливается быстрый движок", "Installing the fast engine"),
    ("Ставлю nano-vllm-voxcpm, triton и flash_attn (≈300 МБ)...",
     "Installing nano-vllm-voxcpm, triton and flash_attn (~300 MB)..."),
    ("⚙ Настройки Vox", "⚙ Vox settings"),
    ("⚙ Настройки Vox · Vox Turbo", "⚙ Vox settings · Vox Turbo"),
    ("⚙ Настройки Vox · Vox Classic", "⚙ Vox settings · Vox Classic"),
    ("Настройки Vox", "Vox settings"),
    ("Vox Turbo установлен ✅", "Vox Turbo installed ✅"),
    ("Не вышло: ", "It failed: "),
    ("Варианты движка Vox — общая среда, веса и голоса. Turbo быстрее на ~50%; Vox Tiny — русская сборка; обычный — универсальный.",
     "Vox engine variants share the runtime, weights and voices. Turbo is ~50% faster; Vox Tiny is a Russian build; the regular one is universal."),
    ("маленькая русская модель (4 ГБ)",
     "small Russian model (4 GB)"),
    ("Скачиваю Vox Tiny, ≈3 ГБ…", "Downloading Vox Tiny, ~3 GB…"),
    ("Vox Tiny установлен ✅", "Vox Tiny installed ✅"),
    ("Установка ", "Installing "),
    ("⚙ Настройки Vox · Vox Tiny", "⚙ Vox settings · Vox Tiny"),
    ("быстрее на ~50% · нужно 12 ГБ видеопамяти",
     "~50% faster · needs 12 GB of video memory"),
    ("Убрать ударение", "Remove stress"),
    ("✅ Ударение убрано", "✅ Stress mark removed"),
    ("Выделите слово в тексте и нажмите «Ударение»", "Select a word and press “Stress”"),
    ("🎭  Добавить эмоции", "🎭  Add emotions"),
    ("Вставить строку выше", "Insert line above"),
    ("✏ Вставлена пустая строка", "✏ Empty line inserted"),
    ("Озвучить этот фрагмент", "Voice this fragment"),
    ("Образец голоса", "Voice sample"),
    ("Общая громкость голоса", "Overall voice volume"),
    ("Общая громкость", "Overall volume"),
    ("итог", "total"),
    ("голос", "voice"),
    ("персонаж", "character"),
    ("эмоция", "emotion"),
    ("предел", "limit"),
    ("образец этой эмоции не записан — меняется общая громкость персонажа",
     "no sample for this emotion — the character's overall volume changes"),
    ("Список эмоций прокручивается; свою впишите в пустую строку внизу.",
     "The emotion list scrolls; add your own in the empty row at the bottom."),
    ("Собрать книгу из озвученного", "Assemble book from voiced"),
    ("Книга собрана из озвученных фрагментов", "Book assembled from voiced fragments"),
    ("Удалить фрагмент", "Delete fragment"),
    ("Удалить?", "Delete?"),
    ("Фрагмент удалён", "Fragment deleted"),
    ("Эмоции ставятся на Vox и Qwen. Переключите движок в карточке «ОЗВУЧКА».",
     "Emotions work on Vox and Qwen. Switch the engine in the “VOICE” card."),
    ("Синтезировать все", "Synthesise all"),
    ("Светлая", "Light"),
    ("Тёмная", "Dark"),
    ("Записать все", "Record all"),
    ("Записать все эмоции", "Record all emotions"),
    ("Синтезировать все эмоции этого голоса?", "Synthesise every emotion of this voice?"),
    ("эмоций подряд — это займёт время.", "emotions in a row — this will take a while."),
    ("Записано эмоций", "Emotions recorded"),
    ("с ошибкой", "failed"),
    ("образца нет — запишите голос в карточке «ОЗВУЧКА»",
     "no sample — record the voice in the “VOICE” card"),
    ("Изменить громкость…", "Change volume…"),
    ("Изменить громкость", "Change volume"),
    ("Без эмоции", "No emotion"),
    ("Громкость реплики (как ползунок эмоции)", "Fragment volume (same as the emotion slider)"),
    ("тише", "quieter"), ("громче", "louder"), ("Сброс", "Reset"),
    ("Видеопамять", "VRAM"),
    ("Память (ОЗУ)", "RAM"),
    ("ГБ", "GB"),
    ("0 ток. · VRAM ≈ 0 · ОЗУ ≈ 0 ГБ", "0 tok. · VRAM ≈ 0 · RAM ≈ 0 GB"),
    ("0 ток. · ОЗУ ≈ 0 ГБ", "0 tok. · RAM ≈ 0 GB"),
    ("обычный вариант — достаточно 8 ГБ видеопамяти",
     "the regular variant — 8 GB of video memory is enough"),
    ("(работает)", "(running)"),
    ("Переключить на него", "Switch to it"),
    ("⚠ Vox — от 8 ГБ · Vox Tiny и Vox EN/中文 — лёгкие (4 ГБ) · Vox Turbo — от 12 ГБ",
     "⚠ Vox needs 8+ GB · Vox Tiny and Vox EN/中文 are light (4 GB) · Vox Turbo needs 12+ GB"),
    ("Первая фраза Turbo ~15–25 с (прогрев графического ядра), дальше — быстро",
     "The first Turbo phrase takes ~15-25 seconds (GPU warm-up); after that it is fast"),
    ("⏳ Загрузка Vox Turbo (веса ~5 ГБ)...", "⏳ Loading Vox Turbo (~5 GB of weights)..."),
    ("⏳ Загрузка Vox (веса ~5 ГБ)...", "⏳ Loading Vox (~5 GB of weights)..."),
    ("✅ Vox Turbo готов (GPU)", "✅ Vox Turbo is ready (GPU)"),
    ("✅ Vox готова (GPU)", "✅ Vox is ready (GPU)"),
    ("❌ Vox Turbo недоступен", "❌ Vox Turbo is unavailable"),
    ("❌ Vox недоступна", "❌ Vox is unavailable"),
    ("Движок: Vox Turbo (GPU).", "Engine: Vox Turbo (GPU)."),
    ("Движок: Vox (GPU).", "Engine: Vox (GPU)."),
    ("⏳ Загрузка весов VoxCPM2 (~5 ГБ)...", "⏳ Downloading VoxCPM2 weights (~5 GB)..."),
    ("⏳ Загрузка Vox Turbo (GPU)...", "⏳ Loading Vox Turbo (GPU)..."),
]


# ── Чанки, окна контекста, память со знаками (09.11.26)
_PAIRS += [
    ("Чанки", "Chunks"),
    ("Разбить на чанки", "Split into chunks"),
    ("1. Модель для анализа — можно поставить все три или минимум одну; сборка "
     "для видеокарты — обязательная часть программы",
     "1. Analysis model — you can install all three or at least one; the GPU build "
     "is a required part of the program"),
    ("Отметьте минимум одну модель для анализа", "Select at least one model for analysis"),
    ("Мало контекста", "Not enough context"),
    ("Эмоции добавлены", "Emotions added"),
    ("8,192 ток. (≈13,305 знаков) · VRAM ≈ 3.2 · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. (≈13,305 chars) · VRAM ≈ 3.2 · RAM ≈ 3.2 GB"),
    ("8,192 ток. (≈13,305 знаков) · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. (≈13,305 chars) · RAM ≈ 3.2 GB"),
    # короткий формат 17.11.26 («зн.» вместо «знаков») — чтобы строка влезала
    # в одну линию карточки 324 px; каркас `_shape` должен узнаваться и в EN
    ("8,192 ток. (≈13,305 зн.) · VRAM ≈ 3.2 · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. (≈13,305 ch.) · VRAM ≈ 3.2 · RAM ≈ 3.2 GB"),
    ("8,192 ток. (≈13,305 зн.) · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. (≈13,305 ch.) · RAM ≈ 3.2 GB"),
    # 17.11.26: лимиты при включённых «Чанках» — контекст × число частей
    ("8,192 ток. ×4 · ≈59,000 зн. · VRAM ≈ 3.2 · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. ×4 · ≈59,000 ch. · VRAM ≈ 3.2 · RAM ≈ 3.2 GB"),
    ("8,192 ток. ×4 · ≈59,000 зн. · ОЗУ ≈ 3.2 ГБ",
     "8,192 tok. ×4 · ≈59,000 ch. · RAM ≈ 3.2 GB"),
    # Vox EN/中文 — базовая VoxCPM-0.5B, только английский и китайский (08.12.26)
    ("только английский и китайский (4 ГБ)",
     "English and Chinese only (4 GB)"),
    ("Базовая VoxCPM-0.5B: только английский и китайский",
     "Base VoxCPM-0.5B: English and Chinese only"),
    ("Скачиваю Vox EN/中文, ≈1,6 ГБ…", "Downloading Vox EN/中文, ~1.6 GB…"),
    ("Vox EN/中文 установлен ✅", "Vox EN/中文 installed ✅"),
    ("Vox EN/中文 не установлен: ", "Vox EN/中文 was not installed: "),
    ("Vox EN/中文 — английский и китайский", "Vox EN/中文 — English and Chinese"),
    ("Не хватает памяти видеокарты. Включите «Чанки» в карточке «МОДЕЛЬ ИИ» "
     "и разделите текст на части — так нужно меньше памяти. Или уменьшите «Контекст» ползунком.",
     "Not enough video memory. Turn on “Chunks” in the “AI MODEL” card and split the text "
     "into parts — that needs less memory. Or lower the “Context” slider."),
    ("Анализ нейросетью… чанк 2 из 4", "Neural analysis… chunk 2 of 4"),
]

# —— память: озвучка уступает место модели ИИ + поле числа чанков + «по главам» (10.11.26)
_PAIRS += [
    ("по главам", "by chapters"),
    ("По главам", "By chapters"),
    ("Ни одной главы в тексте не найдено — разбиваю по числу чанков.",
     "No chapter found in the text — splitting by the chunk count instead."),
    ("Глав слишком много (больше 400) — разбиваю по числу чанков.",
     "Too many chapters (over 400) — splitting by the chunk count instead."),
    ("Ждём конец озвучки…", "Waiting for the speech to finish…"),
    ("⏳ Загрузка голоса…", "⏳ Loading the voice…"),
    ("По главам: частей 3", "By chapters: 3 parts"),
    # ---- «Книга по голосам» (14.11.26) ----
    ("📖  Книга по голосам", "📖  Book by voices"),
    ("Голоса персонажей", "Character voices"),
    ("По умолчанию", "Default"),
    ("Нейросетью", "With AI"),
    ("↻ Разметить заново", "↻ Re-split"),
    ("✨ Разметить голоса нейросетью", "✨ Mark up voices with AI"),
    ("Это не персонаж", "This is not a character"),
    ("▶ Прослушать голос", "▶ Listen to the voice"),
    ("Ударения персонажа", "Character stress"),
    ("Ударение для персонажа…", "Stress for the character…"),
    ("Ударение запоминается для этого персонажа и звучит во всём его тексте.",
     "The stress is remembered for this character and applies to all of their text."),
    ("Например: замок", "For example: zamok"),
    ("Пока пусто — впишите слово выше.", "Empty so far — type a word above."),
    ("✅ Ударение запомнено", "✅ Stress saved"),
    ("Ударение убрано", "Stress removed"),
    ("Щёлкните слово в тексте книги, где нужно ударение, и снова откройте это меню.",
     "Click a word in the book text where the stress is needed, then open this menu again."),
    ("Голос", "Voice"),
    ("🚫 Не персонаж: ", "🚫 Not a character: "),
    ("Имя можно править прямо в тексте: «Имя: фраза». "
     "Озвучка идёт по репликам выбранными голосами.",
     "Fix any name right in the text: “Name: phrase”. "
     "Voice-over goes line by line with the chosen voices."),
    ("Сначала вставьте книгу или текст.", "Insert a book or text first."),
    ("Не удалось разобрать текст на реплики.", "Could not split the text into lines."),
    ("📖 Список персонажей обновлён", "📖 The character list has been updated"),
    ("📖 Режим книги выключен", "📖 Book mode is off"),
    ("📖 Режим «Книга по голосам»: вставьте книгу — размечу по персонажам",
     "📖 Book mode: insert a book — I will split it by characters"),
    ("📖 Текст уже размечен — выбирайте голоса слева",
     "📖 The text is already marked up — pick voices on the left"),
    ("Разметка книги пустая — проверьте текст «Имя: фраза».",
     "The book markup is empty — check the “Name: phrase” lines."),
    ("⏹ Разметка отменена", "⏹ Markup cancelled"),
    ("❌ Разметка нейросетью не удалась", "❌ AI markup failed"),
    ("Нейросеть вернула пустой результат.", "The model returned an empty result."),
    ("⏳ Разметка по персонажам…", "⏳ Splitting by characters…"),
    ("⏳ Разметка нейросетью…", "⏳ AI markup…"),
    ("Книга по голосам", "Book by voices"),
]


# ── Словари переводов собираются ЗДЕСЬ — ПОСЛЕ всех `_PAIRS +=` (в т.ч. поздних
# фич): если строить раньше, пары из поздних блоков остаются «немыми».
# Подсказка в карточке «Озвучка» собирается строкой из трёх частей — без этой пары
# в английском интерфейсе она оставалась русской (нашёл на снимке для лендинга 15.11.26).
_PAIRS += [("⚠ Vox — от 8 ГБ видеопамяти · Vox Turbo — от 12 ГБ",
            "⚠ Vox needs 8 GB of VRAM · Vox Turbo needs 12 GB")]
# ── Подписи редизайна 2.1 (рейка, инспектор, библиотека, плеер) ──
_PAIRS += [
    ('Длина', 'Length'),
    ('Своя', 'Custom'),
    ('слов', 'words'),
    ('Источник', 'Source'),
    ('Модель анализа', 'Analysis model'),
    ('Поиск по текстам · Ctrl K', 'Search texts · Ctrl K'),
    ('Статьи', 'Articles'),
    ('Книги', 'Books'),
    ('Заметки', 'Notes'),
    ('Пока пусто', 'Empty for now'),
    ('Разберите текст — он появится здесь', 'Analyse a text — it will appear here'),
    ('текст', 'text'),
    ('текста', 'texts'),
    ('текстов', 'texts'),
    ('Сегодня', 'Today'),
    ('Вчера', 'Yesterday'),
    ('Открыть', 'Open'),
    ('Озвучить заново', 'Voice again'),
    ('Удалить из библиотеки', 'Remove from library'),
    ('Фокус: Esc — выйти, Ctrl+B — панели', 'Focus: Esc to exit, Ctrl+B for panels'),
    ('Фокус: Ctrl+B', 'Focus: Ctrl+B'),
    ('Новое', 'New'),
    ('Голоса', 'Voices'),
    ('Модели', 'Models'),
    ('Без названия', 'Untitled'),
    ('Ссылка на статью или видео', 'Article or video link'),
    ('Сжатие', 'Compression'),
    ('Текст', 'Text'),
    ('Длина и сжатие', 'Length & compression'),
]

# Подписи 2.1, которых не было в словаре (добавлены безусловно — их не нашли
# автоматической проверкой, т.к. слова встречались внутри длинных фраз).
_PAIRS += [
    ("Библиотека", "Library"),
    ("Новый текст", "New text"),
    ("Все", "All"),
    ("Готов к озвучке", "Ready to voice"),
]

# ── Мастер настройки в дизайне макета 2.1 (Ярослав, 16.11.26): шаг 1 — модели
# анализа, шаг 2 — модели озвучки; подписи строк-опций, шагов и подвала.
_PAIRS += [
    ("Модели для анализа", "Analysis models"),
    ("Локальная ИИ-модель", "Local AI model"),
    ("Модели для озвучки", "Voice models"),
    ("Движки голоса", "Voice engines"),
    ("Без модели анализа не работают пересказ, перевод и разметка эмоций. "
     "Можно поставить несколько — рабочую выберете в главном окне.",
     "Without an analysis model there is no summarising, translation or emotion "
     "marking. You can install several — pick the working one in the main window."),
    ("Движки синтеза речи и их требования к видеопамяти. Можно поставить "
     "несколько и переключаться в главном окне.",
     "Speech engines and their VRAM requirements. You can install several and "
     "switch between them in the main window."),
    ("пересказ, перевод, разметка эмоций", "summaries, translation, emotion markers"),
    ("CPU или GPU", "CPU or GPU"),
    ("Piper — очень быстро", "Piper — very fast"),
    ("без", "no"),
    ("видеокарты", "video card"),
    ("Ирина и Руслан, работает на процессоре", "Irina and Ruslan, runs on the CPU"),
    ("≈126 МБ", "≈126 MB"),
    ("Vox — качественно (рекомендуется)", "Vox — quality (recommended)"),
    ("Клон голоса по образцу 5–15 секунд, 26 эмоций",
     "Voice clone from a 5–15 second sample, 26 emotions"),
    ("≈4,5 ГБ", "≈4.5 GB"),
    ("8 ГБ VRAM", "8 GB VRAM"),
    ("Vox Turbo — на 50% быстрее", "Vox Turbo — 50% faster"),
    ("Те же веса, быстрый движок: примерно на 50% быстрее",
     "Same weights, fast engine: about 50% faster"),
    ("те же веса", "same weights"),
    ("12 ГБ VRAM", "12 GB VRAM"),
    ("Vox Tiny — только один русский голос", "Vox Tiny — one Russian voice only"),
    ("Маленькая русская модель (4 ГБ)",
     "Small Russian model (4 GB)"),
    ("≈3 ГБ", "≈3 GB"),
    ("4 ГБ VRAM", "4 GB VRAM"),
    ("Qwen3-TTS 1.7B — выразительный", "Qwen3-TTS 1.7B — expressive"),
    ("Клон голоса по образцу и дизайн голоса по описанию",
     "Voice clone from a sample and voice design from a description"),
    ("≈13,5 ГБ", "≈13.5 GB"),
    ("6–8 ГБ VRAM", "6–8 GB VRAM"),
    ("Qwen3-TTS 0.6B — лёгкий", "Qwen3-TTS 0.6B — light"),
    ("Лёгкая модель: клон голоса по образцу", "Light model: voice clone from a sample"),
    ("≈5 ГБ", "≈5 GB"),
    ("УЖЕ ЕСТЬ", "INSTALLED"),
    ("ГБ видеопамяти", "GB of video memory"),
    ("ВЫБРАНО", "SELECTED"),
    ("Обновление программы", "Program update"),
    ("Версия и обновления", "Version and updates"),
    ("Проверить обновления", "Check for updates"),
    ("Проверяю…", "Checking…"),
    ("Смотрю GitHub…", "Looking at GitHub…"),
    ("Скачать обновление", "Download update"),
    ("Поблагодарить автора", "Thank the author"),
    ("Поблагодарить", "Say thanks"),
    ("Сборка", "Build"),
    ("Папка", "Folder"),
    ("У вас последняя версия", "You have the latest version"),
    ("Доступна версия", "Version available"),
    ("открыть страницу загрузки", "open the download page"),
    ("Обновления ставятся с GitHub: ", "Updates come from GitHub: "),
    ("Релизов на GitHub пока нет", "No GitHub releases yet"),
    ("Нет связи с GitHub: ", "No connection to GitHub: "),
    ("ШАГ 1 ИЗ 3", "STEP 1 OF 3"),
    ("ШАГ 2 ИЗ 3", "STEP 2 OF 3"),
    ("ШАГ 3 ИЗ 3", "STEP 3 OF 3"),
    ("ШАГ 1 ИЗ 2", "STEP 1 OF 2"),
    ("ШАГ 2 ИЗ 2", "STEP 2 OF 2"),
    ("Всё можно изменить позже.", "Everything can be changed later."),
    ("Настройки → Модели и голоса.", "Settings → Models and voices."),
    ("Всё считается на этом компьютере. Ни одна строка не уходит в сеть.",
     "Everything runs on this computer. Not a single line goes online."),
    ("можно свернуть — докачается", "you can minimise — it keeps downloading"),
    ("Загрузка", "Downloading"),
    ("Установка…", "Installing…"),
    ("Пропустить", "Skip"),
    ("Назад", "Back"),
    ("Далее", "Next"),
    ("Установить выбранное", "Install selected"),
    ("Видеокарта не найдена", "Graphics card not found"),
    ("нет видеокарты — Vox и Qwen недоступны",
     "no graphics card — Vox and Qwen are unavailable"),
    ("Отметьте минимум одну модель для анализа", "Tick at least one analysis model"),
    ("Модель анализа не докачалась — попробуйте ещё раз",
     "The analysis model did not finish downloading — try again"),
    ("Установка завершена — можно работать", "Installation complete — you can work"),
    ("Установка прервана — продолжите позже", "Installation stopped — continue later"),
    ("GPU-среда не установлена: ", "GPU runtime not installed: "),
    # ---- панель «Голоса» (16.11.26) ----
    ("голосов", "voices"),
    ("встроенный", "built-in"),
    ("свой", "custom"),
    # ---- панель «Модель ИИ» (16.11.26) ----
    ("Выбрать", "Select"),
    ("✓ Выбрана", "✓ Selected"),
    ("Папка", "Folder"),
    ("Установлено", "Installed"),
    ("не скачана", "not downloaded"),
    ("Своя модель", "Own model"),
    ("Модели на Hugging Face", "Models on Hugging Face"),
    ("на диске", "on disk"),
    ("Подготовка…", "Preparing…"),
    ("Уже идёт загрузка", "A download is already running"),
    ("Открыть папку с моделями", "Open the models folder"),
    ("Страница модели на Hugging Face", "Model page on Hugging Face"),
    ("Модель ИИ: выберите модель для анализа", "AI model: pick a model for the analysis"),
    ("Добавить .gguf с диска", "Add a .gguf from disk"),
    ("папка", "folder"),
    ("в папке models_llm", "in models_llm"),
    ("вне папки", "outside the folder"),
    ("Озвучивать сразу", "Speak right after"),
    ("Ссылка или текст", "Link or text"),
    ("свой образец", "custom sample"),
    ("эмоц.", "emot."),
    ("зн. образца", "chars in sample"),
    ("громкость", "volume"),
    ("Записать свой голос", "Record your voice"),
    ("Изменить", "Edit"),
    ("Прослушать голос", "Listen to the voice"),
    ("промпт", "prompt"),
    ("промпт описания голоса", "voice description prompt"),
    ("образца нет — запишите голос", "no sample — record a voice"),
    ("Стоп", "Stop"),
    ("Полный вид", "Full view"),
    ("Выйти из фокуса", "Exit focus"),
    ("Голоса: выберите голос для движка", "Voices: pick a voice for the engine"),
    ("Скачивание", "Download"),
    ("Скачивается", "Downloading"),
    ("среда и пакеты", "environment and packages"),
    ("МБ/с", "MB/s"),
    ("Скачается с интернета один раз — прогресс, скорость и остаток появятся внизу окна.",
     "Downloaded from the internet once — progress, speed and time left appear at the bottom of the window."),
    ("Движки большие (3–13,5 ГБ) и скачиваются один раз. У Vox отдельно качается torch ≈2,4 ГБ — внизу видно, что именно и сколько осталось.",
     "The engines are large (3–13.5 GB) and downloaded once. Vox also downloads torch (~2.4 GB) separately — the window shows what is being fetched and how much is left."),
]

TR_RU_EN = dict(_PAIRS)
_XLAT_EXTRA = {
    "🔊 Громкость эмоции": "🔊 Emotion volume",
    "Qwen (GPU)": "Qwen (GPU)",
    "⚠ Qwen требует видеокарту с 6 ГБ видеопамяти": "⚠ Qwen requires a GPU with 6 GB of VRAM",
    "✨ Дизайн голоса": "✨ Design voice",
    "Моделирую голос…": "Designing the voice…",
    "Опиши голос по-английски: описание тембра на\n"
    "английском модель понимает надёжнее всего.\n"
    "Речь при этом будет по-русски — язык он берёт из текста.\n"
    "Тембр каждый раз чуть разный: сравни 2–3 варианта.":
        "Describe the voice in English — the model follows English\n"
        "voice descriptions most reliably.\n"
        "The speech itself will still be Russian: the language comes from the text.\n"
        "The timbre varies slightly each time: compare 2–3 takes.",
    "Формулировка вставлена — можно поправить самому.":
        "Wording inserted — feel free to edit it.",
    "выбери голос или запиши новый": "pick a voice or record a new one",
    "пустой слот — нажми «+», чтобы записать или смоделировать голос":
        "empty slot — tap «+» to record or design a voice",
    "клон по образцу записи": "clone from a recorded sample",
    "VoxCPM2 недоступна — проверь видеокарту и видеопамять.":
        "VoxCPM2 is unavailable — check your graphics card and VRAM.",
    "⚙ Настройки Qwen": "⚙ Qwen settings",
    "Дизайн голоса": "Voice design",
    "Настройки Qwen3-TTS": "Qwen3-TTS settings",
    "Движок Qwen": "Qwen engine",
    "Пакет qwen-tts не установлен — движок Qwen недоступен.":
        "The qwen-tts package is not installed — the Qwen engine is unavailable.",
    "Пакет qwen-tts не установлен.": "The qwen-tts package is not installed.",
    "GPU-среда для Qwen (≈2,5 ГБ)…": "GPU environment for Qwen (≈2.5 GB)…",
    "GPU-среда не установлена: ": "GPU environment not installed: ",
    "Пакет Qwen3-TTS (≈30 МБ)…": "Qwen3-TTS package (≈30 MB)…",
    "3. Голосовой движок Qwen3-TTS — клон голоса по образцу и дизайн голоса по описанию, обе версии можно поставить вместе":
        "3. Qwen3-TTS voice engine — voice cloning from a sample and voice design from a description; both versions can be installed together",
    "0.6B — лёгкий (≈5 ГБ), клон голоса по образцу; нужно 4 ГБ видеопамяти":
        "0.6B — lightweight (≈5 GB), cloning from a sample; needs 4 GB VRAM",
    "1.7B — качество выше (≈13,5 ГБ), клон голоса и «Дизайн голоса» (моделирование по описанию); нужно 6–8 ГБ":
        "1.7B — higher quality (≈13.5 GB), cloning plus \u201cVoice Design\u201d (design from a description); needs 6\u20138 GB VRAM",
    "Движок 0.6B — клон по образцу, нужно 4 ГБ (≈5 ГБ)":
        "Engine 0.6B — cloning from a sample, needs 4 GB (≈5 GB)",
    "Движок 1.7B — клон + дизайн голоса по промту, нужно 6–8 ГБ (≈13,5 ГБ)":
        "Engine 1.7B — cloning + voice design from a prompt, needs 6\u20138 GB (≈13.5 GB)",
    "Пакет Qwen3-TTS": "Qwen3-TTS package",
    "Пакет qwen-tts не установлен: ": "The qwen-tts package failed to install: ",
    "Пакет qwen-tts не установлен. Скачать и установить его? (≈30 МБ)":
        "The qwen-tts package is not installed. Download and install it? (≈30 MB)",
    "✅ Пакет Qwen3-TTS установлен.": "✅ The Qwen3-TTS package is installed.",
    "Пакет qwen-tts не установлен — движок Qwen недоступен. Сначала нужна GPU-среда (движок Vox или первичная установка).":
        "The qwen-tts package is not installed — the Qwen engine is unavailable. "
        "First install the GPU environment (Vox engine or first-run setup).",
    "GPU-среда не установлена — сначала нужен движок Vox.":
        "The GPU environment is not installed — install the Vox engine first.",
    "Qwen3-TTS: модели на месте.": "Qwen3-TTS: models are in place.",
    "Qwen3-TTS: модели не скачаны — докачает при озвучке.":
        "Qwen3-TTS models are not downloaded — they will download when voicing.",
    "✅ Модели Qwen3-TTS скачаны.": "✅ Qwen3-TTS models downloaded.",
    "Заполни описание голоса и текст.": "Fill in the voice description and the text.",
    "Модель дала тишину — переформулируй описание.":
        "The model produced silence — rephrase the description.",
    "Готово — слушаю. Нравится — жми «Сохранить».":
        "Done — playing. If you like it, press “Save”.",
    "Сначала прослушай вариант.": "Listen to a take first.",
    "✅ Голос сохранён в списке — работает как клон.":
        "✅ Voice saved in the list — it works like a clone.",
    "Генерирую голос…": "Generating the voice…",
    "Текст прослушки": "Preview text",
    "Имя голоса в списке": "Voice name in the list",
    "🔊 Сгенерировать и послушать": "🔊 Generate and listen",
    "💾 Сохранить": "💾 Save",
    "Закрыть": "Close",
    "Устройство": "Device",
    "Точность": "Precision",
    "Язык": "Language",
    "Фиксированное зерно": "Fixed seed",
    "Зерно (0 — каждый дуб новый)": "Seed (0 — new seed for every take)",
    "Максимум токенов на фразу": "Max tokens per phrase",
    "Освобождать память после озвучки": "Free memory after voicing",
    "✅ Настройки Qwen сохранены.": "✅ Qwen settings saved.",
    "📥 Скачать модели Qwen": "📥 Download Qwen models",
    "Освободить память GPU": "Free GPU memory",
    # передача образца Qwen в список голосов Vox (просьба Ярослава, 09.11.26)
    "Передать в Вокс": "Send to Vox",
    "У голоса нет образца — сначала запишите его.":
        "This voice has no sample — record one first.",
    "Не удалось скопировать образец": "Failed to copy the sample",
    "✅ Образец передан в Вокс — он появился в списке голосов Vox.":
        "✅ Sample sent to Vox — it now appears in the Vox voice list.",
}
TR_RU_EN.update(_XLAT_EXTRA)
# ОБРАТНАЯ сторона тоже обязательна: без неё строки, созданные по-английски
# (подсказка движка, кнопки Qwen), при переключении на русский остаются
# «без перевода» — в EN→RU их не было вовсе (жалоба Ярослава, 09.11.26)
TR_EN_RU = {en: ru for ru, en in _PAIRS}
TR_EN_RU.update({en: ru for ru, en in _XLAT_EXTRA.items()})

TR_RU_EN_T = {}
TR_EN_RU_T = {}
for _ru, _en in _PAIRS + list(_XLAT_EXTRA.items()):
    _sh_ru, _v_ru = _shape(_ru)
    _sh_en, _v_en = _shape(_en)
    if _sh_ru == _sh_en and _v_ru == _v_en:
        continue
    if len(_sh_en.split("#")) - 1 == len(_v_ru):
        TR_RU_EN_T.setdefault(_sh_ru, (_sh_en, len(_v_ru)))
    if len(_sh_ru.split("#")) - 1 == len(_v_en):
        TR_EN_RU_T.setdefault(_sh_en, (_sh_ru, len(_v_en)))


def _tr(text, _deep=0):
    """Строка интерфейса на текущем языке: есть перевод — берёт его, иначе — как есть."""
    if not isinstance(text, str) or not text.strip():
        return text
    if UI_LANG == "en":
        table, ttable = TR_RU_EN, TR_RU_EN_T
    else:
        table, ttable = TR_EN_RU, TR_EN_RU_T
    hit = table.get(text)
    if hit is not None:
        return hit
    shape, vals = _shape(text)
    tgt, need = ttable.get(shape, (None, 0))
    if tgt is not None:
        if len(vals) != need:
            return _fill(tgt, [])
        return _fill(tgt, [_tr_val(v) for v in vals])
    if _deep < 2:                      # обёртку можно снять дважды: «Ошибка: …: …»
        for pre_ru, pre_en in _PREFIX_PAIRS:
            want, rep = (pre_ru, pre_en) if UI_LANG == "en" else (pre_en, pre_ru)
            if text.startswith(want):
                return rep + _tr(text[len(want):], _deep + 1)
    return text


def _lang_optmenu(om):
    """Список выбора: показываем значение на языке интерфейса, внутри — исходное."""
    try:
        lab = getattr(om, "_text_label", None)
        if lab is not None:
            # в списке голосов get() отдаёт имя файла — показываем красивое
            lab.configure(text=_tr(_voice_pretty(om.get())))
    except Exception:
        pass
    dm = getattr(om, "_dropdown_menu", None)
    if dm is not None:
        try:
            # для списка голосов cget("values") отдаёт имена файлов,
            # а показывать надо EN-Ryan-high → берём отображаемый список
            disp = list(getattr(om, "_values", None) or om.cget("values"))
            for i, val in enumerate(disp):
                dm.entryconfigure(i, label=_tr(val))
        except Exception:
            pass


_om_set_orig = ctk.CTkOptionMenu.set


def _om_set_lang(self, value):
    _om_set_orig(self, value)
    _lang_optmenu(self)


ctk.CTkOptionMenu.set = _om_set_lang

_om_ddc_orig = ctk.CTkOptionMenu._dropdown_callback


def _om_ddc_lang(self, value):
    _om_ddc_orig(self, value)
    _lang_optmenu(self)


ctk.CTkOptionMenu._dropdown_callback = _om_ddc_lang

_om_conf_orig = ctk.CTkOptionMenu.configure


def _om_conf_lang(self, require_redraw=False, **kwargs):
    _om_conf_orig(self, require_redraw, **kwargs)
    if "values" in kwargs:
        _lang_optmenu(self)


ctk.CTkOptionMenu.configure = _om_conf_lang


def _apply_lang(root):
    """Обходит виджеты окна и ставит надписи на текущий язык интерфейса.

    Списки выбора (модели, голоса, уровни сжатия) не переводятся: их значения
    хранятся в настройках и служат ключами.
    """
    stack = [root]
    while stack:
        w = stack.pop()
        if getattr(w, "_no_auto_tr", False):
            # помечено «не переводить»: сам виджет и всё ВНУТРИ него не трогаем —
            # у CTk-компонентов внутри живёт свой tkinter.Label, обход заходил в него
            continue
        try:
            stack.extend(w.winfo_children())
        except Exception:
            pass
        if not isinstance(w, (ctk.CTkOptionMenu, ctk.CTkComboBox)):
            for attr in ("text", "placeholder_text"):
                try:
                    cur = w.cget(attr)
                except Exception:
                    continue
                if isinstance(cur, str) and cur:
                    new = _tr(cur)
                    if new != cur:
                        try:
                            w.configure(**{attr: new})
                        except Exception:
                            pass
        if isinstance(w, ctk.CTkOptionMenu):
            _lang_optmenu(w)
        if isinstance(w, ctk.CTkTextbox) and not getattr(w, "_no_auto_tr", False):
            try:
                cur = w.get("1.0", "end-1c")
                new = _tr(cur)
                if new != cur:
                    state = w.cget("state")
                    w.configure(state="normal")
                    w.delete("1.0", "end")
                    w.insert("1.0", new)
                    w.configure(state=state)
            except Exception:
                pass
        if isinstance(w, tk.Menu):
            try:
                last = w.index("end")
                last = int(last) if last is not None else -1   # пустое меню отдаёт None
            except Exception:
                last = -1
            for i in range(last + 1):
                try:
                    lab = w.entrycget(i, "label")
                    new = _tr(lab)
                    if new != lab:
                        w.entryconfigure(i, label=new)
                except Exception:
                    continue
        if isinstance(w, ctk.CTkToplevel):
            try:
                t = w.title()
                new = _tr(t)
                if t and new != t:
                    w.title(new)
            except Exception:
                pass


class _TrDialogs:
    """Стандартные окна Windows: заголовок и текст — на выбранном языке интерфейса."""

    def __init__(self, mod):
        self._mod = mod

    def __getattr__(self, name):
        fn = getattr(self._mod, name)

        def wrapper(*args, **kwargs):
            args = [_tr(a) if isinstance(a, str) else a for a in args]
            for key in ("title", "message"):
                if isinstance(kwargs.get(key), str):
                    kwargs[key] = _tr(kwargs[key])
            # подписи типов файлов в окне выбора ("Документы", "Модель GGUF")
            fts = kwargs.get("filetypes")
            if isinstance(fts, (list, tuple)):
                kwargs["filetypes"] = [
                    (_tr(label), pat) if isinstance(label, str) else (label, pat)
                    for label, pat in fts
                ]
            return fn(*args, **kwargs)
        return wrapper


_TK_MESSAGEBOX = messagebox
_TK_FILEDIALOG = filedialog
messagebox = _TrDialogs(_TK_MESSAGEBOX)
filedialog = _TrDialogs(_TK_FILEDIALOG)
# ===================================================================


try:                            # drag&drop документов с рабочего стола (tkdnd)
    from tkinterdnd2 import TkinterDnD, DND_FILES
    # DnDWrapper обязан быть ДО CTk в базовых классах: иначе его __init__
    # не вызывается в MRO и tkdnd не инициализируется (TkdndVersion = None)
    _APP_BASE = (TkinterDnD.DnDWrapper, ctk.CTk)
    _DND_OK = True
except Exception:               # tkinterdnd2 нет — окно обычное, DnD просто молчит
    _APP_BASE = (ctk.CTk,)
    _DND_OK = False


class ModernTTSApp(*_APP_BASE):
    REF_TEXT = "Привет! Это образец голоса для синтеза речи."
    ENGINE_VALUES = ["Piper (CPU)", "Vox (GPU)", "Qwen (GPU)"]
    SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
    PLACEHOLDER = ("Вставьте ссылку на статью или видео, текст — или перетащите сюда файл "
                   "(pdf, docx, epub, fb2, txt...).\n\n"
                   "Ctrl+V — вставить из буфера. Всё, что есть в этом поле, считается источником:\n"
                   "анализ пойдёт по нему, а не по ссылке.")
    PLACEHOLDER_EN = ("Paste an article or video link, text or file — or just type here.\n\n"
                      "Ctrl+V — paste from the clipboard. Whatever is in this box is the source:\n"
                      "the analysis uses it, not the link.")
    # «Без изменений»: текст идёт в озвучку дословно. Нейросеть к нему подключается
    # только ради постановки эмоций — тогда она не трогает текст, а лишь ставит маркеры.
    NO_PROCESS = "Без изменений"
    PRESET_VALUES = ["Только суть (10%)", "Очень кратко (30%)", "Кратко (50%)", "Подробно (80%)",
                     "Речь для озвучки (100%)", "Перевод на английский (100%)", NO_PROCESS]
    # Доля исходного объёма для каждого пресета (жёсткий лимит в знаках)
    PRESET_RATIOS = {
        "Только суть (10%)": 0.10,
        "Очень кратко (30%)": 0.30,
        "Кратко (50%)": 0.50,
        "Подробно (80%)": 0.80,
    }
    PRESET_PROMPTS_RU = {
        "Только суть (10%)":
            "Оставь только главную мысль текста — одно-два коротких предложения, не более 10% объёма. "
            "Отбрось примеры, второстепенные детали, повторы и оговорки. "
            "Если без имён или чисел мысль станет непонятной — сохрани их.",
        "Очень кратко (30%)":
            "Сократи текст до ~30% объёма: ключевые факты, главные аргументы и вывод. "
            "Убери примеры, пояснения, вступления и повторы, но сохрани все значимые "
            "числа, даты, имена и названия.",
        "Кратко (50%)":
            "Сократи текст примерно вдвое (~50% объёма): главные факты, аргументы и выводы "
            "вместе с ключевыми деталями, которые на них влияют. Порядок изложения — как "
            "в исходном тексте, без потери логики.",
        "Подробно (80%)":
            "Сожми текст до ~80% объёма: сохрани структуру, порядок изложения и почти все "
            "детали. Сжимай только формулировки и убирай повторы — ничего существенного "
            "не выбрасывай.",
        "Речь для озвучки (100%)":
            "Перепиши текст целиком для озвучки, сохранив весь смысл, структуру и порядок "
            "изложения. Убери только визуальный мусор: ссылки, подписи, колонтитулы, "
            "номера страниц и служебные пометки.",
        "Перевод на английский (100%)":
            "Переведи текст на английский язык. Сохрани весь смысл, структуру и порядок "
            "изложения, ничего не сокращай, не добавляй и не комментируй. Термины, имена "
            "и названия передавай так, как это принято в англоязычной литературе по теме. "
            "Верни только перевод, без пояснений и вступлений.",
        NO_PROCESS:
            "Верни этот текст дословно: не пересказывай, не сокращай, не перефразируй, "
            "не меняй порядок и формулировки. Единственная допустимая правка — расставить "
            "маркеры эмоций перед фразами, если это запрошено отдельно. Если разметка "
            "эмоциями не запрошена — верни текст без единой правки.",
    }
    # Те же промпты для английского интерфейса: ключ — название уровня, как в PRESET_VALUES
    PRESET_PROMPTS_EN = {
        "Только суть (10%)":
            "Keep only the main point of the text — one or two short sentences, no more than "
            "10% of the volume. Drop examples, secondary details, repetitions and caveats. "
            "If the point becomes unclear without names or numbers, keep them.",
        "Очень кратко (30%)":
            "Shorten the text to ~30% of its volume: the key facts, the main arguments and the "
            "conclusion. Remove examples, explanations, preambles and repetitions, but keep all "
            "significant numbers, dates, names and titles.",
        "Кратко (50%)":
            "Cut the text by about half (~50% of the volume): the main facts, arguments and "
            "conclusions together with the key details that affect them. Keep the order of "
            "presentation as in the original text, without losing the logic.",
        "Подробно (80%)":
            "Compress the text to ~80% of its volume: keep the structure, the order of "
            "presentation and nearly all the details. Compress only the wording and remove "
            "repetitions — do not drop anything significant.",
        "Речь для озвучки (100%)":
            "Rewrite the whole text for narration, keeping all of the meaning, the structure and "
            "the order of presentation. Remove only the visual clutter: links, captions, headers "
            "and footers, page numbers and notes.",
        "Перевод на английский (100%)":
            "Translate the text into English. Keep all of the meaning, the structure and the "
            "order of presentation; do not shorten, add to or comment on it. Render terms, names "
            "and titles as is customary in English-language literature on the subject. Return "
            "only the translation, without explanations or preambles.",
        NO_PROCESS:
            "Return this text verbatim: do not retell, shorten, rephrase or reorder it, and "
            "do not change its wording. The only edit allowed is placing emotion markers "
            "before phrases, if that is requested separately. If no emotion markup is "
            "requested — return the text without a single change.",
    }
    # Признаки промптов прежней версии — их заменяем актуальными по выбранному пресету
    LEGACY_PROMPTS = (
        "Передай главную мысль текста объёмом не более 10%",
        "Сократи текст до ~30% исходного объёма",
        "Сократи текст так, чтобы итоговый объём составлял около 50%",
        "Составь подробное резюме объёмом около 80%",
        "Перескажи текст полностью (100% смысла)",
    )

    @staticmethod
    def _asset_path(name):
        """Файл рядом со скриптом или внутри onefile-сборки."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, name)

    def _apply_app_icon(self):
        """Одна и та же иконка: окно, панель задач, диалоги."""
        try:
            ico = self._asset_path("app.ico")
            if not os.path.isfile(ico):
                return
            try:
                self.iconbitmap(default=ico)      # default — и для всех диалогов
            except Exception:
                self.iconbitmap(ico)
            try:
                from PIL import Image, ImageTk
                self._icon_img = ImageTk.PhotoImage(Image.open(ico).convert("RGBA").resize((256, 256)))
                self.iconphoto(True, self._icon_img)
            except Exception:
                pass
        except Exception:
            pass

    def _apply_titlebar_icon(self):
        """Значок FAIR — и в шапке окна, и в панели задач (16.11.26).

        Раньше в ICON_SMALL подставлялась картинка цвета заголовка Windows, чтобы
        скрыть старую тёмную иконку. Новая иконка (ярлык загрузки) прозрачная, без
        тёмной плашки — её видно и в шапке, и в Alt+Tab, и в панели задач.
        """
        try:
            self.update_idletasks()
            user32 = ctypes.windll.user32
            user32.LoadImageW.restype = ctypes.c_void_p
            user32.GetParent.restype = ctypes.c_void_p
            user32.GetParent.argtypes = [ctypes.c_void_p]
            user32.SendMessageW.restype = ctypes.c_void_p
            user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                            ctypes.c_void_p, ctypes.c_void_p]
            hwnd = user32.GetParent(self.winfo_id()) or self.winfo_id()
            LR_LOADFROMFILE, IMAGE_ICON, WM_SETICON = 0x0010, 1, 0x0080
            ico = self._asset_path("app.ico")            # значок приложения (как в 1.10)
            arrow = self._asset_path("titlebar_arrow.ico")  # маленькая стрелка в шапке
            if not os.path.isfile(ico):
                return
            small = user32.LoadImageW(None, arrow if os.path.isfile(arrow) else ico,
                                      IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
            big = user32.LoadImageW(None, ico, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
            if small:
                user32.SendMessageW(hwnd, WM_SETICON, 0, ctypes.c_void_p(small))
            if big:
                user32.SendMessageW(hwnd, WM_SETICON, 1, ctypes.c_void_p(big))
        except Exception as e:
            print(f"⚠️ иконка заголовка: {e}")

    def __init__(self):
        super().__init__()
        # Масштаб интерфейса — ДО первого виджета: CTk применяет scaling в момент
        # создания виджета, поэтому читаем настройку и включаем её сразу.
        self.ui_scale = self._load_ui_scale()
        self._ui_scale_eff = self._fit_ui_scale(self.ui_scale)
        if self._ui_scale_eff > UI_SCALE_MIN + 0.001:
            try:
                ctk.set_widget_scaling(self._ui_scale_eff)
            except Exception:
                pass
        if os.environ.get("FAIR_SCALE_HANDOFF") == "1":
            self.after(1500, self._takeover_mutex)
        self._upd_banner = None
        self.upd_muted = ""
        self.after(5000, self._startup_update_check)   # тихая проверка версии на GitHub
        if _DND_OK:
            # в tkinterdnd2 0.4+ миксин DnDWrapper не инициализирует tkdnd сам —
            # грузим tcl-пакет tkdnd вручную (без этого drop_target_register падает)
            try:
                from tkinterdnd2.TkinterDnD import _require
                self.TkdndVersion = _require(self)
            except Exception:
                pass
        self._apply_app_icon()
        self.after(120, self._apply_titlebar_icon)
        self.after(160, lambda: _dwm_titlebar(self))    # бумажная шапка Windows 11

        self.BASE_DIR = BASE_DIR    # общие модели/голоса — %LOCALAPPDATA%\FAIR (от 1.11)
        self.DATA_DIR = DATA_DIR    # своё состояние — %LOCALAPPDATA%\FAIR21
        self.theme = self._load_theme()

        self.title(APP_TITLE)
        # 1240 — шапка текста с кнопками («Книга по голосам», «Добавить эмоции»,
        # «Ударение», «Файл», «Очистить») влезает целиком; меньше 1180 — кнопки сжимаются
        _sc = getattr(self, "_ui_scale_eff", 1.0)
        # высота окна НЕ растёт с масштабом (просьба Ярослава): 880 всегда,
        # ширина может расти — иначе в узкую панель не влезет увеличенный текст
        _w0 = min(int(1400 * _sc), int(self.winfo_screenwidth()) - 40)
        self.geometry(f"{_w0}x880")
        self.minsize(min(int(1320 * _sc), _w0), 720)   # 2.1: рейка + инспектор + документ + библиотека
        if _sc > UI_SCALE_MIN + 0.001:
            # CTk при создании окон сбрасывает geometry к minsize — доводим размер после старта
            self.after(1200, self._apply_ui_geometry)
        self.configure(fg_color=COLOR_BG)
        self._init_fonts()

        self.tts_voice = None
        self.vox_model = None
        self.vox_name = None
        # --- Vox Turbo: быстрый вариант движка Vox (те же веса, nano-vllm) ---
        self.vox_turbo = None            # запущенный nano-сервер (держит VRAM-пул)
        self._turbo_sr = None            # частота вывода из ModelInfoResponse
        self._turbo_prompt_cache = {}    # голос -> prompt_id внутри движка
        self._turbo_ref_cache = {}       # файл эталона -> его латенты в движке
        self._turbo_loop_lock = threading.Lock()   # event loop движка — один поток в моменте
        self._vox_load_lock = threading.Lock()     # одна загрузка Vox за раз («Озвучить» ждёт фоновую, а не грузит вторую)
        self.vox_variant = "turbo"       # "turbo" | "classic" | "tiny" | "voxen" — вкладка «⚙ Vox»
        self.current_engine = "Piper"
        self.current_tts_name = None
        # --- Qwen3-TTS (третий движок) ---
        self._qwen_models = {}          # kind -> объект модели (держим в VRAM)
        self._qwen_prompt_cache = {}    # ключ голоса -> готовый промпт клона
        self._qwen_runs = 0
        self._qwen_run_seed = 0
        self.qwen_size = "1.7B"   # размер движка Qwen: "0.6B" (лёгкий) или "1.7B"
        self.qwen_cfg = {
            "device": "auto", "precision": "bf16", "language": "auto",
            "max_new_tokens": 512, "top_p": 0.9, "top_k": 50,
            "temperature": 0.8, "repetition_penalty": 1.1,
            "free_after": False,
        }
        self.speech_rate = 1.0
        self.vox_fast_var = ctk.BooleanVar(value=False)
        self._sd_stream = None

        # Воспроизведение с паузой по месту
        self._play_stream = None
        self._play_pos = 0
        self._play_paused = False
        self._play_done = True
        self._play_stop_req = False

        self.custom_voices = {}
        self.engine_voices = {}      # последний выбранный голос каждого движка
        # «Книга по голосам» (Ярослав, 14.11.26): режим, фрагменты и голоса персонажей
        self.book_mode = False
        self.book_cast = {}          # {имя персонажа: голос} — голоса ТЕКУЩЕЙ книги
        self.book_casts = {}         # {книга: {персонаж: голос}} — помним по каждой книге
        self.book_key = ""           # текущая книга (заголовок или имя файла)
        self.book_default = ""       # голос по умолчанию для новых персонажей
        self.book_items = []         # [{"speaker": имя, "text": фраза}]
        self.book_extra = []         # персонажи, добавленные вручную в этом участке
        self.book_gain = {}          # {персонаж: шаги −5…+5} — ручная громкость голоса
        self.voice_gains = {}        # {голос: шаги −5…+5} — громкость ВСЕГО голоса (14.11.26)

        self.book_not_names = {}     # {книга: [слова]}, которые НЕ персонажи (14.11.26)
        self.book_stress = {}        # {книга: {персонаж: {слово: слОво}}} — ударения (15.11.26)
        self.book_source = ""        # исходный (нерзмеченный) текст книги
        self._book_sel = None
        self._book_start = 0
        self.custom_presets = {}   # {название: {"ratio": 0.4, "prompt": "..."}} — свои уровни сжатия
        self._last_preset = "Кратко (50%)"
        self.box_is_source = False
        self.auto_play_var = ctk.BooleanVar(value=False)
        self.emo_auto_var = ctk.BooleanVar(value=False)   # «Добавить эмоции» (работает на Vox)
        self._emo_pref = False       # что выбрал пользователь, когда движок Vox
        self._emo_markers_on = False
        self.llm_gpu_var = ctk.BooleanVar(value=False)
        self.chunk_var = ctk.BooleanVar(value=False)      # «Чанки»: анализ текста по частям
        self.chunk_count_var = ctk.StringVar(value="4")   # на сколько частей делить
        self._chunk_count_ok = "4"     # последнее годное число в поле (пустое/ноль откатываем)
        self.chapters_var = ctk.BooleanVar(value=False)   # «по главам»: чанки = главы текста
        self._progress_window = None   # окно прогресса при анализе по чанкам (lo, hi)
        self._gpu_server = None
        self._gpu_server_port = None
        self._gpu_server_model = None
        self._gpu_server_ctx = None
        self._playing = False
        self._play_data = None
        self._play_sr = None
        self.cancel_event = threading.Event()

        self.llm_model = None
        self.llm_model_path = None
        self.llm_model_ctx = None
        self.is_processing = False
        self._synth_busy = False       # озвучка в своём потоке: анализ ждёт её конца перед выгрузкой
        self._analysis_thread = None
        self.tts_models = {}
        self.llm_models = {}
        self.llm_display = {}
        self.external_llms = {}  # GGUF-модели пользователя вне models_llm/
        self.model_meta = {}
        self.model_ctx = {}
        self.model_limits = {}
        self.ctx_choices = {}
        self._gen_stats = {}
        self._last_pct = -1

        self._placeholder_active = False
        self._suppress_box_events = False
        self._result_is_generated = False
        self._last_source = ""

        self.donate_done = self._read_donate_flag()   # нужен ещё до сборки шапки
        self._early_lang()          # язык прошлого раза — до сборки окна, чтобы не мигало
        self.setup_ui()
        self._polish_cursors()
        self._seed_bundled_voices()     # установленная версия: голос Piper из комплекта
        self.scan_models()
        self.load_settings()
        self._apply_language()
        # первый запуск установленной версии: голоса → дополнение Vox → модель
        if FROZEN:
            _flog(f"старт: BASE={self.BASE_DIR} модели={len(self.llm_models)}")
            self.after(700, self._first_run_chain)
        elif getattr(self, "setup_preview", False):   # однократное превью мастера в dev-сборке
            def _prev_once():
                self.setup_preview = False
                try:
                    self.save_settings()
                except Exception:
                    pass
                try:
                    self._first_run_setup()
                except Exception:
                    import traceback
                    print("❌ мастер превью:", traceback.format_exc())
            self.after(900, _prev_once)
        self._probe_model(self.llm_combo.get())

        self._show_placeholder()
        self._update_char_count()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # ---- MCP: локальный HTTP API для Гермеса (мост fair_mcp.py) ----
        self._mcp_busy = False
        self._api_server = None
        self.after(1500, self._start_api_server)

    def _start_api_server(self):
        """Поднимает fair_api: Гермес ходит в приложение по 127.0.0.1 через MCP-мост."""
        try:
            import fair_api
            fair_api.start(self, log=print)
        except Exception as e:
            print(f"⚠️ MCP API не поднят: {e}")

    def _early_lang(self):
        """Язык интерфейса из прошлого запуска — читаем ДО сборки окна.

        Иначе окно сначала собирается с русскими подписями и только потом
        переводится: видно мигание, а при сбое чтения настроек язык теряется.
        """
        global UI_LANG
        try:
            with open(self.SETTINGS_FILE, "r", encoding="utf-8") as f:
                lang = str(json.load(f).get("ui_lang", "ru")).lower()
            if lang in ("ru", "en"):
                UI_LANG = lang
        except Exception:
            pass

    # ---------------- модель анализа: первая загрузка с докачкой ----------------
    # Три модели на выбор (09.11.26, просьба Ярослава): лёгкая русская, базовая
    # и крупная 12B. Скачиваются с Hugging Face, докачка — по .part.
    MODEL_PACKS = [
        {"name": "QVikhr-3-4B-Instruction-Q4_K_M.gguf",
         "url": ("https://huggingface.co/Vikhrmodels/QVikhr-3-4B-Instruction-GGUF/"
                 "resolve/main/QVikhr-3-4B-Instruction-Q4_K_M.gguf"),
         "size": 2_497_281_088, "label": "QVikhr 3-4B", "size_text": "≈2,5 ГБ",
         "size_text_en": "≈2.5 GB", "note": "хорошее распознавание эмоций",
         "note_en": "good emotion recognition"},
        {"name": "gemma-4-E4B-it-Q4_K_M.gguf",
         "url": ("https://huggingface.co/unsloth/gemma-4-E4B-it-GGUF/"
                 "resolve/main/gemma-4-E4B-it-Q4_K_M.gguf"),
         "size": 4_977_171_584, "label": "Gemma 4 E4B", "size_text": "≈5 ГБ",
         "size_text_en": "≈5 GB"},
        {"name": "Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced-Q4_K_M.gguf",
         "url": ("https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced/"
                 "resolve/main/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced-Q4_K_M.gguf"),
         "size": 7_381_381_760, "label": "Gemma 4 12B", "size_text": "≈7,4 ГБ",
         "size_text_en": "≈7.4 GB", "note": "без цензуры", "note_en": "uncensored"},
    ]

    def _seed_bundled_voices(self):
        """Первый запуск установленной версии: голос Piper из комплекта → models/."""
        if not FROZEN:
            return
        try:
            src_dir = self._asset_path("piper")
            if not os.path.isdir(src_dir):
                return
            dst_dir = os.path.join(self.BASE_DIR, "models")
            os.makedirs(dst_dir, exist_ok=True)
            for name in sorted(os.listdir(src_dir)):
                if not (name.endswith(".onnx") or name.endswith(".onnx.json")):
                    continue        # из комплекта берём только голоса, не служебные файлы piper
                src = os.path.join(src_dir, name)
                dst = os.path.join(dst_dir, name)
                if os.path.isfile(src) and not os.path.exists(dst):
                    shutil.copy2(src, dst)
        except Exception as e:
            print(f"⚠️ голос из комплекта: {e}")

    def _offer_model_download(self, force=False):
        """Нет модели для анализа — предлагаем скачать Gemma (≈5 ГБ) с докачкой."""
        if not force and (self.llm_models or getattr(self, "model_offer_muted", False)):
            return
        _flog("предлагаю модель анализа")
        old = getattr(self, "_dl_dialog", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Модель ИИ"))
        dlg.geometry("540x360")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._dl_dialog = dlg
        self._dl_cancel = threading.Event()
        self._dl_thread = None

        def _chain_after_close(event=None):
            """Диалог модели закрыт любым способом — идём к следующему шагу первого запуска."""
            if event is None or getattr(event, "widget", None) is dlg:
                self.after(400, self._first_run_chain)

        dlg.bind("<Destroy>", _chain_after_close)

        body = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(body, text=_tr("Нужна модель для анализа текста"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(12, 2))

        # выбор из трёх моделей (09.11.26): QVikhr 3-4B / Gemma 4 E4B / Gemma 4 12B
        packs = self.MODEL_PACKS
        if getattr(self, "_dl_pack", None) not in packs:
            self._dl_pack = packs[0]

        mtxt_lbl = ctk.CTkLabel(body, justify="left", wraplength=470, font=FONT_TINY,
                                text_color=COLOR_TEXT_SEC, text="")

        def _blurb(pack):
            note, note_en = pack.get("note") or "", pack.get("note_en") or ""
            if UI_LANG == "en":
                extra = f", {note_en}" if note_en else ""
                if self._cuda_wanted():
                    return (f"{pack['label']} ({pack['size_text_en']}{extra}) and the NVIDIA GPU "
                            "build are downloaded once (Hugging Face and GitHub).\n"
                            "The app then works without the internet. If interrupted, it resumes.")
                return (f"{pack['label']} ({pack['size_text_en']}{extra}) is downloaded once "
                        "from Hugging Face.\nThe analysis then runs without the internet. "
                        "If interrupted, it resumes.")
            extra = f", {note}" if note else ""
            if self._cuda_wanted():
                return (f"{pack['label']} ({pack['size_text']}{extra}) и сборка для видеокарты "
                        "NVIDIA — скачиваются один раз (Hugging Face и GitHub).\n"
                        "Дальше приложение работает без интернета. Если прервать, докачается "
                        "с места.")
            return (f"{pack['label']} ({pack['size_text']}{extra}) — скачивается один раз "
                    "с Hugging Face.\nДальше анализ идёт без интернета. Если прервать, "
                    "докачается с места.")

        def _pick(label):
            for p in packs:
                if p["label"] == label:
                    self._dl_pack = p
                    break
            mtxt_lbl.configure(text=_blurb(self._dl_pack))

        seg = SegmentToggle(body, values=[p["label"] for p in packs], height=28,
                            command=_pick)
        seg.pack(fill="x", padx=16, pady=(4, 2))
        if self._dl_pack is not packs[0]:
            seg._choose(self._dl_pack["label"])   # вернуть прошлый выбор
        mtxt_lbl.configure(text=_blurb(self._dl_pack))
        mtxt_lbl.pack(padx=16, anchor="w")

        bar = ctk.CTkProgressBar(body, height=10, corner_radius=6, progress_color="#c6763a",
                                 fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=16, pady=(16, 6))
        info = ctk.CTkLabel(body, text=_tr("Модель не скачана"), font=FONT_TINY,
                            text_color=COLOR_TEXT_SEC)
        info.pack(anchor="w", padx=16)

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(12, 14), side="bottom")

        btn_go = ctk.CTkButton(row, text=_tr("Скачать"), width=150, height=34,
                               corner_radius=R_PANEL, font=FONT_SUBHEADER,
                               fg_color="#c6763a", hover_color="#a95f2c",
                               text_color=COLOR_ON_ACCENT,
                               command=lambda: self._start_model_download(dlg, bar, info, btn_go))
        btn_go.pack(side="left")

        def on_later():
            try:
                self._dl_cancel.set()
            except Exception:
                pass
            dlg.destroy()

        ctk.CTkButton(row, text=_tr("Позже"), width=110, height=34, corner_radius=R_PANEL,
                      font=FONT_NORMAL, fg_color="transparent", border_width=1,
                      border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                      hover_color=COLOR_CARD, command=on_later).pack(side="left", padx=8)

        self._dl_mute = ctk.BooleanVar(value=bool(getattr(self, "model_offer_muted", False)))
        ctk.CTkCheckBox(row, text=_tr("Больше не предлагать"), variable=self._dl_mute,
                        font=FONT_TINY, checkbox_width=16, checkbox_height=16,
                        fg_color="#c6763a", hover_color="#a95f2c",
                        command=self._save_model_mute).pack(side="right")

    def _save_model_mute(self):
        try:
            self.model_offer_muted = bool(self._dl_mute.get())
            self.save_settings()
        except Exception:
            pass

    def _start_model_download(self, dlg, bar, info, btn):
        if self._dl_thread is not None and self._dl_thread.is_alive():
            self._dl_cancel.set()
            btn.configure(text=_tr("Отмена…"), state="disabled")
            return
        self._dl_cancel = threading.Event()
        btn.configure(text=_tr("Отмена"))
        self._dl_thread = threading.Thread(target=self._download_model,
                                           args=(dlg, bar, info, btn), daemon=True)
        self._dl_thread.start()

    def _download_model(self, dlg, bar, info, btn):
        """Качает GGUF в models_llm/<имя>.part, затем — сборку видеокарты (пакетом, один раз)."""
        pack = getattr(self, "_dl_pack", None) or self.MODEL_PACKS[0]
        folder = os.path.join(self.BASE_DIR, "models_llm")
        os.makedirs(folder, exist_ok=True)
        final = os.path.join(folder, pack["name"])
        part = final + ".part"
        zips = self.LLAMA_CUDA_ZIPS
        cuda_approx = sum(a for _, _, a in zips)
        need_cuda = self._cuda_wanted()

        def ui(fn, *args):
            try:
                self.after(0, lambda: fn(*args))
            except Exception:
                pass

        def set_info(text):
            try:
                if dlg.winfo_exists():
                    info.configure(text=text)
            except Exception:
                pass

        def set_btn(text, state="normal"):
            try:
                if dlg.winfo_exists():
                    btn.configure(text=text, state=state)
            except Exception:
                pass

        try:
            have = os.path.getsize(part) if os.path.exists(part) else 0
            total = pack["size"]
            if have < total:
                headers = {"Range": f"bytes={have}-"} if have else {}
                with _http_get(pack["url"], headers=headers, stream=True) as r:
                    r.raise_for_status()
                    if r.status_code == 206:
                        total = have + int(r.headers.get("Content-Length") or 0)
                    else:
                        have = 0
                        total = int(r.headers.get("Content-Length") or pack["size"])
                    done = have
                    grand = total + (cuda_approx if need_cuda else 0)
                    drawn = 0.0
                    t0 = time.time()
                    start_done = done

                    def _eta_text(sec):
                        sec = int(max(0, sec))
                        return (f"{sec // 60} мин" if sec >= 60 else f"{sec} с")

                    ui(set_info, f"{done / 1048576:,.0f} / {grand / 1048576:,.0f} "
                                 + _tr("МБ") + " · 0%")
                    with open(part, "ab" if have else "wb") as f:
                        for chunk in r.iter_content(chunk_size=262144):
                            if self._dl_cancel.is_set():
                                ui(set_btn, _tr("Продолжить"))
                                ui(set_info, _tr("Загрузка остановлена — можно продолжить позже"))
                                return
                            if not chunk:
                                continue
                            f.write(chunk)
                            done += len(chunk)
                            now = time.time()
                            if now - drawn > 0.25:
                                drawn = now
                                pct = (done / grand) if grand else 0
                                el = max(0.1, now - t0)
                                speed = (done - start_done) / el / 1048576   # МБ/с
                                eta = (grand - done) / max(speed, 0.01)
                                ui(bar.set, min(pct, 1.0))
                                ui(set_info, f"{done / 1048576:,.0f} / {grand / 1048576:,.0f} "
                                             + _tr("МБ") + f" · {pct * 100:.0f}% · "
                                             + f"{speed:.1f} " + _tr("МБ/с") + f" · ~{_eta_text(eta)}")
            os.replace(part, final)
            if not need_cuda:
                self.after(0, self._model_ready, dlg, "Модель скачана")
                return
            # ---- этап 2: сборка для видеокарты — тот же пакет, тот же прогресс ----
            ui(set_info, _tr("Модель скачана — докачиваю сборку видеокарты…"))
            base0 = os.path.getsize(final)
            grand = base0 + cuda_approx
            drawn = [0.0]
            t_cuda = time.time()
            acc0 = base0

            def _eta_txt(sec):
                sec = int(max(0, sec))
                return (f"{sec // 60} мин" if sec >= 60 else f"{sec} с")

            def cb(i, d, t):
                now = time.time()
                if now - drawn[0] > 0.25 or d >= t:
                    drawn[0] = now
                    acc = base0 + sum(a for _, _, a in zips[:i]) + d
                    pct = (acc / grand) if grand else 0
                    speed = (acc - acc0) / max(0.1, now - t_cuda) / 1048576
                    eta = (grand - acc) / max(speed, 0.01)
                    ui(set_info, _tr("Видеокарта · ") + f"{acc / 1048576:,.0f} / "
                                       f"{grand / 1048576:,.0f} " + _tr("МБ") +
                         f" · {min(pct, 1.0) * 100:.0f}% · {speed:.1f} " + _tr("МБ/с") +
                         f" · ~{_eta_txt(eta)}")
                    ui(bar.set, min(pct, 1.0))

            ok_cuda = self._fetch_cuda_pack(cb, self._dl_cancel,
                                            on_extract=lambda: ui(set_info, _tr("Распаковка…")))
            ui(bar.set, 1.0)
            if not ok_cuda:
                if not self._dl_cancel.is_set():
                    raise Exception(_tr("Сборка не найдена после распаковки"))
                # Модель на месте, сборку отложили — докачаем при включении GPU
                self.after(0, self._model_ready, dlg, "Модель скачана")
                return
            self.after(0, self._model_ready,
                       dlg, "Модель и сборка для видеокарты установлены")
        except Exception as e:
            ui(set_info, f"{_tr('Ошибка загрузки')}: {e}")
            ui(set_btn, _tr("Повторить"))

    def _model_ready(self, dlg, msg):
        try:
            if dlg is not None and dlg.winfo_exists():
                dlg.destroy()
        except Exception:
            pass
        self.scan_models()
        name = (getattr(self, "_dl_pack", None) or self.MODEL_PACKS[0])["name"]
        disp = next((d for d, a in self.llm_display.items() if a == name), None)
        if disp:
            self.llm_combo.set(disp)
            self.save_settings()
        self.update_status(f"✅ {_tr(msg)}")

    # ---------------- голоса Piper: скачивание и импорт ----------------
    PIPER_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
    PIPER_VOICES = [
        ("ru_RU-irina-medium", "RU-Irina-medium",
         "/ru/ru_RU/irina/medium/ru_RU-irina-medium", "CC BY-NC-SA"),
        ("ru_RU-ruslan-medium", "RU-Ruslan-medium",
         "/ru/ru_RU/ruslan/medium/ru_RU-ruslan-medium", "CC BY-NC-SA"),
        ("en_US-ljspeech-high", "EN-Linda-high",
         "/en/en_US/ljspeech/high/en_US-ljspeech-high", "public domain"),
        ("en_US-ryan-high", "EN-Ryan-high",
         "/en/en_US/ryan/high/en_US-ryan-high", "MIT (piper-voices)"),
        ("en_US-amy-medium", "EN-Amy-medium",
         "/en/en_US/amy/medium/en_US-amy-medium", "public domain"),
        ("en_GB-alan-medium", "EN-Alan-medium",
         "/en/en_GB/alan/medium/en_GB-alan-medium", "public domain"),
        ("de_DE-thorsten-medium", "DE-Thorsten-medium",
         "/de/de_DE/thorsten/medium/de_DE-thorsten-medium", "CC BY-NC-SA"),
    ]

    def _fetch_file(self, url, dest, on_bytes=None, cancel=None):
        """Скачать url в dest с докачкой через .part. True — файл на месте."""
        part = dest + ".part"
        have = os.path.getsize(part) if os.path.exists(part) else 0
        headers = {"Range": f"bytes={have}-"} if have else {}
        with _http_get(url, headers=headers, stream=True) as r:
            r.raise_for_status()
            if r.status_code == 206:
                total = have + int(r.headers.get("Content-Length") or 0)
            else:
                have = 0
                total = int(r.headers.get("Content-Length") or 0)
            done = have
            with open(part, "ab" if have else "wb") as f:
                for chunk in r.iter_content(chunk_size=262144):
                    if cancel is not None and cancel.is_set():
                        return False
                    if not chunk:
                        continue
                    f.write(chunk)
                    done += len(chunk)
                    if on_bytes:
                        on_bytes(done, total)
        os.replace(part, dest)
        return True

    def _ui(self, fn, *args, **kwargs):
        """Обновить UI из фонового потока: молча, если окно уже закрыто."""
        try:
            self.after(0, lambda: fn(*args, **kwargs))
        except Exception:
            pass

    def _voice_file(self, name):
        return os.path.join(self.BASE_DIR, "models", name + ".onnx")

    # голоса, которые приложение ставит само при первом запуске
    AUTO_VOICES = (
        ("ru_RU-irina-medium", "/ru/ru_RU/irina/medium/ru_RU-irina-medium"),
        ("ru_RU-ruslan-medium", "/ru/ru_RU/ruslan/medium/ru_RU-ruslan-medium"),
    )

    # встроенные образцы голосов Vox — лежат в voices_builtin/ (входят в установщик),
    # регистрируются в слотах при первом запуске (_seed_builtin_vox_voices)
    BUILTIN_VOX_VOICES = (
        {"name": "Алсу", "file": "alsu_ref.wav",
         "text": "Привет. Это образец моего голоса для синтеза речи.",
         # 26 эмоций Алсу: 9 записаны с микрофона, 17 синтезированы (решение Ярослава
         # 10.12.26 — для Алсу едут и синтезированные; для других голосов правило прежнее)
         "emos": {
             "радостный": {"file": "alsu_emo_radostnyy.wav",
                           "text": "Ура! Наконец-то получилось! Это же здорово, правда?"},
             "весёлый": {"file": "alsu_emo_veselyy.wav",
                           "text": "Ой, как здорово! Обожаю такие дни, просто праздник какой-то!"},
             "восторженный": {"file": "alsu_emo_vostorzhennyy.wav",
                           "text": "Невероятно! Это лучшая новость за весь месяц!"},
             "нежный": {"file": "alsu_emo_nezhnyy.wav",
                           "text": "Как же я тебя люблю… Ты мой самый родной человек."},
             "заботливый": {"file": "alsu_emo_zabotlivyy.wav",
                           "text": "Ты поел? Надень шапку, на улице холодно. И шарф не забудь."},
             "грустный": {"file": "alsu_emo_grustnyy.wav",
                           "text": "Мне так грустно… Всё как будто потухло, и ничего не радует."},
             "печальный": {"file": "alsu_emo_pechalnyy.wav",
                           "text": "Как же это всё печально… Ничего уже не вернуть."},
             "плачущий": {"file": "alsu_emo_plachuschiy.wav",
                           "text": "Ну как же так… Я не могу, я просто плачу от этого."},
             "злой": {"file": "alsu_emo_zloy.wav",
                           "text": "Сколько можно! Я уже сто раз это повторял!"},
             "гневный": {"file": "alsu_emo_gnevnyy.wav",
                           "text": "Это возмутительно! Так с людьми поступать нельзя!"},
             "испуганный": {"file": "alsu_emo_ispugannyy.wav",
                           "text": "Господи… Что это было? Там кто-то есть, я слышала!"},
             "тревожный": {"file": "alsu_emo_trevozhnyy.wav",
                           "text": "А вдруг не получится? Мне правда очень неспокойно."},
             "строгий": {"file": "alsu_emo_strogiy.wav",
                           "text": "Проверь за собой. Сделай как следует, потом я проверю."},
             "серьёзный": {"file": "alsu_emo_sereznyy.wav",
                           "text": "Давай по делу. Вопрос серьёзный, и решать его будем сейчас."},
             "командный": {"file": "alsu_emo_komandnyy.wav",
                           "text": "Все остановились и слушают. Работаем по плану, время пошло."},
             "спокойный": {"file": "alsu_emo_spokoynyy.wav",
                           "text": "Так. Спокойно. Всё под контролем, всё будет хорошо."},
             "монотонный": {"file": "alsu_emo_monotonnyy.wav",
                           "text": "Сегодня обычный день. Утро, работа, вечер. Всё своим чередом."},
             "усталый": {"file": "alsu_emo_ustalyy.wav",
                           "text": "Я выжат полностью… Давай отложим это до завтра."},
             "шёпотом": {"file": "alsu_emo_shepotom.wav",
                           "text": "Тссс… Говорю совсем тихо, чтобы никто случайно не услышал."},
             "удивлённый": {"file": "alsu_emo_udivlennyy.wav",
                           "text": "Не может быть! Это правда ты? Вот так сюрприз!"},
             "саркастичный": {"file": "alsu_emo_sarkastichnyy.wav",
                           "text": "Ну конечно. Гениально. Как же я сразу не догадался."},
             "драматичный": {"file": "alsu_emo_dramatichnyy.wav",
                           "text": "И тогда всё рухнуло… Осталось только ждать, что будет дальше."},
             "ироничный": {"file": "alsu_emo_ironichnyy.wav",
                           "text": "Отличная работа. Просто идеально. В следующий раз будет лучше."},
             "ласковый": {"file": "alsu_emo_laskovyy.wav",
                           "text": "Иди ко мне, родной. Я согрею тебя, всё уже хорошо."},
             "тоскливый": {"file": "alsu_emo_tosklivyy.wav",
                           "text": "Эх… Так не хватает прошлого вечера, всё как будто не так."},
             "возмущённый": {"file": "alsu_emo_vozmuschennyy.wav",
                           "text": "Это ни в какие ворота! Так поступать просто недопустимо."},
         }},
        {"name": "Джон", "file": "john_ref.wav",
         "text": "What is something that recently moved you?"},
    )

    def _seed_builtin_vox_voices(self):
        """Регистрирует встроенные голоса («Алсу», «Джон»).

        Учёт по ИМЕНАМ в seeded_builtin_voices: новый встроенный голос доезжает
        к существующему пользователю при обновлении, а голос, который он удалил
        сам, обратно не возвращается. Старый общий флаг builtin_vox_seeded читается
        как «Алсу уже сеялась» — так настройки прежних версий не ломаются.
        """
        try:
            seeded = [str(n).strip() for n in (getattr(self, "seeded_builtin_voices", None) or [])
                      if str(n).strip()]
            if not seeded and getattr(self, "builtin_vox_seeded", False):
                seeded = ["Алсу"]          # миграция со старого флага
            low = {s.lower() for s in seeded}
            have = {str(i.get("name", "")).strip().lower()
                    for i in self.custom_voices.values() if isinstance(i, dict)}
            added = []
            for v in self.BUILTIN_VOX_VOICES:
                name = v["name"].strip()
                if name.lower() in low:
                    continue
                if name.lower() in have:   # у пользователя уже есть голос с таким именем
                    seeded.append(name)
                    low.add(name.lower())
                    continue
                wav = os.path.join(self._asset_path("voices_builtin"), v["file"])
                if not os.path.isfile(wav):
                    continue
                slot = next(str(k) for k in range(1, 100) if str(k) not in self.custom_voices)
                self.custom_voices[slot] = {"name": name, "path": wav, "text": v["text"]}
                seeded.append(name)
                low.add(name.lower())
                added.append(name)
            self.seeded_builtin_voices = seeded
            self.builtin_vox_seeded = True
            if added:
                self.update_status(f"✅ {_tr('Встроенный голос добавлен')}: {', '.join(added)}")
            self._seed_builtin_vox_emotions()   # эмоции Алсу — отдельным учётом
        except Exception as e:
            print(f"⚠️ Встроенные голоса: {e}")

    def _seed_builtin_vox_emotions(self):
        """Досеивает эмоции встроенных голосов (у «Алсу» — записанные с микрофона).

        Отдельный учёт от самих голосов: «Алсу» у старого пользователя уже посеяна,
        а эмоции к ней должны доехать обновлением. Маркер seeded_builtin_emo_v2 хранит
        имена голосов; эмоции, которые пользователь записал сам, не перезаписываются,
        а уже посеянную и затем удалённую эмоцию повторный запуск не воскрешает.
        Отсутствующий (удалённый/заменённый) голос не трогаем — как и с голосами.
        """
        try:
            seeded = [str(n).strip() for n in (getattr(self, "seeded_builtin_emo_v2", None) or [])
                      if str(n).strip()]
            low = {s.lower() for s in seeded}
            by_file = {}
            for key, item in (self.custom_voices or {}).items():
                if not isinstance(item, dict):
                    continue
                base = os.path.basename(str(item.get("path", "")).replace("\\", "/")).lower()
                if base:
                    by_file.setdefault(base, str(key))
            added = {}
            for v in self.BUILTIN_VOX_VOICES:
                name = str(v.get("name", "")).strip()
                emos = v.get("emos") or {}
                if not emos or name.lower() in low:
                    continue
                slot = by_file.get(str(v.get("file", "")).lower())
                if slot is None:              # голос удалён/заменён — не воскрешаем
                    continue
                item = self.custom_voices[slot]
                samples = item.get("samples")
                if not isinstance(samples, dict):
                    samples = {}
                    item["samples"] = samples
                for label, spec in emos.items():
                    if label in samples:
                        continue
                    if isinstance(spec, str):
                        fname, text = spec, ""
                    else:
                        fname, text = str(spec.get("file", "")), str(spec.get("text", ""))
                    wav = os.path.join(self._asset_path("voices_builtin"), fname)
                    if not (fname and os.path.isfile(wav)):
                        continue
                    samples[label] = {"path": wav, "text": text}
                    added.setdefault(name, []).append(label)
                seeded.append(name)
                low.add(name.lower())
            if added:
                parts = [f"{n} — {len(ls)}" for n, ls in added.items()]
                self.update_status(f"✅ {_tr('Эмоции добавлены')}: {', '.join(parts)}")
            self.seeded_builtin_emo_v2 = seeded
        except Exception as e:
            print(f"⚠️ Эмоции встроенных голосов: {e}")

    def _first_run_chain(self):
        """Первый запуск: голоса → дополнение Vox → модель анализа (по одному шагу)."""
        if not FROZEN:
            return
        try:
            state = {n: os.path.isfile(self._voice_file(n)) for n, _ in self.AUTO_VOICES}
            _flog(f"цепочка: FROZEN={FROZEN} голоса={state} vox={self._vox_installed()} "
                  f"моделей={len(self.llm_models)} offered={getattr(self, '_vox_offered', False)}")
        except Exception as e:
            _flog(f"цепочка: диагностика упала: {type(e).__name__}: {e}")
        if not getattr(self, "_setup_offered", False):
            if getattr(self, "setup_done", False):
                pass                              # мастер уже проходили
            elif self.llm_models and all(os.path.isfile(self._voice_file(n))
                                         for n, _ in self.AUTO_VOICES):
                self.setup_done = True            # обновлённая установка: всё на месте
                self.save_settings()
            else:
                self._setup_offered = True
                self._first_run_setup()
                return
        if not self.llm_models and not getattr(self, "_model_offered", False) \
                and not getattr(self, "model_offer_muted", False):
            self._model_offered = True            # сначала — модель анализа
            self._offer_model_download()
            return
        if any(not os.path.isfile(self._voice_file(n)) for n, _ in self.AUTO_VOICES) \
                and not getattr(self, "voices_seeded", False):
            self._auto_install_voices()
            return
        if not self._vox_installed() and not getattr(self, "_vox_offered", False):
            self._vox_offered = True
            self._offer_vox()
            return
        if not self.llm_models:
            self._offer_model_download()

    def _mark_setup_done(self):
        self.setup_done = True
        self.save_settings()

    def _gpu_summary(self):
        """(имя видеокарты, ГБ видеопамяти) или (None, None)."""
        try:
            import pynvml
            pynvml.nvmlInit()
            h = pynvml.nvmlDeviceGetHandleByIndex(0)
            nm = pynvml.nvmlDeviceGetName(h)
            if isinstance(nm, bytes):
                nm = nm.decode("utf-8", "replace")
            total = pynvml.nvmlDeviceGetMemoryInfo(h).total / 1024 ** 3
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass
            return (str(nm).strip() or None, total)
        except Exception:
            return None, None

    def _edge_check(self, cb, row, y_off=0):
        """Поставить галочку так, чтобы квадрат был вплотную к правому краю строки.
        У CTkCheckBox после квадрата идёт невидимый хвост подписи 7 px —
        сдвигаем виджет на +7, хвост (пустой) спрячет parent, квадрат встанет вровень."""
        cb._text_label.pack_forget()
        cb.configure(width=25)  # иначе авто-ширина раздувается до 100 px
        cb.place(relx=1.0, rely=0.5, x=5, anchor="e")  # квадрат в 2 px от края строки

    def _apply_setup_preset(self, preset):
        """Заранее отметить нужную галочку мастера, если она активна; пресеты движков
        озвучки заодно открывают второй шаг (Ярослав, 16.11.26)."""
        boxes = getattr(self, "_setup_boxes", {}).get(preset) if preset else None
        for box in ((boxes if isinstance(boxes, (tuple, list)) else (boxes,))
                    if boxes is not None else ()):
            try:
                if str(box.cget("state")) != "disabled":
                    box.select()
            except Exception:
                pass
        if preset in ("vox", "vox_classic", "0.6B", "1.7B"):
            try:
                self._setup_goto(1)
            except Exception:
                pass

    UPDATE_REPO = "yaroslav-softcode/FAIR"

    @staticmethod
    def _version_tuple(v):
        nums = re.findall(r"\d+", str(v or ""))
        return tuple(int(x) for x in nums[:3]) or (0,)

    def _gh_tag_via_web(self):
        """Версия последнего релиза без API (у api.github.com лимит 60 запросов/час →
        403). Просто читаем редирект /releases/latest → /releases/tag/vX.Y."""
        import re as _re
        url = f"https://github.com/{self.UPDATE_REPO}/releases/latest"
        try:
            r = requests.get(url, timeout=12, allow_redirects=False,
                             headers={"User-Agent": "FAIR-updater"})
            loc = r.headers.get("Location") or r.headers.get("location") or ""
            m = _re.search(r"/releases/tag/([^/?#]+)", loc)
            if m:
                return m.group(1).lstrip("vV"), url, ""
        except Exception:
            pass
        return None

    def _latest_release(self):
        """Последняя версия на GitHub: (версия, ссылка на релиз, текст ошибки)."""
        base = f"https://api.github.com/repos/{self.UPDATE_REPO}"
        try:
            r = requests.get(base + "/releases/latest", timeout=12,
                             headers={"Accept": "application/vnd.github+json",
                                      "User-Agent": "FAIR-updater"})
            if r.status_code == 200:
                d = r.json()
                return (str(d.get("tag_name") or "").lstrip("vV"),
                        d.get("html_url") or f"https://github.com/{self.UPDATE_REPO}/releases",
                        "")
            if r.status_code == 404:
                r2 = requests.get(base + "/tags", timeout=12)
                if r2.status_code == 200 and r2.json():
                    t = r2.json()[0]
                    return (str(t.get("name") or "").lstrip("vV"),
                            f"https://github.com/{self.UPDATE_REPO}/releases", "")
                return ("", "", _tr("Релизов на GitHub пока нет"))
            if r.status_code in (403, 429):
                # лимит API исчерпан — берём версию со страницы релизов
                web = self._gh_tag_via_web()
                if web:
                    return web
                return ("", "", _tr("GitHub временно ограничил запросы — попробуйте позже"))
            return (web[0], web[1], "") if (web := self._gh_tag_via_web()) else \
                ("", "", f"GitHub: HTTP {r.status_code}")
        except Exception as e:
            web = self._gh_tag_via_web()
            if web:
                return web
            return ("", "", _tr("Нет связи с GitHub: ") + str(e)[:80])

    def _open_settings(self):
        """Шестерёнка справа от переключателя языка: первичные настройки (модели
        анализа, движки Vox и Qwen, докачка) можно открыть заново — просьба
        Ярослава 13.11.26."""
        self._first_run_setup(settings_mode=True)

    def _after_settings_apply(self):
        """После «Применить и докачать» из шестерёнки: обновить список моделей и
        поставить текущей первую из отмеченных в окне настроек."""
        try:
            self.scan_models()
        except Exception as e:
            print(f"⚠️ настройки: список моделей не обновился: {e}")
            return
        try:
            marked = [n for n, v in (getattr(self, "_setup_llm_vars", None) or {}).items()
                      if v.get()]
        except Exception:
            marked = []
        for nm in marked:
            if nm in self.llm_models:
                try:
                    disp = next((d for d, a in self.llm_display.items() if a == nm), None)
                    if disp:
                        self.llm_combo.set(disp)
                    self.on_llm_change(nm)
                except Exception:
                    pass
                break

    def _first_run_setup(self, preset=None, settings_mode=False):
        """Мастер настройки в дизайне макета 2.1 (Ярослав, 16.11.26).

        Окно-«доска» как в макете fair-redesign/index.html: шапка с маркой и
        номером шага, слева — шаги (вкладки), справа — опции моделей. Шаг 1 —
        модели анализа текста, шаг 2 — модели озвучки. То же окно открывает
        шестерёнка в шапке (settings_mode=True): тогда галочки стоят на уже
        скачанном, кнопка «Применить и докачать», а цепочка первого запуска
        после закрытия НЕ запускается.

        preset: "vox"/"vox_classic"/"0.6B"/"1.7B" — заранее отметить нужную
        опцию и открыть шаг озвучки.
        """
        old = getattr(self, "_setup_dialog", None)
        try:
            if old is not None and old.winfo_exists():
                self._apply_setup_preset(preset)
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass
        gname, gvram = self._gpu_summary()
        print(f"🧭 мастер: окно, gpu={gname!r} vram={gvram}")

        dlg = ctk.CTkToplevel(self)
        dlg.title((_tr("Настройки") if settings_mode else _tr("Первичная установка"))
                  + f" · FAIR {APP_VERSION}")
        try:
            _screen_h = int(self.winfo_screenheight())
        except Exception:
            _screen_h = 900
        # 1010 по ширине: в списке моделей справа не хватало места подписям
        # «сколько гигабайт требуется» (просьба Ярослава 09.12.26)
        dlg.geometry(f"1010x{min(706, max(560, _screen_h - 140))}")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._setup_dialog = dlg
        self._setup_cancel = threading.Event()
        _state = {"step": 1 if preset in ("vox", "vox_classic", "0.6B", "1.7B") else 0,
                  "busy": False}
        self._setup_step = _state["step"]

        def _after_close(event=None):
            if event is None or getattr(event, "widget", None) is dlg:
                try:
                    self._setup_cancel.set()      # закрыли — фоновые докачки останавливаем
                except Exception:
                    pass
                if not settings_mode:            # из настроек цепочку не зовём
                    self.after(400, self._first_run_chain)
        dlg.bind("<Destroy>", _after_close)
        dlg.bind("<Escape>", lambda e: (self._setup_cancel.set(), dlg.destroy()))

        board = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        board.pack(fill="both", expand=True, padx=10, pady=10)

        # ── шапка доски: марка, название, номер шага (как в макете) ──────
        head = ctk.CTkFrame(board, fg_color=COLOR_CARD, corner_radius=0, height=54)
        head.pack(fill="x")
        head.pack_propagate(False)
        brand = ctk.CTkFrame(head, fg_color="transparent")
        brand.pack(side="left", padx=18)
        try:
            _logo = self._rail_img("logo")
        except Exception:
            _logo = None
        ctk.CTkLabel(brand, text="", image=_logo, width=27, height=27,
                     corner_radius=8, fg_color=COLOR_BRAND).pack(side="left")
        ctk.CTkLabel(brand, text="FAIR", font=(FONT_FAMILY, 13, "bold"),
                     text_color=COLOR_TEXT_MAIN).pack(side="left", padx=(9, 9))
        ctk.CTkFrame(brand, fg_color=COLOR_BORDER, width=1, height=15).pack(side="left")
        ctk.CTkLabel(brand, text="Free AI Reader", font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC).pack(side="left", padx=(9, 0))
        step_lbl = ctk.CTkLabel(head, text=_tr("ШАГ 1 ИЗ 2"), font=(FONT_FAMILY, 9, "bold"),
                                text_color=COLOR_TEXT_SEC)
        step_lbl.pack(side="right", padx=18)
        ctk.CTkFrame(board, fg_color=COLOR_BORDER, height=1).pack(fill="x")

        bodyw = ctk.CTkFrame(board, fg_color="transparent")
        bodyw.pack(fill="both", expand=True)
        side = ctk.CTkFrame(bodyw, fg_color=COLOR_CARD, corner_radius=0, width=250)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        right = ctk.CTkFrame(bodyw, fg_color=COLOR_PANEL, corner_radius=0)
        right.pack(side="left", fill="both", expand=True)

        # ── левая колонка: шаги, видеокарта, подсказка ───────────────────
        _gpu_txt = (f"{_tr('Видеокарта')}: {gname}\n{gvram:.1f} {_tr('ГБ видеопамяти')}"
                    if gname else _tr("Видеокарта не найдена"))
        # снизу вверх: подсказка (в самом низу), линия, видеокарта — как в макете
        ctk.CTkLabel(side, text=_tr("Всё можно изменить позже.") + "\n"
                          + _tr("Настройки → Модели и голоса."), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                     wraplength=208).pack(side="bottom", fill="x", padx=18, pady=(0, 14))
        ctk.CTkFrame(side, fg_color=COLOR_BORDER, height=1).pack(side="bottom", fill="x",
                                                                 padx=18, pady=(0, 12))
        ctk.CTkLabel(side, text=_gpu_txt, font=FONT_TINY,
                     text_color=(COLOR_GOLD if gname else COLOR_RED), anchor="w",
                     justify="left", wraplength=208).pack(side="bottom", fill="x",
                                                          padx=18, pady=(0, 10))

        step_items = []
        steps_box = ctk.CTkFrame(side, fg_color="transparent")
        steps_box.pack(side="top", fill="x", padx=18, pady=(22, 0))

        def _mk_step(idx, title, sub):
            fr = ctk.CTkFrame(steps_box, fg_color="transparent")
            fr.pack(fill="x", pady=(0, 10))
            cv = tk.Canvas(fr, width=26, height=26, highlightthickness=0, bd=0,
                           bg=_mode_color(COLOR_CARD))
            cv.pack(side="left")
            tx = ctk.CTkFrame(fr, fg_color="transparent")
            tx.pack(side="left", fill="x", expand=True, padx=(10, 0))
            b = ctk.CTkLabel(tx, text=_tr(title), font=(FONT_FAMILY, 12, "bold"),
                             text_color=COLOR_TEXT_SEC, anchor="w", justify="left")
            b.pack(fill="x")
            s = ctk.CTkLabel(tx, text=_tr(sub), font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                             anchor="w", justify="left", wraplength=176)
            s.pack(fill="x")
            for w in (fr, cv, tx, b, s):
                try:
                    w.bind("<Button-1>", lambda e, i=idx: _goto(i))
                except Exception:
                    pass
            step_items.append((cv, b))

        _mk_step(0, "Модели для анализа", "Локальная ИИ-модель")
        _mk_step(1, "Модели для озвучки", "Движки голоса")
        _mk_step(2, "Обновление программы", "Версия и обновления")

        # ── страницы шагов ───────────────────────────────────────────────
        pages = []

        def _page(title, subtitle, scroll=False):
            # scroll=True — страница с полосой прокрутки (список моделей не влазит
            # по высоте; просьба Ярослава 09.12.26)
            pg = (ctk.CTkScrollableFrame(right, fg_color="transparent")
                  if scroll else ctk.CTkFrame(right, fg_color="transparent"))
            ctk.CTkLabel(pg, text=_tr(title), font=("Georgia", 19, "bold"),
                         text_color=COLOR_TEXT_MAIN, anchor="w", justify="left"
                         ).pack(fill="x", padx=30, pady=(22, 3))
            ctk.CTkLabel(pg, text=_tr(subtitle), font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                         anchor="w", justify="left", wraplength=524
                         ).pack(fill="x", padx=30, pady=(0, 14))
            pages.append(pg)
            return pg

        def _opt_row(parent, name, desc, size, need, var, locked=False, avail=True,
                     guard=None, need_bold=False):
            """Строка-опция в стиле макета: кружок, название с бейджем, описание,
            справа размер и требования. Клик по строке = выбор (мультивыбор)."""
            row = ctk.CTkFrame(parent, fg_color=COLOR_PANEL, corner_radius=10,
                               border_width=1, border_color=COLOR_BORDER, height=54)
            row.pack(fill="x", padx=30, pady=(0, 6))
            row.pack_propagate(False)
            ind = tk.Canvas(row, width=26, height=26, highlightthickness=0, bd=0,
                            bg=_mode_color(COLOR_PANEL))
            ind.pack(side="left", padx=(14, 0))
            txt = ctk.CTkFrame(row, fg_color="transparent")
            txt.pack(side="left", fill="both", expand=True, padx=(12, 8), pady=7)
            nmrow = ctk.CTkFrame(txt, fg_color="transparent")
            nmrow.pack(fill="x")
            nm = ctk.CTkLabel(nmrow, text=_tr(name), font=(FONT_FAMILY, 12, "bold"),
                              text_color=(COLOR_TEXT_MAIN if (avail or locked)
                                          else COLOR_TEXT_SEC), anchor="w")
            nm.pack(side="left")
            bd = ctk.CTkLabel(nmrow, text="", font=(FONT_FAMILY, 8, "bold"),
                              corner_radius=4, height=15, fg_color="transparent",
                              text_color=COLOR_TEXT_SEC)
            ds = ctk.CTkLabel(txt, text=_tr(desc), font=FONT_TINY,
                              text_color=COLOR_TEXT_SEC, anchor="w", justify="left")
            ds.pack(fill="x", pady=(1, 0))
            rg = ctk.CTkFrame(row, fg_color="transparent")
            rg.pack(side="right", padx=(0, 16))
            # Высоты заданы явно: у CTkLabel по умолчанию 28 px, и правый блок из
            # двух таких подписей вырастал до 54 px — ровно высота карточки. Он
            # непрозрачно перекрывал верхнюю и нижнюю линии рамки в правой части
            # (жалоба Ярослава 17.11.26 «рамка прерывается справа»).
            sz = ctk.CTkLabel(rg, text=_tr(size), font=(FONT_FAMILY, 10, "bold"),
                              height=18, text_color=COLOR_TEXT_SEC, anchor="e",
                              justify="right")
            if str(size).strip():
                sz.pack(anchor="e")
            nd = ctk.CTkLabel(rg, text=_tr(need),
                              font=(FONT_FAMILY, 10, "bold") if need_bold else (FONT_FAMILY, 9),
                              height=16, text_color=COLOR_TEXT_SEC, anchor="e",
                              justify="right")
            if str(need).strip():
                nd.pack(anchor="e")
            # Прогресс скачивания — прямо в строке модели (просьба Ярослава 17.11.26:
            # «полоска должна быть в самой строчке с моделью, а не отдельно сверху»).
            # По умолчанию скрыт; показывается на время загрузки, вместо требования
            # «8 ГБ VRAM», чтобы карточка не выросла выше 54 px.
            ptxt = ctk.CTkLabel(rg, text="", font=(FONT_FAMILY, 8), height=14,
                                text_color=COLOR_TEXT_SEC, anchor="e", justify="right")
            pbar = ctk.CTkProgressBar(rg, height=4, width=118, corner_radius=2,
                                      progress_color=COLOR_ACCENT, fg_color=COLOR_CARD2)
            pbar.set(0)

            class _Row:
                """Совместимость с _apply_setup_preset: cget("state") / select()."""
                __slots__ = ("var", "_state", "_pbar", "_ptxt", "_nd")

                def __init__(self, _var, _state, _pbar=None, _ptxt=None, _nd=None):
                    self.var = _var
                    self._state = _state
                    self._pbar = _pbar
                    self._ptxt = _ptxt
                    self._nd = _nd

                def cget(self, key):
                    return self._state if str(key) == "state" else ""

                def select(self):
                    if self._state != "disabled":
                        self.var.set(True)

                def progress_show(self):
                    """Показать полосу прогресса внутри этой строки."""
                    try:
                        if self._nd is not None:
                            self._nd.pack_forget()
                        self._ptxt.configure(text="")
                        self._ptxt.pack(anchor="e")
                        self._pbar.set(0)
                        self._pbar.pack(anchor="e", pady=(2, 0))
                    except Exception:
                        pass

                def progress(self, pct=None, text=None):
                    try:
                        if text is not None:
                            self._ptxt.configure(text=str(text))
                        if pct is not None:
                            self._pbar.set(max(0.0, min(float(pct), 1.0)))
                    except Exception:
                        pass

                def progress_hide(self):
                    try:
                        self._pbar.pack_forget()
                        self._ptxt.pack_forget()
                        if (self._nd is not None
                                and str(self._nd.cget("text")).strip()):
                            self._nd.pack(anchor="e")
                    except Exception:
                        pass

            obj = _Row(var, "disabled" if (locked or not avail) else "normal",
                       pbar, ptxt, nd)

            def _sync(*_a):
                on = bool(var.get())
                bg = COLOR_ACCENT_SOFT if on else COLOR_PANEL
                try:
                    row.configure(fg_color=bg,
                                  border_color=(COLOR_ACCENT if on else COLOR_BORDER))
                    ind.configure(bg=_mode_color(bg))
                    ind.delete("all")
                    # Галочка «как на картинке» (Ярослав 17.11.26): крупная птичка
                    # с длинным хвостом. Хвост уходит выше квадратика, левый кончик
                    # остаётся внутри. Цвет — прежний акцентный.
                    _bx0, _by0, _bx1, _by1, _br = 3, 8, 19, 24, 4
                    _acc = _mode_color(COLOR_ACCENT)
                    ind.create_polygon(
                        _bx0 + _br, _by0, _bx1 - _br, _by0, _bx1, _by0, _bx1, _by0 + _br,
                        _bx1, _by1 - _br, _bx1, _by1, _bx1 - _br, _by1, _bx0 + _br, _by1,
                        _bx0, _by1, _bx0, _by1 - _br, _bx0, _by0 + _br, _bx0, _by0,
                        smooth=True, splinesteps=18,
                        fill=(_mode_color(COLOR_ACCENT_SOFT) if on else ""),
                        outline=_mode_color(COLOR_ACCENT if on else COLOR_BORDER),
                        width=1.3)
                    if on:
                        ind.create_line(7.5, 13.0, 11.0, 20.5, 22.5, 3.5,
                                        fill=_acc, width=3.2,
                                        capstyle="round", joinstyle="round")
                    if locked:
                        btxt, bcol, bbg = _tr("УЖЕ ЕСТЬ"), COLOR_GREEN, COLOR_GREEN_SOFT
                    elif on and avail:
                        btxt, bcol, bbg = _tr("ВЫБРАНО"), COLOR_ACCENT, COLOR_ACCENT_SOFT
                    else:
                        btxt, bcol, bbg = "", COLOR_TEXT_SEC, "transparent"
                    bd.configure(text=btxt, text_color=bcol, fg_color=bbg)
                    if btxt:
                        bd.pack(side="left", padx=(7, 0))
                    else:
                        bd.pack_forget()
                except Exception:
                    pass

            def _toggle(_e=None):
                if _state["busy"] or locked or not avail:
                    return
                var.set(not var.get())
                if guard is not None:
                    guard()

            for w in (row, ind, txt, nmrow, nm, ds, rg, sz, nd, bd):
                try:
                    w.bind("<Button-1>", _toggle)
                except Exception:
                    pass
            try:
                if avail and not locked:
                    row.configure(cursor="hand2")
            except Exception:
                pass
            var.trace_add("write", _sync)
            _sync()
            return obj

        # ── шаг 1: модели анализа ────────────────────────────────────────
        pg1 = _page("Модели для анализа",
                    "Без модели анализа не работают пересказ, перевод и разметка "
                    "эмоций. Можно поставить несколько — рабочую выберете в главном окне.")
        ctk.CTkLabel(pg1, text="⬇ " + _tr("Скачается с интернета один раз — прогресс, "
                                          "скорость и остаток появятся внизу окна."),
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w",
                     justify="left", wraplength=524).pack(fill="x", padx=30, pady=(0, 8))
        self._setup_llm_vars = {}
        self._setup_rows_llm = {}

        def _llm_guard(clicked):
            if not any(v.get() for v in self._setup_llm_vars.values()):
                clicked.set(True)      # последнюю модель не отдаём: без неё нет анализа

        for _p in self.MODEL_PACKS:
            _note = (_p.get("note_en") if UI_LANG == "en" else _p.get("note")) or ""
            _size = (_p.get("size_text_en") if UI_LANG == "en"
                     else _p.get("size_text")) or ""
            _inst = str(_p.get("name") or "") in (getattr(self, "llm_models", None) or {})
            _var = ctk.BooleanVar(value=_inst if settings_mode
                                  else (_p is self.MODEL_PACKS[0]))
            self._setup_llm_vars[_p["name"]] = _var
            _row_llm = _opt_row(pg1, _p["label"], _note or _tr("пересказ, перевод, разметка эмоций"),
                                _size, _tr("CPU или GPU"), _var, locked=_inst,
                                guard=lambda v=_var: _llm_guard(v))
            self._setup_rows_llm[_p["name"]] = _row_llm
        if settings_mode and not any(v.get() for v in self._setup_llm_vars.values()):
            _first = next(iter(self._setup_llm_vars.values()), None)
            if _first is not None:
                _first.set(True)      # без модели анализ не запустится

        # ── шаг 2: модели озвучки ────────────────────────────────────────
        pg2 = _page("Модели для озвучки",
                    "Движки синтеза речи и их требования к видеопамяти. Можно "
                    "поставить несколько и переключаться в главном окне.")
        ctk.CTkLabel(pg2, text="⬇ " + _tr("Движки большие (3–13,5 ГБ) и скачиваются "
                                          "один раз. У Vox отдельно качается torch ≈2,4 ГБ — "
                                          "внизу видно, что именно и сколько осталось."),
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w",
                     justify="left", wraplength=524).pack(fill="x", padx=30, pady=(0, 6))
        # список моделей не влазит по высоте — прокручиваемая область (09.12.26)
        sbody = ctk.CTkScrollableFrame(pg2, fg_color="transparent", width=560)
        sbody.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 4))

        def _qwen_size_installed(sz):
            old_sz = getattr(self, "qwen_size", "1.7B")
            try:
                self.qwen_size = sz
                return bool(self._qwen_ready("base"))
            except Exception:
                return False
            finally:
                try:
                    self.qwen_size = old_sz
                except Exception:
                    pass

        _vox_ok = bool(gvram and gvram >= 8.0)
        _small_ok = bool(gvram and gvram >= 4.0)
        _q06_ok = bool(gvram and gvram >= 3.5)
        _q17_ok = bool(gvram and gvram >= 5.5)
        _classic_l = bool(self._vox_installed())
        _turbo_l = bool(self._nano_installed())
        _tiny_l = bool(self._vox_extra_weights("tiny"))
        _voxen_l = bool(self._vox_extra_weights("voxen"))
        _q06_l = _qwen_size_installed("0.6B")
        _q17_l = _qwen_size_installed("1.7B")

        self._setup_vox_classic = ctk.BooleanVar(value=_classic_l or _vox_ok)
        self._setup_vox_turbo = ctk.BooleanVar(value=_turbo_l)
        self._setup_vox_tiny = ctk.BooleanVar(value=_tiny_l or (not _vox_ok and _small_ok))
        self._setup_vox_en = ctk.BooleanVar(value=_voxen_l)
        self._setup_q06 = ctk.BooleanVar(value=_q06_l or (_q06_ok and not _q17_ok))
        self._setup_q17 = ctk.BooleanVar(value=_q17_l or _q17_ok)
        self._setup_piper_var = ctk.BooleanVar(value=True)   # в комплекте — только для вида

        _opt_row(sbody, "Piper — очень быстро",
                 _tr("Ирина и Руслан, работает на процессоре"),
                 _tr("без"), _tr("видеокарты"), self._setup_piper_var, locked=True,
                 need_bold=True)
        obj_classic = _opt_row(
            sbody, "Vox — качественно (рекомендуется)",
            _tr("Клон голоса по образцу 5–15 секунд, 26 эмоций"),
            _tr("≈4,5 ГБ"), _tr("8 ГБ VRAM"), self._setup_vox_classic,
            locked=_classic_l, avail=_vox_ok or _classic_l)
        obj_turbo = _opt_row(sbody, "Vox Turbo — на 50% быстрее",
                             _tr("Те же веса, быстрый движок: примерно на 50% быстрее"),
                             _tr("те же веса"), _tr("12 ГБ VRAM"), self._setup_vox_turbo,
                             locked=_turbo_l, avail=(_turbo_l or bool(gvram and gvram >= 12.0)))
        obj_tiny = _opt_row(sbody, "Vox Tiny — только один русский голос",
                            _tr("Маленькая русская модель (4 ГБ)"),
                            _tr("≈3 ГБ"), _tr("4 ГБ VRAM"), self._setup_vox_tiny,
                            locked=_tiny_l, avail=_tiny_l or _small_ok)
        obj_voxen = _opt_row(sbody, "Vox EN/中文 — английский и китайский",
                             _tr("Базовая VoxCPM-0.5B: только английский и китайский"),
                             _tr("≈1,6 ГБ"), _tr("4 ГБ VRAM"), self._setup_vox_en,
                             locked=_voxen_l, avail=_voxen_l or _small_ok)
        self._setup_row_tiny = obj_tiny       # прогресс рисуем в самой строке
        self._setup_row_voxen = obj_voxen
        obj_q17 = _opt_row(sbody, "Qwen3-TTS 1.7B — выразительный",
                           _tr("Клон голоса по образцу и дизайн голоса по описанию"),
                           _tr("≈13,5 ГБ"), _tr("6–8 ГБ VRAM"), self._setup_q17,
                           locked=_q17_l, avail=_q17_l or _q17_ok)
        obj_q06 = _opt_row(sbody, "Qwen3-TTS 0.6B — лёгкий",
                           _tr("Лёгкая модель: клон голоса по образцу"),
                           _tr("≈5 ГБ"), _tr("4 ГБ VRAM"), self._setup_q06,
                           locked=_q06_l, avail=_q06_l or _q06_ok)

        if not gvram:
            ctk.CTkLabel(sbody, text="⚠ " + _tr("нет видеокарты — Vox и Qwen недоступны"),
                         font=FONT_TINY, text_color=COLOR_RED, anchor="w",
                         justify="left", wraplength=524).pack(fill="x", padx=30,
                                                             pady=(2, 0))
        elif gvram < 8.0:
            ctk.CTkLabel(sbody, text="⚠ " + _tr("видеопамяти меньше 8 ГБ — Vox не "
                                              "запустится: ему нужно 8 ГБ, Turbo — 12 ГБ, "
                                              "Tiny хватает 4 ГБ"),
                         font=FONT_TINY, text_color=COLOR_RED, anchor="w",
                         justify="left", wraplength=524).pack(fill="x", padx=30,
                                                             pady=(2, 0))

        # ── шаг 3: обновление программы (просьба Ярослава 18.11.26) ──────
        pg3 = _page("Обновление программы",
                    "Версия и проверка обновлений на GitHub.")
        vcard = ctk.CTkFrame(pg3, fg_color=COLOR_CARD, corner_radius=10,
                             border_width=1, border_color=COLOR_BORDER)
        vcard.pack(fill="x", padx=30, pady=(2, 8))
        vin = ctk.CTkFrame(vcard, fg_color="transparent")
        vin.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(vin, text=f"FAIR {APP_VERSION}", font=(FONT_FAMILY, 16, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x")
        try:
            _bdate = time.strftime("%d.%m.%Y", time.localtime(os.path.getmtime(__file__)))
        except Exception:
            _bdate = "—"
        ctk.CTkLabel(vin, text=_tr("Сборка") + f": {_bdate} · Python {sys.version.split()[0]}",
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w",
                     justify="left").pack(fill="x", pady=(2, 0))
        ctk.CTkLabel(vin, text=_tr("Папка") + f": {BASE_DIR}", font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                     wraplength=470).pack(fill="x", pady=(1, 0))
        upd_lbl = ctk.CTkLabel(pg3, text=_tr("Обновления ставятся с GitHub: ")
                               + self.UPDATE_REPO, font=FONT_TINY,
                               text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                               wraplength=524)
        upd_lbl.pack(fill="x", padx=30, pady=(0, 9))
        row3 = ctk.CTkFrame(pg3, fg_color="transparent")
        row3.pack(fill="x", padx=30)
        upd_state = {"url": f"https://github.com/{self.UPDATE_REPO}/releases"}

        def _open_release():
            try:
                import webbrowser
                webbrowser.open(upd_state["url"])
            except Exception as e:
                print(f"⚠️ обновление: {e}")

        btn_dl = ctk.CTkButton(row3, text=_tr("Скачать обновление"), height=34,
                               corner_radius=8, font=FONT_SMALL, fg_color=COLOR_BRAND,
                               hover_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT,
                               command=_open_release)

        def _check_upd():
            btn_check.configure(state="disabled", text=_tr("Проверяю…"))
            upd_lbl.configure(text=_tr("Смотрю GitHub…"))

            def work_upd():
                latest, url, err = self._latest_release()

                def apply():
                    try:
                        btn_check.configure(state="normal",
                                            text=_tr("Проверить обновления"))
                    except Exception:
                        pass
                    if err:
                        upd_lbl.configure(text="⚠ " + err)
                        return
                    if latest and self._version_tuple(latest) > self._version_tuple(APP_VERSION):
                        upd_state["url"] = url
                        upd_lbl.configure(text="🎉 " + _tr("Доступна версия") + f" {latest}"
                                          + " · " + _tr("открыть страницу загрузки"))
                        btn_dl.pack(side="left", padx=(0, 8))
                    else:
                        upd_lbl.configure(text="✅ " + _tr("У вас последняя версия")
                                          + f" ({APP_VERSION})")
                        btn_dl.pack_forget()
                self._ui(apply)
            threading.Thread(target=work_upd, daemon=True).start()

        btn_check = ctk.CTkButton(row3, text=_tr("Проверить обновления"), height=34,
                                  corner_radius=8, font=FONT_SMALL, fg_color="transparent",
                                  border_width=1, border_color=COLOR_BORDER,
                                  text_color=COLOR_TEXT_MAIN, hover_color=COLOR_CARD,
                                  command=_check_upd)
        btn_check.pack(side="left", padx=(0, 8))
        ctk.CTkButton(row3, text="❤ " + _tr("Поблагодарить автора"), height=34,
                      corner_radius=8, font=FONT_SMALL, fg_color="transparent",
                      border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_ACCENT, hover_color=COLOR_CARD,
                      command=self._open_donate_page).pack(side="left")

        # ── подвал: приватность и кнопки (как в макете) ─────────────────
        def _primary_text(i):
            if i == 2:
                return _tr("Готово")
            if settings_mode:
                return _tr("Применить и докачать")
            return _tr("Далее") if i == 0 else _tr("Установить выбранное")

        def _on_primary():
            if _state["busy"]:
                return
            if _state["step"] == 2:      # третий шаг — только «Готово»
                try:
                    dlg.destroy()
                except Exception:
                    pass
                return
            if not settings_mode and _state["step"] == 0:
                _goto(1)
                return
            _state["busy"] = True
            try:
                btn_primary.configure(state="disabled", text=_tr("Установка…"))
                btn_back.configure(state="disabled")
                btn_skip.configure(state="disabled")
                # отдельной карточки «Загрузка» больше нет: прогресс идёт в строке
                # той модели, которая качается (просьба Ярослава 17.11.26)
            except Exception:
                pass
            threading.Thread(target=work, daemon=True).start()

        foot = ctk.CTkFrame(right, fg_color="transparent")
        foot.pack(side="bottom", fill="x")
        ctk.CTkFrame(foot, fg_color=COLOR_BORDER, height=1).pack(fill="x", padx=30)
        frow = ctk.CTkFrame(foot, fg_color="transparent")
        frow.pack(fill="x", padx=30, pady=12)
        btn_primary = ctk.CTkButton(frow, text=_primary_text(_state["step"]),
                                    width=(176 if settings_mode else 150),
                                    height=36, corner_radius=8, font=FONT_SUBHEADER,
                                    fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                                    text_color=COLOR_ON_ACCENT, command=_on_primary)
        btn_primary.pack(side="right")
        self._setup_primary = btn_primary      # для проб/смоуков (кнопка «Далее/Готово»)
        btn_skip = ctk.CTkButton(frow, text=(_tr("Закрыть") if settings_mode
                                             else _tr("Пропустить")),
                                 width=92, height=36, corner_radius=8, font=FONT_NORMAL,
                                 fg_color="transparent", border_width=1,
                                 border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                                 hover_color=COLOR_CARD,
                                 command=lambda: (self._setup_cancel.set(), dlg.destroy()))
        btn_skip.pack(side="right", padx=(8, 0))
        btn_back = ctk.CTkButton(frow, text=_tr("Назад"), width=86, height=36,
                                 corner_radius=8, font=FONT_NORMAL, fg_color="transparent",
                                 border_width=1, border_color=COLOR_BORDER,
                                 text_color=COLOR_TEXT_MAIN, hover_color=COLOR_CARD,
                                 command=lambda: _goto(0))

        # ── карточка загрузки: появляется при установке ─────────────────
        # Живёт внутри подвала, над кнопками: так она гарантированно видна
        # целиком и не вытесняется прокручиваемой страницей (11.12.26).
        dlcard = ctk.CTkFrame(foot, fg_color=COLOR_CARD, corner_radius=8,
                              border_width=1, border_color=COLOR_BORDER)
        dltop = ctk.CTkFrame(dlcard, fg_color="transparent")
        dltop.pack(fill="x", padx=14, pady=(9, 0))
        dl_title = ctk.CTkLabel(dltop, text=_tr("Скачивание"), font=(FONT_FAMILY, 10, "bold"),
                                text_color=COLOR_TEXT_MAIN)
        dl_title.pack(side="left")
        ctk.CTkLabel(dltop, text=_tr("можно свернуть — докачается"),
                     font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SEC
                     ).pack(side="right")
        bar = ctk.CTkProgressBar(dlcard, height=6, corner_radius=3,
                                 progress_color=COLOR_ACCENT, fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=14, pady=(7, 5))
        info = ctk.CTkLabel(dlcard, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                            anchor="w", justify="left", wraplength=520)
        info.pack(fill="x", padx=14, pady=(0, 9))

        # ── переключение шагов ───────────────────────────────────────────
        def _goto(i):
            if _state["busy"] and i != _state["step"]:
                return
            _state["step"] = i
            self._setup_step = i
            for j, pg in enumerate(pages):
                try:
                    if j == i:
                        pg.pack(fill="both", expand=True)
                    else:
                        pg.pack_forget()
                except Exception:
                    pass
            for j, (cv, t_lbl) in enumerate(step_items):
                try:
                    cv.delete("all")
                    if j == i:
                        cv.create_oval(1, 1, 25, 25, fill=_mode_color(COLOR_ACCENT),
                                       outline="")
                        cv.create_text(13, 13, text=str(j + 1),
                                       fill=_mode_color(COLOR_ON_ACCENT),
                                       font=(FONT_FAMILY, 9, "bold"))
                        t_lbl.configure(text_color=COLOR_ACCENT)
                    elif j < i:
                        cv.create_oval(1, 1, 25, 25, fill=_mode_color(COLOR_GREEN_SOFT),
                                       outline="")
                        cv.create_text(13, 13, text="✓",
                                       fill=_mode_color(COLOR_GREEN),
                                       font=(FONT_FAMILY, 11, "bold"))
                        t_lbl.configure(text_color=COLOR_TEXT_MAIN)
                    else:
                        cv.create_oval(2, 2, 24, 24, outline=_mode_color(COLOR_BORDER))
                        cv.create_text(13, 13, text=str(j + 1),
                                       fill=_mode_color(COLOR_TEXT_SEC),
                                       font=(FONT_FAMILY, 9, "bold"))
                        t_lbl.configure(text_color=COLOR_TEXT_SEC)
                except Exception:
                    pass
            try:
                step_lbl.configure(text=_tr(f"ШАГ {min(i + 1, 3)} ИЗ 3"))
                if i == 0:
                    btn_back.pack_forget()
                else:
                    btn_back.pack(side="right", padx=(8, 0), before=btn_skip)
                if not _state["busy"]:
                    btn_primary.configure(text=_primary_text(i))
            except Exception:
                pass

        self._setup_boxes = {"vox": (obj_classic,), "vox_classic": (obj_classic,),
                             "0.6B": obj_q06, "1.7B": obj_q17}
        self._setup_goto = _goto
        self._apply_setup_preset(preset)
        _goto(_state["step"])

        # ── загрузка выбранного: прежняя логика, прогресс в карточке ─────
        def set_info(t, row=None):
            """Текст прогресса — в карточку «Скачивание» и в строку модели.
            Карточка видна всегда, пока идёт загрузка: по ней понятно, что
            приложение качает и сколько осталось."""
            r = row if row is not None else _state.get("row")
            try:
                if dlg.winfo_exists():
                    info.configure(text=str(t))
            except Exception:
                pass
            try:
                if r is not None:
                    r.progress(None, str(t))
            except Exception:
                pass

        def set_bar(v, row=None):
            r = row if row is not None else _state.get("row")
            try:
                if dlg.winfo_exists():
                    bar.set(max(0.0, min(float(v), 1.0)))
            except Exception:
                pass
            try:
                if r is not None:
                    r.progress(max(0.0, min(float(v), 1.0)))
            except Exception:
                pass

        def _show_dl(title=None):
            try:
                if title is not None:
                    dl_title.configure(text=str(title))
                dlcard.pack(side="top", fill="x", padx=30, pady=(8, 0), before=frow)
            except Exception:
                pass

        def _hide_dl():
            try:
                dlcard.pack_forget()
            except Exception:
                pass

        class _RowProxy:
            """Адаптер под _download_model: bar.set(v) / info.configure(text=...)."""
            __slots__ = ("_r",)

            def __init__(self, row):
                self._r = row

            def set(self, v):
                self._r.progress(v)

            def configure(self, **kw):
                if "text" in kw:
                    self._r.progress(None, kw["text"])

        _ui_thread = self._ui     # замыкание: внутри прокси self — это прокси

        class _CardProxy:
            """Прогресс сразу в строку модели И в карточку «Скачивание»:
            Ярослав просил видеть, что и сколько качается, прямо в окне."""
            __slots__ = ("_r",)

            def __init__(self, row):
                self._r = row

            def set(self, v):
                if self._r is not None:
                    self._r.progress(v)
                _ui_thread(bar.set, max(0.0, min(float(v), 1.0)))

            def configure(self, **kw):
                if "text" in kw:
                    if self._r is not None:
                        self._r.progress(None, kw["text"])
                    _ui_thread(info.configure, text=kw["text"])

        def _idle_again(msg=None):
            _state["busy"] = False
            _hide_dl()
            try:
                if msg:
                    info.configure(text=str(msg))
                btn_primary.configure(state="normal", text=_tr("Повторить"))
                btn_back.configure(state="normal")
                btn_skip.configure(state="normal")
            except Exception:
                pass

        def _done_state():
            _state["busy"] = False
            _hide_dl()
            try:
                btn_primary.configure(state="normal", text=_tr("Готово"),
                                      command=lambda: (self._setup_cancel.set(),
                                                       dlg.destroy()))
                btn_back.pack_forget()
                btn_skip.configure(state="normal")
            except Exception:
                pass

        def work():
            _flog("установка: старт")
            self._ui(_show_dl, _tr("Скачивание"))
            failed = {"v": False}
            try:
                # 09.11.26: моделей может быть отмечено несколько (все три или минимум
                # одну) — качаем выбранные по очереди, уже скачанные пропускаем
                _llm_packs = self._setup_llm_chosen()
                if not _llm_packs and not self._setup_cancel.is_set():
                    self._ui(_idle_again, _tr("Отметьте минимум одну модель для анализа"))
                    return
                for pack in _llm_packs:
                    if self._setup_cancel.is_set():
                        break
                    self._dl_pack = pack   # качаем выбранные модели по очереди
                    gguf_final = os.path.join(self.BASE_DIR, "models_llm", pack["name"])
                    # модель может лежать вне models_llm (добавлена вручную) — тогда
                    # повторно её НЕ качаем: в списке она уже есть и работает
                    _have = (getattr(self, "llm_models", None) or {}).get(pack["name"])
                    if os.path.isfile(gguf_final) or (_have and os.path.isfile(_have)):
                        continue
                    self._ui(_show_dl, _tr("Скачивается") + f" · {pack['label']}")
                    set_info(_tr(f"1 · {pack['label']} ({pack['size_text']}) "
                                 "+ сборка для видеокарты…"))
                    _row = self._setup_rows_llm.get(pack.get("name"))
                    _state["row"] = _row
                    if _row is not None:
                        self._ui(_row.progress_show)
                    holder = ctk.CTkToplevel(self)
                    holder.withdraw()
                    btnfake = ctk.CTkButton(holder, text="")
                    self._dl_cancel = self._setup_cancel
                    self._download_model(holder,
                                         _CardProxy(_row),
                                         _CardProxy(_row),
                                         btnfake)
                    if _row is not None:
                        self._ui(_row.progress_hide)

                    def _kill_holder(h=holder):
                        try:
                            if h.winfo_exists():
                                h.destroy()
                        except Exception:
                            pass
                    self._ui(_kill_holder)
                    if self._setup_cancel.is_set():
                        self._ui(_idle_again, _tr("Установка прервана — продолжите позже"))
                        return
                    if not os.path.isfile(gguf_final):
                        self._ui(_idle_again, _tr("Модель анализа не докачалась — "
                                                  "попробуйте ещё раз"))
                        return
                if (self._setup_vox_turbo.get() or self._setup_vox_classic.get()
                        or self._setup_vox_tiny.get() or self._setup_vox_en.get()) \
                        and not self._vox_installed() and not self._setup_cancel.is_set():
                    _state["row"] = obj_classic
                    self._ui(obj_classic.progress_show)
                    self._ui(_show_dl, "Vox · " + _tr("среда и пакеты"))
                    set_info(_tr("2 · Голосовой движок Vox: GPU-среда…"))
                    self._vox_cancelled = False

                    def vprog(t, v):
                        t = str(t)
                        set_info("Vox · " + t)
                        low = t.lower()
                        if "torch для видеокарты" in low:
                            self._ui(_show_dl, "Vox · скачивается torch (2,4 ГБ)")
                        elif "torch + voxcpm" in low:
                            self._ui(_show_dl, "Vox · пакеты движка")
                        elif low.startswith("python"):
                            self._ui(_show_dl, "Vox · Python")
                        if v is not None:
                            set_bar(v)

                    def vline(line):
                        if self._setup_cancel.is_set():
                            self._vox_cancelled = True
                            p = getattr(self, "_vox_proc", None)
                            try:
                                if p is not None and p.poll() is None:
                                    p.kill()
                            except Exception:
                                pass
                        s = str(line)
                        # служебная строка pip не должна перетирать прогресс
                        # (проценты, скорость и остаток уже рисует vprog)
                        if re.match(r"^Progress \d+ of \d+\s*$", s):
                            return
                        set_info("Vox · " + s[:120])

                    ok, detail = self._vox_install_work(vprog, vline)
                    if ok:
                        self._ui(self._vox_ready)
                    elif not self._setup_cancel.is_set():
                        set_info(_tr("Vox не установлен: ") + str(detail)[-160:])
                    self._ui(obj_classic.progress_hide)
                if self._setup_vox_turbo.get() and not self._nano_installed() \
                        and self._vox_installed() and not self._setup_cancel.is_set():
                    _state["row"] = obj_turbo
                    self._ui(obj_turbo.progress_show)
                    set_info(_tr("2 · Vox Turbo: установка быстрого варианта…"))
                    self._vox_cancelled = False

                    def nline(line):
                        if self._setup_cancel.is_set():
                            self._vox_cancelled = True
                            p = getattr(self, "_vox_proc", None)
                            try:
                                if p is not None and p.poll() is None:
                                    p.kill()
                            except Exception:
                                pass
                        set_info("Vox Turbo · " + str(line)[:120])

                    ok_n, detail_n = self._nano_pip_install(nline)
                    if ok_n:
                        self._nano_ok = True
                    elif not self._setup_cancel.is_set():
                        set_info(_tr("Vox Turbo не установлен: ") + str(detail_n)[-160:])
                if self._setup_vox_tiny.get() and not self._vox_extra_weights("tiny") \
                        and not self._setup_cancel.is_set():
                    _ti = self.VOX_EXTRA_VARIANTS["tiny"]
                    self._ui(obj_tiny.progress_show)
                    try:
                        self._hf_download_progress(
                            _ti["repo"], os.path.join(self.BASE_DIR, _ti["local"]),
                            _tr("Vox Tiny"),
                            lambda t: (obj_tiny.progress(None, t), set_info(t)),
                            lambda v: (obj_tiny.progress(v), set_bar(v)))
                    except Exception as e:
                        failed["v"] = True
                        _flog(f"Vox Tiny: ошибка — {e}")
                        if not self._setup_cancel.is_set():
                            set_info(_tr("Vox Tiny не установлен: ") + str(e)[-160:])
                    self._ui(obj_tiny.progress_hide)
                if self._setup_vox_en.get() and not self._vox_extra_weights("voxen") \
                        and not self._setup_cancel.is_set():
                    _ve = self.VOX_EXTRA_VARIANTS["voxen"]
                    self._ui(obj_voxen.progress_show)
                    try:
                        self._hf_download_progress(
                            _ve["repo"], os.path.join(self.BASE_DIR, _ve["local"]),
                            _tr("Vox EN/中文"),
                            lambda t: (obj_voxen.progress(None, t), set_info(t)),
                            lambda v: (obj_voxen.progress(v), set_bar(v)))
                    except Exception as e:
                        failed["v"] = True
                        _flog(f"Vox EN/中文: ошибка — {e}")
                        if not self._setup_cancel.is_set():
                            set_info(_tr("Vox EN/中文 не установлен: ") + str(e)[-160:])
                    self._ui(obj_voxen.progress_hide)
                _q_sizes = [s for s, on in (("0.6B", self._setup_q06.get()),
                                            ("1.7B", self._setup_q17.get())) if on]
                if _q_sizes and not self._setup_cancel.is_set():
                    set_info(f"Qwen3-TTS {' + '.join(_q_sizes)}\u2026")

                    if not self._qwen_installed() and not self._setup_cancel.is_set():
                        if not self._vox_installed():
                            set_info(_tr("GPU-среда для Qwen (≈2,5 ГБ)…"))
                            self._vox_cancelled = False

                            def qenv_prog(t, v):
                                set_info("Qwen · " + str(t))
                                if v is not None:
                                    set_bar(v)

                            def qenv_line(line):
                                if self._setup_cancel.is_set():
                                    self._vox_cancelled = True
                                    p = getattr(self, "_vox_proc", None)
                                    try:
                                        if p is not None and p.poll() is None:
                                            p.kill()
                                    except Exception:
                                        pass
                                set_info("Qwen · " + str(line)[:120])

                            ok_env, detail_env = self._vox_install_work(qenv_prog, qenv_line)
                            if ok_env:
                                self._ui(self._vox_ready)
                            elif not self._setup_cancel.is_set():
                                self._ui(_idle_again,
                                         _tr("GPU-среда не установлена: ")
                                         + str(detail_env)[-160:])
                                return
                        if not self._setup_cancel.is_set():
                            set_info(_tr("Пакет Qwen3-TTS (≈30 МБ)…"))

                            def qpkg_line(line):
                                if self._setup_cancel.is_set():
                                    return
                                m = re.search(r"Progress (\d+) of (\d+)", line)
                                if m:
                                    cur, tot = int(m.group(1)), max(1, int(m.group(2)))
                                    set_info(_tr("Пакет Qwen3-TTS")
                                             + f" {int(100 * cur / tot)}%")
                                else:
                                    set_info("Qwen · " + str(line)[:120])

                            ok_pkg, detail_pkg = self._qwen_pip_install(qpkg_line)
                            if not ok_pkg and not self._setup_cancel.is_set():
                                set_info(_tr("Пакет qwen-tts не установлен: ")
                                         + str(detail_pkg)[-160:])

                    for _sz in _q_sizes:          # 0.6B и/или 1.7B — по очереди
                        if self._setup_cancel.is_set():
                            break
                        self.qwen_size = _sz

                        def qprog(p, name, _s=_sz):
                            set_info(f"Qwen {_s}: {p:.0f}% \u00b7 {name}")
                            set_bar(p / 100.0)

                        self._qwen_fetch(list(self._qwen_repos().keys()),
                                         on_progress=qprog, cancel=self._setup_cancel)
                    if "1.7B" in _q_sizes:
                        self.qwen_size = "1.7B"   # обе — движком по умолчанию старшая
                    elif "0.6B" in _q_sizes:
                        self.qwen_size = "0.6B"
                    self.save_settings()
                if self._setup_cancel.is_set():
                    self._ui(_idle_again, _tr("Установка прервана — продолжите позже"))
                    return
                if failed["v"]:
                    # ничего не «Готово», если что-то не скачалось: пусть можно
                    # нажать «Повторить» и докачать с места (18.11.26)
                    self._ui(_idle_again, _tr("Не всё скачалось — нажмите «Повторить»"))
                    return
                self._ui(self._refresh_voices)
                self._ui(self._mark_setup_done)
                if settings_mode:
                    self._ui(self._after_settings_apply)
                set_info("\u2705 " + _tr("Установка завершена — можно работать"))
                self._ui(_done_state)
            except Cancelled:
                _flog("установка: отменена")
                self._ui(_idle_again, _tr("Установка прервана — продолжите позже"))
            except Exception as e:
                print(f"❌ Первичная установка: {e}")
                try:
                    import traceback as _tb
                    _flog("установка: ОШИБКА " + _tb.format_exc()[-1600:])
                except Exception:
                    pass
                self._ui(_idle_again, f"❌ {e}")

        btn_primary.configure(command=_on_primary)

    def _auto_install_voices(self):
        """Первый запуск: докачиваем русские голоса Ирина и Руслан (≈126 МБ)."""
        missing = [(n, s) for n, s in self.AUTO_VOICES if not os.path.isfile(self._voice_file(n))]
        if not missing or getattr(self, "voices_seeded", False):
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Голоса Piper"))
        dlg.geometry("520x215")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._auto_voices_dialog = dlg
        self._voice_cancel = threading.Event()

        body = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(body, text=_tr("Устанавливаются голоса"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(16, 4))
        ctk.CTkLabel(body, font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left",
                     wraplength=460,
                     text=_tr("Ирина и Руслан, ≈126 МБ — один раз, дальше работают без интернета.")
                     ).pack(padx=16, anchor="w")
        bar = ctk.CTkProgressBar(body, height=10, corner_radius=6, progress_color="#c6763a",
                                 fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=16, pady=(14, 6))
        info = ctk.CTkLabel(body, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w")
        info.pack(fill="x", padx=16)
        ctk.CTkButton(body, text=_tr("Отмена"), width=110, height=30, corner_radius=R_PANEL,
                      font=FONT_SMALL, fg_color="transparent", border_width=1,
                      border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                      hover_color=COLOR_CARD,
                      command=lambda: self._voice_cancel.set()).pack(anchor="e", padx=16, pady=8)

        total_files = len(missing)

        def work():
            try:
                for idx, (name, suffix) in enumerate(missing, start=1):
                    if self._voice_cancel.is_set():
                        self.after(0, lambda: info.configure(text=_tr("Отменено")))
                        return
                    onnx = os.path.join(self.BASE_DIR, "models", name + ".onnx")
                    t0 = time.time()

                    def progress(done, total, nm=name, i=idx, t_start=t0):
                        base = (i - 1) / total_files
                        part = (done / total / total_files) if total else 0
                        pct = min(base + part, 1.0)
                        speed = done / max(0.3, time.time() - t_start) / 1048576
                        left = (total - done) / max(speed, 0.01)
                        eta = (f"{int(left) // 60} мин" if left >= 60
                               else f"{int(left)} с")
                        self._ui(bar.set, pct)
                        self._ui(info.configure,
                                 text=f"{nm}: {done / 1048576:,.0f} / {total / 1048576:,.0f} "
                                      + _tr("МБ") + f" · {pct * 100:.0f}% · "
                                      + f"{speed:.1f} " + _tr("МБ/с") + f" · ~{eta}")

                    ok = self._fetch_file(self.PIPER_BASE + suffix + ".onnx", onnx,
                                          progress, self._voice_cancel)
                    if ok:
                        ok = self._fetch_file(self.PIPER_BASE + suffix + ".onnx.json",
                                              onnx + ".json", None, self._voice_cancel)
                    if not ok:
                        return
                self.after(0, self._auto_voices_done)
            except Exception as e:
                msg = f"{_tr('Ошибка загрузки')}: {e}"
                self.after(0, lambda: info.configure(text=msg))

        threading.Thread(target=work, daemon=True).start()

    def _auto_voices_done(self):
        self.voices_seeded = True
        try:
            if getattr(self, "_auto_voices_dialog", None) is not None:
                self._auto_voices_dialog.destroy()
        except Exception:
            pass
        self._refresh_voices()
        self.update_status(f"✅ {_tr('Голоса Ирина и Руслан установлены')}")
        self.after(500, self._first_run_chain)   # дальше — Vox, потом модель анализа

    def _refresh_voices(self, select=None):
        """Пересобрать список голосов после установки нового."""
        self.after(60, self._sync_docbar_voice)
        self.scan_models()
        try:
            if self.current_engine == "Piper":
                self.tts_combo.configure(values=sorted(self.tts_models.keys()))
            else:
                self.tts_combo.configure(values=self.voice_values(
                    self.current_engine if self.current_engine in ("Vox", "Qwen") else None))
        except Exception:
            pass
        if select:
            try:
                self.tts_combo.set(select)
                self.current_tts_name = select
            except Exception:
                pass
        self.save_settings()
        if getattr(self, "_voices_on", False):
            try:
                self._voices_fill()
            except Exception:
                pass

    def _open_piper_voices(self):
        """Окно «Голоса Piper»: скачать готовый голос или импортировать файл."""
        old = getattr(self, "_voices_dialog", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Голоса Piper"))
        dlg.geometry("580x470")
        _center_on_parent(dlg)
        dlg.resizable(False, True)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._voices_dialog = dlg
        self._voice_cancel = threading.Event()

        body = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(body, text=_tr("Голоса Piper"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(14, 2))
        ctk.CTkLabel(body, font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left",
                     wraplength=500,
                     text=_tr("Голоса Irina и Ruslan — CC BY-NC-SA: только для личного "
                              "использования, в публичную сборку не входят.")
                     ).pack(padx=16, anchor="w", pady=(0, 8))

        bar = ctk.CTkProgressBar(body, height=8, corner_radius=4, progress_color="#c6763a",
                                 fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=16, pady=(0, 4))
        info = ctk.CTkLabel(body, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w")
        info.pack(fill="x", padx=16)

        rows = ctk.CTkScrollableFrame(body, fg_color="transparent", height=250)
        rows.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        rows.grid_columnconfigure(0, weight=1)

        for i, (name, caption, suffix, lic) in enumerate(self.PIPER_VOICES):
            installed = os.path.isfile(self._voice_file(name))
            row = ctk.CTkFrame(rows, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", pady=2)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(row, text=caption, font=FONT_SMALL, anchor="w",
                         text_color=COLOR_TEXT_MAIN).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(row, text=lic, font=FONT_TINY, anchor="w",
                         text_color=COLOR_TEXT_SEC).grid(row=1, column=0, sticky="w")
            btn = ctk.CTkButton(row, text=_tr("Установлен") if installed else _tr("Скачать"),
                                width=110, height=26, corner_radius=R_PANEL, font=FONT_TINY,
                                fg_color=COLOR_FILL_SOFT if installed else "#c6763a",
                                hover_color=COLOR_SELECT if installed else "#a95f2c",
                                text_color=COLOR_TEXT_MAIN if installed else COLOR_ON_ACCENT,
                                state="disabled" if installed else "normal")
            btn.configure(command=lambda n=name, s=suffix, b=btn: self._install_piper_voice(
                n, s, dlg, b, bar, info))
            btn.grid(row=0, column=1, rowspan=2, padx=(10, 0))

        foot = ctk.CTkFrame(body, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkButton(foot, text=_tr("Закрыть"), width=100, height=30, corner_radius=R_PANEL,
                      font=FONT_SMALL, fg_color="transparent", border_width=1,
                      border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                      hover_color=COLOR_CARD, command=dlg.destroy).pack(side="right")
        ctk.CTkButton(foot, text=_tr("Свой Piper (.onnx)…"), width=200, height=30,
                      corner_radius=R_PANEL, font=FONT_SMALL, fg_color="#c6763a",
                      hover_color="#a95f2c", text_color=COLOR_ON_ACCENT,
                      command=lambda: self._import_piper_voice(dlg, info)).pack(side="left")

    def _import_piper_voice(self, dlg, info):
        """Свой голос Piper: выбрать на компьютере name.onnx (+ name.onnx.json рядом)."""
        path = filedialog.askopenfilename(
            parent=dlg, title=_tr("Импорт голоса Piper"),
            filetypes=[(_tr("Модель Piper (.onnx)"), "*.onnx"), (_tr("Все файлы"), "*.*")])
        if not path:
            return
        src = os.path.abspath(path)
        name = os.path.splitext(os.path.basename(src))[0]
        name = re.sub(r"[^\w.\-]", "_", name) or "my_voice"

        cfg = os.path.splitext(src)[0] + ".onnx.json"     # стандарт Piper
        if not os.path.isfile(cfg):
            cfg = src + ".json"
        if not os.path.isfile(cfg):
            messagebox.showwarning("FAIR", _tr(
                "Для импорта голоса нужны два файла рядом: name.onnx и name.onnx.json "
                "— стандартный набор Piper."))
            return
        try:
            json.loads(open(cfg, encoding="utf-8").read())
        except Exception:
            messagebox.showwarning("FAIR",
                                   f"{_tr('Конфиг голоса повреждён')}: {os.path.basename(cfg)}")
            return

        folder = os.path.join(self.BASE_DIR, "models")
        os.makedirs(folder, exist_ok=True)
        dst = self._voice_file(name)
        n = 2
        while os.path.exists(dst):
            dst = self._voice_file(f"{name}-{n}")
            n += 1
        name = os.path.splitext(os.path.basename(dst))[0]
        try:
            shutil.copy2(src, dst)
            shutil.copy2(cfg, dst + ".json")
        except Exception as e:
            messagebox.showwarning("FAIR", f"{_tr('Ошибка загрузки')}: {e}")
            return
        self._refresh_voices(select=name)
        try:
            info.configure(text=f"{_tr('Голос импортирован')}: {name}")
        except Exception:
            pass
        self.update_status(f"✅ {_tr('Голос импортирован')}: «{name}»")

    def _install_piper_voice(self, name, suffix, dlg, btn, bar, info):
        """Скачать голос (.onnx + .json) в models/ с прогрессом."""
        folder = os.path.join(self.BASE_DIR, "models")
        os.makedirs(folder, exist_ok=True)
        onnx = os.path.join(folder, name + ".onnx")
        cancel = self._voice_cancel

        def progress(done, total):
            pct = (done / total) if total else 0
            self._ui(bar.set, min(pct, 1.0))
            self._ui(info.configure,
                     text=f"{name}: {done / 1048576:,.0f} / {total / 1048576:,.0f} " + _tr("МБ"))

        def work():
            try:
                self._ui(btn.configure, text=_tr("Загрузка…"), state="disabled")
                ok = self._fetch_file(self.PIPER_BASE + suffix + ".onnx", onnx, progress, cancel)
                if ok:
                    ok = self._fetch_file(self.PIPER_BASE + suffix + ".onnx.json",
                                          onnx + ".json", None, cancel)
                if ok:
                    self.after(0, self._voice_ready, name, btn, info)
                else:
                    self._ui(btn.configure, text=_tr("Скачать"), state="normal")
            except Exception as e:
                msg = f"{_tr('Ошибка загрузки')}: {e}"
                self._ui(info.configure, text=msg)
                self._ui(btn.configure, text=_tr("Повторить"), state="normal")

        threading.Thread(target=work, daemon=True).start()

    def _voice_ready(self, name, btn, info):
        self._refresh_voices(select=name)
        try:
            btn.configure(text=_tr("Установлен"), state="disabled", fg_color=COLOR_FILL_SOFT,
                          text_color=COLOR_TEXT_MAIN)
        except Exception:
            pass
        info.configure(text=f"{_tr('Голос установлен')}: {name}")
        self.update_status(f"✅ {_tr('Голос установлен')}: «{name}»")

    def _init_fonts(self):
        global FONT_FAMILY, FONT_HEADER, FONT_SUBHEADER, FONT_NORMAL, FONT_SMALL, FONT_TINY
        global FONT_READ, FONT_DISPLAY, FONT_SECTION
        fam = FONT_FAMILY
        serif = "Georgia"
        try:
            import tkinter.font as tkfont
            families = set(tkfont.families(self))
            for cand in ("Segoe UI Variable Text", "Segoe UI Variable", "Segoe UI"):
                if cand in families:
                    fam = cand
                    break
            # Literata — шрифт макета; если её нет, Georgia есть в любой Windows
            for cand in ("Literata", "PT Serif", "Cambria", "Georgia"):
                if cand in families:
                    serif = cand
                    break
        except Exception:
            pass
        FONT_FAMILY = fam
        FONT_HEADER = (fam, 18, "bold")
        FONT_SUBHEADER = (fam, 13, "bold")
        FONT_NORMAL = (fam, 12)
        FONT_SMALL = (fam, 11)
        FONT_TINY = (fam, 10)
        FONT_READ = (serif, 15)
        FONT_DISPLAY = (serif, 26)
        FONT_SECTION = (fam, 9, "bold")

    # ---------- масштаб интерфейса (08.12.26) ----------
    def _load_ui_scale(self):
        """Масштаб из settings.json — читаем ДО создания виджетов."""
        try:
            fp = os.path.join(DATA_DIR, "settings.json")
            with open(fp, encoding="utf-8") as f:
                v = float(json.load(f).get("ui_scale", 1.0) or 1.0)
        except Exception:
            v = 1.0
        return max(UI_SCALE_MIN, min(UI_SCALE_MAX, round(v, 2)))

    def _fit_ui_scale(self, scale):
        """Не даём окну вылезти за экран: база 1400×880, масштаб режем по шагу 10 %."""
        try:
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        except Exception:
            return max(UI_SCALE_MIN, min(UI_SCALE_MAX, scale))
        fit = min((sw - 60) / 1400.0, (sh - 90) / 880.0)
        fit = int(fit * 10) / 10.0
        fit = max(UI_SCALE_MIN, min(UI_SCALE_MAX, fit))
        return max(UI_SCALE_MIN, min(scale, fit))

    def _ui_scale_step(self, delta):
        """A+ / A−: шаг 10 %, 100…200 %. Применяется после перезапуска."""
        cur = round(float(getattr(self, "ui_scale", 1.0)) + delta, 2)
        cur = max(UI_SCALE_MIN, min(UI_SCALE_MAX, cur))
        if abs(cur - getattr(self, "ui_scale", 1.0)) < 0.001:
            return
        self.ui_scale = cur
        self.save_settings()
        _lim = self._fit_ui_scale(cur)
        msg = f"Масштаб интерфейса {int(round(cur * 100))} % — перезапуск…"
        if _lim < cur - 0.001:
            msg = (f"Масштаб {int(round(cur * 100))} %, но экран позволяет "
                   f"{int(round(_lim * 100))} % — применю его. Перезапуск…")
        self.update_status(msg)
        self.after(700, self._restart_app)

    def _restart_app(self):
        """Перезапуск с новым масштабом БЕЗ пустого экрана: сначала стартует новая
        копия (env FAIR_SCALE_HANDOFF=1), старая закрывается, когда её окно появилось."""
        try:
            import subprocess
            env = dict(os.environ)
            env["FAIR_SCALE_HANDOFF"] = "1"
            if getattr(sys, "frozen", False):
                args = [sys.executable] + sys.argv[1:]
            else:
                args = [sys.executable] + sys.argv
            self._restart_proc = subprocess.Popen(args, cwd=os.getcwd(), env=env, close_fds=True)
        except Exception as e:
            messagebox.showerror("FAIR", f"Не удалось перезапустить: {e}")
            return
        self._await_new_window()

    def _await_new_window(self, deadline=12.0):
        """Ждём окно новой копии (другой PID) и только потом закрываем старую."""
        import time as _t
        from ctypes import wintypes
        u = ctypes.windll.user32
        me = os.getpid()
        t0 = _t.time()

        def check():
            found = []

            def cb(h, _):
                if not u.IsWindowVisible(h):
                    return True
                n = u.GetWindowTextLengthW(h)
                if n:
                    b = ctypes.create_unicode_buffer(n + 1)
                    u.GetWindowTextW(h, b, n + 1)
                    if b.value == APP_TITLE:
                        pid = wintypes.DWORD()
                        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
                        if pid.value != me:
                            found.append(h)
                return True

            CB = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(cb)
            u.EnumWindows(CB, 0)
            if found:
                self.destroy()
                return
            proc = getattr(self, "_restart_proc", None)
            if proc is not None and proc.poll() is not None:
                # новая копия упала — остаёмся в этой, говорим честно
                messagebox.showerror("FAIR", "Новая копия не запустилась — масштаб "
                                             "применится при следующем открытии.")
                return
            if _t.time() - t0 > deadline:
                messagebox.showerror("FAIR", "Новая копия не появилась за 12 секунд — "
                                             "остаюсь в текущей.")
                return
            self.after(150, check)

        self.after(150, check)

    def _takeover_mutex(self, tries=40):
        """Новая копия после смены масштаба забирает мьютекс, когда старая закрылась."""
        global _SINGLETON_MUTEX
        if _SINGLETON_MUTEX:
            return
        try:
            from ctypes import wintypes
            k = ctypes.windll.kernel32
            k.CreateMutexW.restype = wintypes.HANDLE
            k.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
            h = k.CreateMutexW(None, True, "Local\\FAIR21_FreeAIReader_single")
            if h and k.GetLastError() != 183:      # ERROR_ALREADY_EXISTS
                _SINGLETON_MUTEX = h
                return
            if h:
                k.CloseHandle(h)
        except Exception:
            pass
        if tries > 0:
            self.after(250, lambda: self._takeover_mutex(tries - 1))

    def _apply_ui_geometry(self):
        """Довести размер окна до масштаба после старта CTk (он сбрасывает на minsize)."""
        try:
            sc = float(getattr(self, "_ui_scale_eff", 1.0))
            if sc <= UI_SCALE_MIN + 0.001:
                return
            sw, sh = int(self.winfo_screenwidth()), int(self.winfo_screenheight())
            w = min(int(1400 * sc), sw - 40)
            h = 880                       # высота фиксирована — не растёт с масштабом
            self.geometry(f"{w}x{h}")
        except Exception:
            pass

    def _sync_zoom_buttons(self):
        s = float(getattr(self, "ui_scale", 1.0))
        for b, on in ((getattr(self, "rail_zoom_out", None), s > UI_SCALE_MIN + 0.001),
                      (getattr(self, "rail_zoom_in", None), s < UI_SCALE_MAX - 0.001)):
            if b is None:
                continue
            try:
                b.configure(state="normal" if on else "disabled")
            except Exception:
                pass

    def _load_theme(self):
        """Тема из настроек: «light» или «dark». Тёмная скрыта — THEMES_ENABLED."""
        if not THEMES_ENABLED:
            try:
                ctk.set_appearance_mode("light")
            except Exception:
                pass
            return "light"
        mode = "light"
        try:
            fp = os.path.join(DATA_DIR, "settings.json")
            if os.path.exists(fp):
                with open(fp, encoding="utf-8") as f:
                    mode = (json.load(f).get("theme") or "light").strip().lower()
        except Exception:
            mode = "light"
        if mode not in ("light", "dark"):
            mode = "light"
        try:
            ctk.set_appearance_mode(mode)
        except Exception:
            pass
        return mode

    def _on_close(self):
        try:
            self.save_settings()
        except Exception:
            pass
        try:
            self._stop_gpu_server()
        except Exception:
            pass
        try:
            if getattr(self, "_api_server", None):
                self._api_server.shutdown()
        except Exception:
            pass
        try:
            self._close_stream()
            self.unload_llm()
        except Exception:
            pass
        if SD_AVAILABLE:
            try:
                sd.stop()
            except Exception:
                pass
        self.destroy()

    # ================= ПАМЯТЬ (только ОЗУ) =================

    def _sys_mem_info(self):
        ram_total = ram_avail = None
        try:
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            st = MEMORYSTATUSEX()
            st.dwLength = ctypes.sizeof(st)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
            ram_total, ram_avail = st.ullTotalPhys, st.ullAvailPhys
        except Exception:
            try:
                import psutil
                vm = psutil.virtual_memory()
                ram_total, ram_avail = vm.total, vm.available
            except Exception:
                pass
        return ram_total, ram_avail

    def _build_mem_panel(self, parent):
        """Карточка памяти внизу левого столбца. В узкой панели 2.1 (200 px)
        каждая шкала — ДВЕ строки: подпись + значение, под ними полоса на всю
        ширину (16.11.26): в одну строку с полосой не влезало."""
        p = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0, border_width=0)
        p.pack(fill="x", padx=14, pady=(0, 10))
        ctk.CTkFrame(p, width=1, fg_color=COLOR_HAIR, height=1).pack(fill="x", pady=(0, 8))
        for cap, key, col in ((_tr("Видеопамять"), "gpu", COLOR_RED),
                              (_tr("Память (ОЗУ)"), "ram", COLOR_GOLD)):
            row = ctk.CTkFrame(p, width=1, fg_color="transparent")
            row.pack(fill="x", pady=(0, 6))
            ctk.CTkLabel(row, text=cap, font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                         anchor="w", width=86).pack(side="left")
            bar = ctk.CTkProgressBar(row, height=6, corner_radius=3, width=76,
                                     fg_color=COLOR_BORDER, progress_color=col)
            bar.set(0)
            bar.pack(side="left", padx=(0, 8))
            val = ctk.CTkLabel(row, text="…", font=FONT_TINY,
                               text_color=COLOR_TEXT_MAIN, anchor="w")
            val.pack(side="left")
            setattr(self, f"{key}_val", val)
            setattr(self, f"{key}_bar", bar)
        return p

    def _gpu_mem_probe(self):
        """(занято, всего) видеопамяти или (None, None). NVML не создаёт CUDA-контекст."""
        h = getattr(self, "_nvml_h", None)
        if h is None:
            if getattr(self, "_nvml_bad", False):
                return (None, None)
            try:
                import pynvml
                pynvml.nvmlInit()
                self._nvml_h = pynvml.nvmlDeviceGetHandleByIndex(0)
                h = self._nvml_h
            except Exception:
                self._nvml_bad = True
                return (None, None)
        try:
            import pynvml
            mi = pynvml.nvmlDeviceGetMemoryInfo(h)
            return (mi.used, mi.total)
        except Exception:
            return (None, None)

    def _update_ram_label(self):
        """Перерисовывает панель памяти: видеопамять — ржавчина, ОЗУ — золото."""
        gu, gt = self._gpu_mem_probe()
        if gu is not None and gt:
            self.gpu_val.configure(text=f"{gu / 2**30:.0f}/{gt / 2**30:.0f} " + _tr("ГБ"))
            self.gpu_bar.set(min(1.0, gu / gt))
        else:
            self.gpu_val.configure(text="—")
            self.gpu_bar.set(0)
        rt, ra = self._sys_mem_info()
        if rt:
            used = rt - ra
            self.ram_val.configure(text=f"{used / 2**30:.0f}/{rt / 2**30:.0f} " + _tr("ГБ"))
            self.ram_bar.set(min(1.0, used / rt))
        else:
            self.ram_val.configure(text="—")
            self.ram_bar.set(0)

    def _mem_tick(self):
        """Опрос раз в 2.5 с; после закрытия окна цикл сам гаснет."""
        try:
            self._update_ram_label()
            self.after(2500, self._mem_tick)
        except Exception:
            pass

    # ================= CTRL+V ПО КОДУ КЛАВИШИ =================

    @staticmethod
    def _clip_text():
        try:
            return pyperclip.paste()
        except Exception:
            return ""

    @staticmethod
    def _style_text_selection(widget):
        """Нейтральное (серое) выделение текста вместо системного голубого."""
        inner = getattr(widget, "_textbox", None) or getattr(widget, "_entry", None) or widget
        try:
            inner.configure(selectbackground=COLOR_SELECT_TEXT[0],
                            selectforeground="#2b231c",
                            inactiveselectbackground=COLOR_SELECT_TEXT[0])
        except Exception:
            pass

    def _bind_ctrl_v(self, widget, handler):
        """Ctrl+V в любой раскладке.

        В русской раскладке Tk присылает keysym «Cyrillic_em», поэтому <Control-v>
        не срабатывает. Ловим ещё и по виртуальному коду: VK_V = 86, VK_INSERT = 45.
        """
        def on_paste(event=None):
            try:
                return handler(event)
            except Exception as e:
                print(f"⚠️ Вставка: {e}")
                return None

        def on_key(event):
            ctrl = bool(event.state & 0x0004)
            shift = bool(event.state & 0x0001)
            ks = (event.keysym or "").lower()
            if ctrl and (event.keycode == 86 or ks in ("v", "cyrillic_em")):
                return on_paste(event)
            if shift and (event.keycode == 45 or ks == "insert"):
                return on_paste(event)
            return None

        for seq in ("<Control-v>", "<Control-V>", "<Control-Shift-v>", "<Control-Shift-V>",
                    "<Shift-Insert>"):
            widget.bind(seq, on_paste, add="+")
        widget.bind("<KeyPress>", on_key, add="+")

    def _copy_from(self, widget, event=None):
        """Ctrl+C: копировать выделенное (в любой раскладке)."""
        try:
            text = widget.get("sel.first", "sel.last")
        except Exception:
            text = ""
        if text:
            try:
                self.clipboard_clear()
                self.clipboard_append(text)
            except Exception:
                pass
        return "break"

    def _cut_from(self, widget, event=None):
        """Ctrl+X: вырезать выделенное."""
        self._copy_from(widget, event)
        try:
            widget.delete("sel.first", "sel.last")
        except Exception:
            pass
        return "break"

    def _select_all_in(self, widget, event=None):
        """Ctrl+A: выделить всё поле."""
        try:
            widget.tag_add("sel", "1.0", "end-1c")
            widget.mark_set("insert", "1.0")
        except Exception:
            try:
                widget.select_range(0, "end")
            except Exception:
                pass
        return "break"

    def _bind_clipboard_keys(self, widget):
        """Копировать/вырезать/выделить всё — с учётом русской раскладки (по keycode)."""
        for seq, fn in (("<Control-c>", self._copy_from), ("<Control-C>", self._copy_from),
                        ("<Control-x>", self._cut_from), ("<Control-X>", self._cut_from),
                        ("<Control-a>", self._select_all_in), ("<Control-A>", self._select_all_in),
                        ("<<Copy>>", self._copy_from), ("<<Cut>>", self._cut_from),
                        ("<<SelectAll>>", self._select_all_in)):
            widget.bind(seq, lambda e, f=fn: f(widget, e), add="+")

        def on_key(event):
            if not (event.state & 0x0004):      # только с Ctrl
                return None
            ks = (event.keysym or "").lower()
            if event.keycode == 67 or ks in ("c", "cyrillic_es"):
                return self._copy_from(widget, event)
            if event.keycode == 88 or ks in ("x", "cyrillic_che"):
                return self._cut_from(widget, event)
            if event.keycode == 65 or ks in ("a", "cyrillic_ef"):
                return self._select_all_in(widget, event)
            if event.keycode == 45 or ks == "insert":
                return self._copy_from(widget, event)
            return None

        widget.bind("<KeyPress>", on_key, add="+")

    def _attach_text_menu(self, widget, on_insert=None, on_stress=None):
        """Правый клик: в тексте — «Поставить ударение…», Вставить / Копировать / Вырезать / Выделить всё."""
        is_text = widget.winfo_class() == "Text"

        def get_selection():
            if is_text:
                return widget.get("sel.first", "sel.last")
            return widget.selection_get()

        def del_selection():
            widget.delete("sel.first", "sel.last")

        def paste():
            txt = self._clip_text()
            if not txt:
                return
            if on_insert is not None:
                on_insert(txt)
                return
            try:
                if not is_text:
                    del_selection()
            except Exception:
                pass
            widget.insert("insert", txt)

        def copy():
            try:
                self.clipboard_clear()
                self.clipboard_append(get_selection())
            except Exception:
                pass

        def cut():
            try:
                self.clipboard_clear()
                self.clipboard_append(get_selection())
                del_selection()
            except Exception:
                pass

        def select_all():
            try:
                if is_text:
                    widget.tag_add("sel", "1.0", "end-1c")
                    widget.mark_set("insert", "1.0")
                else:
                    widget.select_range(0, "end")
            except Exception:
                pass

        def popup(event):
            if is_text:
                try:   # правый клик ставит курсор в точку клика (как в Word),
                    widget.mark_set("insert", widget.index(f"@{event.x},{event.y}"))
                except Exception:  # от него работает пункт «Поставить ударение…»
                    pass
            menu = Menu(self, tearoff=0)
            _style_tk_menu(menu)
            if on_stress is not None and is_text:
                menu.add_command(label=_tr("Поставить ударение…"), command=on_stress)
                menu.add_separator()
            menu.add_command(label=_tr("Вставить"), command=paste)
            menu.add_command(label=_tr("Копировать"), command=copy)
            menu.add_command(label=_tr("Вырезать"), command=cut)
            menu.add_separator()
            menu.add_command(label=_tr("Выделить всё"), command=select_all)
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()
            return "break"

        widget.bind("<Button-3>", popup, add="+")
        return popup

    # ---------- ударение в тексте: правый клик / кнопка «Ударение» (Ярослав 07.11.26) ----------

    _ACCENT = "\u0301"   # combining acute — ставится ПОСЛЕ ударной гласной
    _RU_VOWELS = "аеёиоуыэюяАЕЁИОУЫЭЮЯ"   # гласные для ручной расстановки ударений

    def _stress_word_at(self, tb, idx):
        """Слово под индексом idx → (слово, начало, конец) или (None, None, None)."""
        accent = self._ACCENT

        def is_word_char(c):
            return c.isalpha() or c == accent

        try:
            start = tb.index(f"{idx} - 40 chars")
            end = tb.index(f"{idx} + 40 chars")
            window = tb.get(start, end)
            off = len(tb.get(start, idx))
        except Exception:
            return None, None, None
        left = off
        while left > 0 and is_word_char(window[left - 1]):
            left -= 1
        right = off
        while right < len(window) and is_word_char(window[right]):
            right += 1
        if left == right:
            return None, None, None
        try:
            return (window[left:right],
                    tb.index(f"{start} + {left} chars"),
                    tb.index(f"{start} + {right} chars"))
        except Exception:
            return None, None, None

    def _stress_variants(self, word):
        """Варианты слова с ударением на каждую гласную (знак U+0301 после гласной)."""
        base = word.replace(self._ACCENT, "")
        return [base[:i + 1] + self._ACCENT + base[i + 1:]
                for i, c in enumerate(base) if c in self._RU_VOWELS]

    def _open_stress_dialog(self):
        """Кнопка «Ударение»: в книжном режиме — окно правки фрагмента с этой кнопкой."""
        if getattr(self, "book_mode", False) and getattr(self, "book_items", None):
            idx = self._book_current_index()
            if idx is not None:
                self._book_edit_fragment(idx, stress_hint=True)
            return
        box = getattr(self, "result_box", None)
        tb = getattr(box, "_textbox", None)
        if tb is None:
            return
        self._stress_choose(tb, tb.index("insert"))

    def _book_current_index(self):
        """Фрагмент, с которым работаем: выбранный кликом, иначе под курсором списка."""
        idx = getattr(self, "_book_sel", None)
        if isinstance(idx, int) and 0 <= idx < len(self.book_items):
            return idx
        try:
            i = int(str(self.book_view._textbox.index("insert")).split(".")[0]) - 1
            if 0 <= i < len(self.book_items):
                return i
        except Exception:
            pass
        return 0 if self.book_items else None

    def _stress_choose(self, tb, pos, parent=None, on_pick=None, word=None):
        """Pop-up с вариантами ударения для слова в позиции pos виджета tb.

        on_pick — необязательный обработчик: вместо правки текста вариант
        отдаётся ему (так ударение запоминается персонажу книги, 15.11.26).
        word — готовое слово (например, уже с правилом персонажа); тогда позиция
        в тексте не нужна, окно показывает варианты этого слова."""
        w_start = w_end = None
        if word is None:
            try:
                word, w_start, w_end = self._stress_word_at(tb, pos)
            except Exception:
                word = w_start = w_end = None
        if not word:
            self.update_status(_tr("⚠ Поставьте курсор на слово, где нужно ударение"))
            return
        variants = self._stress_variants(word)
        if not variants:
            self.update_status(_tr("⚠ В этом слове нет гласных"))
            return
        host = parent or self

        dlg = ctk.CTkToplevel(host)
        dlg.title(_tr("Ударение"))
        dlg.configure(fg_color=COLOR_BG)
        dlg.transient(host)
        dlg.resizable(False, False)
        try:
            dlg.iconbitmap(self._asset_path("app.ico"))   # фирменный значок в шапке
        except Exception:
            pass
        wrap = ctk.CTkFrame(dlg, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=20, pady=16)

        ctk.CTkLabel(wrap, text=_tr("Куда поставить ударение?"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC).pack(anchor="w")
        ctk.CTkLabel(wrap, text=word.replace(self._ACCENT, ""), font=(FONT_FAMILY, 22),
                     text_color=COLOR_TEXT_MAIN).pack(anchor="w", pady=(2, 12))

        row = ctk.CTkFrame(wrap, fg_color="transparent")
        row.pack(anchor="w")

        def apply_variant(v, status=None):
            if on_pick is not None:      # вариант не вставляем, а отдаём вызывающему
                dlg.destroy()
                try:
                    on_pick(v)
                except Exception as e:
                    print(f"⚠️ ударение: {e}")
                return
            try:
                tb.delete(w_start, w_end)
                tb.insert(w_start, v)
                tb.mark_set("insert", tb.index(f"{w_start} + {len(v)} chars"))
                tb.focus_set()
            except Exception as e:
                print(f"⚠️ ударение: {e}")
            dlg.destroy()
            self.update_status(status or _tr("✅ Ударение поставлено"))

        for v in variants:
            ctk.CTkButton(row, text=v, height=36, corner_radius=4,
                          font=(FONT_FAMILY, 18),
                          fg_color=COLOR_ACCENT_SOFT if v == word else COLOR_CARD2,
                          hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                          border_width=1, border_color=COLOR_BORDER,
                          command=lambda vv=v: apply_variant(vv)
                          ).pack(side="left", padx=(0, 8))

        bottom = ctk.CTkFrame(wrap, fg_color="transparent")
        bottom.pack(anchor="w", pady=(14, 0))
        if self._ACCENT in word:
            ctk.CTkButton(bottom, text=_tr("Убрать ударение"),
                          command=lambda: apply_variant(word.replace(self._ACCENT, ""),
                                                        _tr("✅ Ударение убрано")),
                          height=28, width=150,
                          fg_color="transparent", hover_color=COLOR_FILL_SOFT,
                          border_width=1, border_color=COLOR_BORDER,
                          text_color=COLOR_TEXT_SEC, font=FONT_SMALL
                          ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(bottom, text=_tr("Отмена"), command=dlg.destroy, height=28, width=96,
                      fg_color="transparent", hover_color=COLOR_FILL_SOFT,
                      border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC, font=FONT_SMALL
                      ).pack(side="left")
        dlg.bind("<Escape>", lambda e: dlg.destroy())
        dlg.after(40, lambda: (dlg.grab_set(), dlg.focus_force()))
        try:   # окно — по центру над основным, без прыжков
            dlg.update_idletasks()
            w, h = dlg.winfo_width(), dlg.winfo_height()
            x = host.winfo_rootx() + max(0, (host.winfo_width() - w) // 2)
            y = host.winfo_rooty() + max(0, (host.winfo_height() - h) // 3)
            dlg.geometry(f"+{x}+{y}")
        except Exception:
            pass

    # ================= ИНТЕРФЕЙС =================

    def _polish_cursors(self, widget=None):
        """Курсор-рука на всех кликабельных элементах — как у верхних списков."""
        parent = widget if widget is not None else self
        try:
            children = parent.winfo_children()
        except Exception:
            return
        for child in children:
            cls = child.__class__.__name__
            try:
                if cls in ("CTkButton", "CTkOptionMenu", "CTkSwitch", "CTkCheckBox"):
                    child.configure(cursor="hand2")
                elif cls == "CTkSegmentedButton":
                    for seg_btn in child._buttons_dict.values():  # внутренние кнопки
                        seg_btn.configure(cursor="hand2")
                elif isinstance(child, ctk.CTkComboBox):
                    child._canvas.configure(cursor="hand2")
                    child._entry.configure(cursor="xterm")
                    self._attach_combo_hover(child)
            except Exception:
                pass
            self._polish_cursors(child)

    def _show_custom_voice(self, show):
        """Большая кнопка «Образец голоса». Эмоции — внутри окна образца."""
        try:
            if show:
                # под Qwen кнопка встаёт сразу за рядами «Дизайн/Настройки»,
                # у Vox — тоже сразу после них (порядок задаёт _show_vox_tools;
                # якорь — ползунок скорости, он всегда на экране)
                anchor = (self._tts_voice_row
                          if getattr(self, "current_engine", "") == "Qwen" else self.rate_row)
                self.btn_add_voice.pack(fill="x", padx=12, pady=(0, 10), before=anchor)
            else:
                self.btn_add_voice.pack_forget()
        except Exception:
            pass

    def _show_piper_import(self, show):
        """Кнопка «📂 Свой голос Piper…» — только для движка Piper."""
        try:
            if show:
                self.btn_import_piper.pack(fill="x", padx=12, pady=(0, 6), before=self.rate_row)
            else:
                self.btn_import_piper.pack_forget()
        except Exception:
            pass

    def _attach_combo_hover(self, combo):
        """Подсветка кнопки-стрелки при наведении: в CTkComboBox её нет."""
        try:
            canvas = combo._canvas
            normal = combo._apply_appearance_mode(combo.cget("button_color"))
            hover = combo._apply_appearance_mode(combo.cget("button_hover_color"))

            def paint(color, cursor):
                try:
                    for tag in ("inner_parts_right", "border_parts_right"):
                        canvas.itemconfig(tag, outline=color, fill=color)
                    canvas.configure(cursor=cursor)
                except Exception:
                    pass

            canvas.bind("<Enter>", lambda e: paint(hover, "hand2"), add="+")
            canvas.bind("<Leave>", lambda e: paint(normal, "arrow"), add="+")
        except Exception as e:
            print(f"⚠️ combo hover: {e}")

    # ═══════════════ Редизайн 2.1: рейка, библиотека, плеер, фокус ═══════════════

    def _rail_icons(self):
        """Линейные значки рейки — рисуем PIL-ом (в системе нет нужного набора)."""
        try:
            from PIL import Image, ImageDraw

            def icon(what):
                S = 96
                im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                ink = (0x6E, 0x66, 0x5A, 255)
                w = 7
                if what == "logo":          # НАШ стандартный значок из 1.10, но без тёмной
                    # плашки: rail_logo.png собран из app_wave.ico (16.11.26)
                    _p = getattr(self, "_asset_path")("rail_logo.png")
                    try:
                        if os.path.isfile(_p):
                            _lg = Image.open(_p).convert("RGBA")
                            _lg.thumbnail((88, 88), Image.LANCZOS)
                            im.alpha_composite(_lg, ((S - _lg.width) // 2, (S - _lg.height) // 2))
                        else:
                            raise FileNotFoundError(_p)
                    except Exception:
                        # запасной вариант — полосы в меди и золоте
                        gold = (0xC8, 0x89, 0x2F, 255)
                        copper = (0x9C, 0x47, 0x23, 255)
                        for i, (x, h) in enumerate(((20, 30), (38, 48), (56, 62), (74, 42), (90, 26))):
                            d.rounded_rectangle([x - 5, 48 - h // 2, x + 5, 48 + h // 2],
                                                radius=5, fill=(gold if i % 2 == 0 else copper))
                elif what == "plus":
                    d.rounded_rectangle([43, 18, 53, 78], radius=5, fill=ink)
                    d.rounded_rectangle([18, 43, 78, 53], radius=5, fill=ink)
                elif what == "lib":         # две книги и наклонный том
                    d.rounded_rectangle([16, 24, 32, 74], radius=4, outline=ink, width=w)
                    d.rounded_rectangle([40, 18, 56, 74], radius=4, outline=ink, width=w)
                    d.line([(66, 26), (82, 70)], fill=ink, width=w)
                elif what == "mic":
                    d.rounded_rectangle([36, 14, 60, 56], radius=13, outline=ink, width=w)
                    d.arc([22, 30, 74, 74], 0, 180, fill=ink, width=w)
                    d.line([(48, 72), (48, 84)], fill=ink, width=w)
                elif what == "cpu":
                    d.rounded_rectangle([26, 26, 70, 70], radius=9, outline=ink, width=w)
                    d.rounded_rectangle([42, 42, 54, 54], radius=3, outline=ink, width=5)
                    for p in (36, 48, 60):
                        d.line([(p, 13), (p, 26)], fill=ink, width=5)
                        d.line([(p, 70), (p, 83)], fill=ink, width=5)
                        d.line([(13, p), (26, p)], fill=ink, width=5)
                        d.line([(70, p), (83, p)], fill=ink, width=5)
                elif what == "focus":       # рамка с «уголками»
                    for a, b in (((20, 38), (20, 20)), ((20, 20), (38, 20)),
                                 ((58, 20), (76, 20)), ((76, 20), (76, 38)),
                                 ((20, 58), (20, 76)), ((20, 76), (38, 76)),
                                 ((58, 76), (76, 76)), ((76, 76), (76, 58))):
                        d.line([a, b], fill=ink, width=w, joint="curve")
                elif what == "zoom_in":      # лупа с плюсом — крупнее интерфейс
                    d.ellipse([16, 16, 62, 62], outline=ink, width=6)
                    d.line([(58, 58), (82, 82)], fill=ink, width=8)
                    d.line([(31, 39), (47, 39)], fill=ink, width=5)
                    d.line([(39, 31), (39, 47)], fill=ink, width=5)
                elif what == "zoom_out":     # лупа с минусом — мельче интерфейс
                    d.ellipse([16, 16, 62, 62], outline=ink, width=6)
                    d.line([(58, 58), (82, 82)], fill=ink, width=8)
                    d.line([(31, 39), (47, 39)], fill=ink, width=5)
                elif what == "gear":
                    import math as _m
                    cx = cy = 48.0
                    for i in range(8):
                        a = _m.radians(i * 45)
                        d.line([(cx + 24 * _m.cos(a), cy + 24 * _m.sin(a)),
                                (cx + 34 * _m.cos(a), cy + 34 * _m.sin(a))], fill=ink, width=9)
                    d.ellipse([26, 26, 70, 70], outline=ink, width=w)
                    d.ellipse([40, 40, 56, 56], outline=ink, width=6)
                return im.resize((20, 20), Image.LANCZOS)

            self._rail_cache = {}
            for k in ("logo", "plus", "lib", "mic", "cpu", "focus", "gear", "zoom_in", "zoom_out"):
                im = icon(k)
                self._rail_cache[k] = ctk.CTkImage(light_image=im, dark_image=im, size=(20, 20))
        except Exception as e:
            print(f"⚠️ значки рейки: {e}")
            self._rail_cache = {}

    def _rail_img(self, key):
        return (getattr(self, "_rail_cache", {}) or {}).get(key)

    def _tip(self, widget, text):
        """Подсказка при наведении — у CTk её нет, а рейка без подписей."""
        state = {"win": None}

        def show(_e=None):
            if state["win"] or not text:
                return
            try:
                x = widget.winfo_rootx() + widget.winfo_width() + 8
                y = widget.winfo_rooty() + 4
                win = tk.Toplevel(self)
                win.wm_overrideredirect(True)
                win.wm_geometry(f"+{x}+{y}")
                tk.Label(win, text=text, bg=_mode_color(COLOR_PANEL),
                         fg=_mode_color(COLOR_TEXT_MAIN), font=FONT_TINY,
                         padx=8, pady=4, bd=1, relief="solid").pack()
                state["win"] = win
            except Exception:
                state["win"] = None

        def hide(_e=None):
            w = state.get("win")
            state["win"] = None
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass

        widget.bind("<Enter>", show, add="+")
        widget.bind("<Leave>", hide, add="+")
        widget.bind("<Button-1>", hide, add="+")

    def _build_rail(self):
        """Узкая рейка значков слева — навигация версии 2.1."""
        # 16.11.26: Ярослав просил «в полтора раза уже» — рейка 62 → 42 px
        self.rail = ctk.CTkFrame(self, width=42, fg_color="transparent")
        self.rail.grid(row=0, column=0, sticky="ns", padx=(8, 0), pady=8)
        self.rail.pack_propagate(False)
        self.rail.grid_propagate(False)
        self._rail_icons()

        self.rail_logo = ctk.CTkButton(self.rail, text="", image=self._rail_img("logo"),
                                       width=32, height=32, corner_radius=10,
                                       fg_color="transparent", hover_color=COLOR_SELECT,
                                       command=self._about_dialog)
        self.rail_logo.pack(pady=(2, 12))
        self._tip(self.rail_logo, f"{APP_TITLE} · " + _tr("О приложении"))

        def mk(key, title, cmd):
            b = ctk.CTkButton(self.rail, text="", image=self._rail_img(key), width=32, height=32,
                              corner_radius=8, fg_color="transparent",
                              hover_color=COLOR_SELECT, command=cmd)
            b.pack(pady=1)
            self._tip(b, title)
            return b

        # Кнопки «Новое» больше нет (просьба Ярослава 17.11.26): повторное
        # нажатие на «Библиотеку» и так возвращает инспектор.
        self.rail_lib = mk("lib", _tr("Библиотека"), self._toggle_library)
        # «Модели» стоит ВЫШЕ «Голосов» (просьба Ярослава 16.11.26): сверху то, что
        # выбирают чаще. Кнопка открывает выбор модели ИИ прямо в левой панели.
        self.rail_models = mk("cpu", _tr("Модели"), self._models_show)
        self.rail_voices = mk("mic", _tr("Голоса"), self._rail_voices_click)
        self.rail_focus = mk("focus", _tr("Фокус: Ctrl+B"), self._toggle_focus)
        ctk.CTkFrame(self.rail, fg_color="transparent").pack(fill="both", expand=True)
        # масштаб интерфейса — прямо над шестерёнкой (08.12.26)
        self.rail_zoom_in = mk("zoom_in", _tr("Увеличить интерфейс"),
                               lambda: self._ui_scale_step(UI_SCALE_STEP))
        self.rail_zoom_out = mk("zoom_out", _tr("Уменьшить интерфейс"),
                                lambda: self._ui_scale_step(-UI_SCALE_STEP))
        self.rail_settings = mk("gear", _tr("Настройки"), self._open_settings)
        self._sync_zoom_buttons()
        self._rail_mark(None)

    def _rail_mark(self, active):
        """Подсветить активный пункт рейки (акцентная плашка + полоска слева)."""
        for b in (getattr(self, "rail_lib", None),
                  getattr(self, "rail_voices", None), getattr(self, "rail_models", None),
                  getattr(self, "rail_focus", None)):
            if b is None:
                continue
            try:
                on = (b is active)
                b.configure(fg_color=COLOR_ACCENT_SOFT if on else "transparent")
            except Exception:
                pass

    def _rail_voices_click(self):
        """«Голоса»: в левой панели открыть список голосов текущего движка
        (16.11.26) — повторное нажатие возвращает инспектор."""
        self._voices_show()

    # ── панель «Голоса» — вторая страница левой панели (16.11.26) ────────────
    # Ярослав: по кнопке «Голоса» в рейке панель показывает ВСЕ голоса текущего
    # движка — с типом, числом эмоций и громкостью, и с управлением
    # (выбрать, изменить образец, удалить). Повторное нажатие — назад.

    def _build_voices_panel(self):
        """Собрать панель голосов (в той же ячейке сетки, что инспектор)."""
        self._voices_on = False
        self.voices_panel = ctk.CTkFrame(self, width=348, fg_color=COLOR_INSPECTOR,
                                         corner_radius=R_PANEL, border_width=1,
                                         border_color=COLOR_BORDER)
        self.voices_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 8), pady=10)
        self.voices_panel.grid_propagate(False)
        self.voices_panel.grid_columnconfigure(0, weight=1)
        self.voices_panel.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self.voices_panel, width=1, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 4))
        self.voices_title = ctk.CTkLabel(head, text=_tr("Голоса"),
                                         font=(FONT_FAMILY, 15, "bold"),
                                         text_color=COLOR_TEXT_MAIN)
        self.voices_title.pack(side="left")
        self.btn_voices_back = ctk.CTkButton(head, text="✕", width=26, height=26,
                                             corner_radius=8, font=FONT_SMALL,
                                             fg_color="transparent", hover_color=COLOR_SELECT,
                                             text_color=COLOR_TEXT_SEC,
                                             command=lambda: self._voices_show(False))
        self.btn_voices_back.pack(side="right")
        self._tip(self.btn_voices_back, _tr("Назад"))

        self.voices_sub = ctk.CTkLabel(self.voices_panel, text="", font=FONT_TINY,
                                       text_color=COLOR_TEXT_SEC, anchor="w",
                                       justify="left", wraplength=252)
        self.voices_sub.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))

        self.voices_list = ctk.CTkScrollableFrame(self.voices_panel, width=1, fg_color="transparent",
                                                  scrollbar_button_color=COLOR_BORDER,
                                                  scrollbar_button_hover_color=COLOR_TEXT_SEC)
        self.voices_list.grid(row=2, column=0, sticky="nsew", padx=(10, 2), pady=(0, 4))
        self.voices_list.grid_columnconfigure(0, weight=1)

        self.btn_voices_add = ctk.CTkButton(self.voices_panel, text="", height=32,
                                            corner_radius=8, font=FONT_SMALL,
                                            fg_color=COLOR_FILL_SOFT,
                                            hover_color=COLOR_SELECT,
                                            text_color=COLOR_TEXT_MAIN,
                                            border_width=1, border_color=COLOR_BORDER)
        self.btn_voices_add.grid(row=3, column=0, sticky="ew", padx=14, pady=(4, 14))

        self.voices_panel.grid_remove()

    def _voice_is_builtin(self, name):
        """Встроенный голос из дистрибутива (Алсу, Джон…)."""
        try:
            return name in {v.get("name") for v in (self.BUILTIN_VOX_VOICES or [])}
        except Exception:
            return False

    def _voice_entry_custom(self, name, vid, info):
        """Строка панели для своего/клонированного голоса (Vox или Qwen)."""
        emos = 0
        try:
            emos = len(self._emotion_samples(name))
        except Exception:
            emos = 0
        try:
            gain = int(self._voice_gain(name) or 0)
        except Exception:
            gain = 0
        # голос, созданный по текстовому описанию («✨ Дизайн голоса»), — «промпт»,
        # а не «свой» (просьба Ярослава 16.11.26). Само описание — в подсказке.
        prompt = str((info or {}).get("desc") or (info or {}).get("instruct") or "").strip()
        if self._voice_is_builtin(name):
            kind = _tr("встроенный")
        elif prompt:
            kind = _tr("промпт")
        else:
            kind = _tr("свой")
        bits = [kind]
        if emos:
            bits.append(f"{emos} " + _tr("эмоц."))
        if gain:
            bits.append(f"{gain * 10:+d}%")
        return {"name": name, "kind": self._voice_engine(info), "sub": " · ".join(bits),
                "vid": vid, "custom": True, "prompt": prompt}

    def _voices_entries(self):
        """Все голоса ТЕКУЩЕГО движка: Piper — файлы, Vox/Qwen — свои + встроенные."""
        eng = self.current_engine or "Vox"
        out = []
        if eng == "Piper":
            for name in sorted(getattr(self, "tts_models", {}) or {}):
                path = (self.tts_models or {}).get(name) or ""
                try:
                    mb = os.path.getsize(path) / 1048576.0
                except Exception:
                    mb = 0
                sub = (f"{mb:.0f} МБ · " + _tr("в комплекте")) if mb else _tr("в комплекте")
                out.append({"name": name, "title": _piper_pretty(name), "kind": "Piper",
                            "sub": sub, "vid": None, "custom": False})
        elif eng == "Qwen":
            for disp in sorted(QWEN_DISPLAY):
                _sid, gen, desc = QWEN_BY_DISPLAY.get(disp, ("", "", ""))
                bits = [x for x in (gen, desc) if x]
                out.append({"name": disp, "kind": "Qwen",
                            "sub": " · ".join(bits) or _tr("встроенный"),
                            "vid": None, "custom": False})
            for name in self.voice_values("Qwen"):
                vid, info = self._find_voice(name)
                path = (info or {}).get("path") or ""
                if not info or not path or not os.path.exists(path):
                    continue
                out.append(self._voice_entry_custom(name, vid, info))
        else:
            for name in self.voice_values("Vox"):
                vid, info = self._find_voice(name)
                path = (info or {}).get("path") or ""
                if not info or not path or not os.path.exists(path):
                    continue
                out.append(self._voice_entry_custom(name, vid, info))
        return out

    def _voices_row(self, parent, ent, idx, selected):
        """Одна карточка голоса: имя, сведения, ✓ и кнопки правки/удаления."""
        card = ctk.CTkFrame(parent, width=1, fg_color=(COLOR_ACCENT_SOFT if selected else COLOR_PANEL),
                            corner_radius=8, border_width=1,
                            border_color=(COLOR_ACCENT if selected else COLOR_BORDER))
        card.grid(row=idx, column=0, sticky="ew", pady=(0, 6), padx=(0, 2))
        card.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(card, width=1, fg_color="transparent")
        head.grid(row=0, column=0, sticky="w", padx=(10, 4), pady=(7, 0))
        name_lbl = ctk.CTkLabel(head, text=ent.get("title") or ent["name"],
                                font=(FONT_FAMILY, 12, "bold"),
                                text_color=COLOR_TEXT_MAIN, anchor="w")
        name_lbl.pack(side="left")
        # галочка есть всегда, показывается/прячется без пересборки списка (16.11.26):
        # полная перерисовка при ▶/стоп/выборе давала мигание всего списка
        chk = ctk.CTkLabel(head, text="✓", font=(FONT_FAMILY, 12, "bold"),
                           text_color=COLOR_ACCENT)
        if selected:
            chk.pack(side="left", padx=(5, 0))
        if getattr(self, "_voice_rows", None) is None:
            self._voice_rows = {}
        self._voice_rows[ent["name"]] = {"card": card, "chk": chk, "sel": bool(selected)}
        sub_lbl = ctk.CTkLabel(card, text=ent.get("sub") or "", font=FONT_TINY,
                               text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                               wraplength=140)
        sub_lbl.grid(row=1, column=0, sticky="w", padx=(10, 4), pady=(0, 7))
        if ent.get("prompt"):
            self._tip(sub_lbl, _tr("промпт описания голоса") + ": " + ent["prompt"])

        side = ctk.CTkFrame(card, width=1, fg_color="transparent")
        side.grid(row=0, column=1, rowspan=2, sticky="e", padx=(0, 6))
        # ▶ — СНАЧАЛА (просьба Ярослава 16.11.26): прослушать сам голос, не выбирая
        # его. Пока звучит — ▶ становится ■ (стоп), повторный клик останавливает.
        _playing = (getattr(self, "_voice_play_name", "") == ent["name"])
        b_play = ctk.CTkButton(side, text=("■" if _playing else "▶"), width=24, height=24,
                               corner_radius=6, font=FONT_TINY, fg_color="transparent",
                               hover_color=COLOR_SELECT,
                               text_color=(COLOR_BRAND if _playing else COLOR_TEXT_SEC),
                               command=lambda n=ent["name"]: self._voices_play(n))
        b_play.pack(side="left", padx=1)
        self._tip(b_play, _tr("Прослушать голос"))
        if getattr(self, "_voice_play_btn", None) is None:
            self._voice_play_btn = {}
        self._voice_play_btn[ent["name"]] = b_play
        if ent.get("custom"):
            b_ed = ctk.CTkButton(side, text="✎", width=24, height=24, corner_radius=6,
                                 font=FONT_TINY, fg_color="transparent",
                                 hover_color=COLOR_SELECT, text_color=COLOR_TEXT_SEC,
                                 command=lambda n=ent["name"]: self._voices_edit(n))
            b_ed.pack(side="left", padx=1)
            self._tip(b_ed, _tr("Изменить"))
            b_del = ctk.CTkButton(side, text="🗑", width=24, height=24, corner_radius=6,
                                  font=FONT_TINY, fg_color="transparent",
                                  hover_color=COLOR_SELECT, text_color=COLOR_TEXT_SEC,
                                  command=lambda e=ent: self._voices_delete(e))
            b_del.pack(side="left", padx=1)
            self._tip(b_del, _tr("Удалить"))

        def pick(_e=None, n=ent["name"]):
            self._voices_pick(n)
        for w in (card, name_lbl, sub_lbl):
            w.bind("<Button-1>", pick, add="+")
        card.bind("<Enter>", lambda _e: card.configure(border_color=COLOR_ACCENT), add="+")

        def _leave(_e=None, n=ent["name"]):
            on = bool((getattr(self, "_voice_rows", {}) or {}).get(n, {}).get("sel"))
            try:
                card.configure(border_color=(COLOR_ACCENT if on else COLOR_BORDER))
            except Exception:
                pass
        card.bind("<Leave>", _leave, add="+")

    def _voices_fill(self):
        """Перерисовать список голосов текущего движка."""
        if not getattr(self, "voices_list", None):
            return
        try:
            for w in self.voices_list.winfo_children():
                w.destroy()
            self._voice_rows = {}
            self._voice_play_btn = {}
            ent = self._voices_entries()
            try:
                cur = self.tts_combo.get()
            except Exception:
                cur = getattr(self, "current_tts_name", "")
            eng = (self.current_engine or "").upper()
            self.voices_title.configure(text=_tr("Голоса"))
            self.voices_sub.configure(
                text=f"{eng} · {len(ent)} " + _tr("голосов") + "\n"
                     + _tr("Голоса: выберите голос для движка"))
            for i, e in enumerate(ent):
                self._voices_row(self.voices_list, e, i, e["name"] == cur)
            if self.current_engine == "Piper":
                self.btn_voices_add.configure(text=_tr("📂  Свой голос Piper…"),
                                              command=lambda: self._import_piper_voice(None, None))
            elif self.current_engine == "Qwen":
                self.btn_voices_add.configure(text=_tr("✨ Дизайн голоса"),
                                              command=self._qwen_design_dialog)
            else:
                self.btn_voices_add.configure(text="🎙  " + _tr("Записать свой голос"),
                                              command=lambda: self.add_custom_voice())
        except Exception as e:
            print(f"⚠️ список голосов: {e}")

    def _voices_show(self, on=None):
        """Показать/скрыть панель голосов вместо инспектора."""
        on = (not getattr(self, "_voices_on", False)) if on is None else bool(on)
        if not getattr(self, "voices_panel", None):
            return
        self._voices_on = on
        try:
            if on:
                # панель моделей — та же ячейка: прячем без рекурсии
                if getattr(self, "_models_on", False):
                    self._models_on = False
                    self.models_panel.grid_remove()
                self._voices_fill()
                self.sidebar.grid_remove()
                self.voices_panel.grid()
                self.voices_panel.lift()
                self._rail_mark(self.rail_voices)
            else:
                self.voices_panel.grid_remove()
                # звук прослушки не должен играть после закрытия панели
                try:
                    self._voice_preview_stop()
                except Exception:
                    pass
                self._voice_play_name = ""
                if not getattr(self, "_focus_on", False):
                    self.sidebar.grid()
                self._rail_mark(None)
        except Exception as e:
            print(f"⚠️ панель голосов: {e}")

    def _voices_pick(self, name):
        """Выбрать голос из панели — как выбор в списке «Озвучка»."""
        try:
            self.tts_combo.set(name)
        except Exception:
            pass
        try:
            self.on_tts_change(name)
        except Exception as e:
            print(f"⚠️ выбор голоса: {e}")
        self._voices_sel_mark(name)

    def _voices_play(self, name):
        """▶/■ — прослушать образец голоса (или остановить), не меняя выбранный голос.

        Играем сохранённую запись голоса — тот самый «базовый» образец, по которому
        Vox клонирует тембр (плюс общая громкость голоса, если настроена)."""
        if getattr(self, "_voice_play_name", "") == name:
            self._voice_play_name = ""
            self._voice_preview_stop()
            self._voices_play_mark()
            return
        vid, info = self._find_voice(name)
        path = (info or {}).get("path") or ""
        if not path or not os.path.isfile(path) or os.path.splitext(path)[1].lower() not in (
                ".wav", ".flac", ".ogg", ".mp3", ".m4a"):
            # у Piper в списке лежит файл модели (.onnx), у встроенных Qwen речи нет
            self.update_status(f"🔇 {name}: " + _tr("образца нет — запишите голос"))
            return
        self._voice_preview_stop()
        gain = 0
        try:
            gain = int(self._voice_gain(name) or 0)
        except Exception:
            gain = 0
        self._voice_play_name = name
        self._voices_play_mark()

        def work():
            try:
                if os.path.splitext(path)[1].lower() == ".wav":
                    with wave.open(path) as w:
                        sr = w.getframerate()
                        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
                    if gain:
                        data = VoiceRecorderDialog._apply_gain(data, gain)
                    if getattr(self, "book_mode", False):
                        data = self._book_limit_peak(data)
                    sd.play(data, samplerate=sr, blocking=True)
                else:
                    self._play_wav(path)
            except Exception as e:
                print(f"⚠️ прослушка голоса: {e}")
                try:
                    self.after(0, lambda: self.update_status(f"⚠️ {name}: {e}"))
                except Exception:
                    pass
            finally:
                if getattr(self, "_voice_play_name", "") == name:
                    self._voice_play_name = ""
                try:
                    self.after(0, self._voices_play_mark)
                except Exception:
                    pass
        threading.Thread(target=work, daemon=True).start()

    def _voices_play_mark(self):
        """▶/■ только на нужной карточке — без перерисовки всего списка (16.11.26)."""
        cur = getattr(self, "_voice_play_name", "")
        for n, b in (getattr(self, "_voice_play_btn", {}) or {}).items():
            on = (n == cur)
            try:
                b.configure(text=("■" if on else "▶"),
                            text_color=(COLOR_BRAND if on else COLOR_TEXT_SEC))
            except Exception:
                pass

    def _voices_sel_mark(self, name):
        """Выбранный голос: рамка карточки и галочка — тоже без пересборки списка."""
        for n, r in (getattr(self, "_voice_rows", {}) or {}).items():
            on = (n == name)
            if r.get("sel") == on:
                continue
            r["sel"] = on
            try:
                r["card"].configure(fg_color=(COLOR_ACCENT_SOFT if on else COLOR_PANEL),
                                    border_color=(COLOR_ACCENT if on else COLOR_BORDER))
            except Exception:
                pass
            try:
                if on:
                    r["chk"].pack(side="left", padx=(5, 0))
                else:
                    r["chk"].pack_forget()
            except Exception:
                pass

    def _voices_edit(self, name):
        """✎ — открыть правку образца (или дизайн голоса у встроенных Qwen)."""
        try:
            if self.current_engine == "Qwen" and name in QWEN_DISPLAY:
                self._qwen_design_dialog()
            elif self.current_engine == "Piper":
                self._import_piper_voice(None, None)
            else:
                self.add_custom_voice(initial_slot=name)
        except Exception as e:
            print(f"⚠️ правка голоса: {e}")

    def _voices_delete(self, ent):
        """🗑 — удалить свой голос (с подтверждением, как в окне образца)."""
        try:
            if self._delete_voice(vid=ent.get("vid"), name=ent.get("name")):
                self._voices_fill()
        except Exception as e:
            print(f"⚠️ удаление голоса: {e}")

    # ── панель «Модель ИИ» — третья страница левой панели (16.11.26) ──────────
    # Ярослав: кнопка «Модели» в рейке поднята выше «Голосов» и открывает выбор
    # модели ИИ ПРЯМО В ПАНЕЛИ: что установлено и где лежит, сколько занимает на
    # диске, кнопка «Скачать» для недостающих, своя GGUF с диска и ссылки на
    # Hugging Face (каждой модели и общий каталог GGUF).

    def _models_dir(self):
        """Папка, куда качаются и из которой берутся модели анализа."""
        d = os.path.join(self.BASE_DIR, "models_llm")
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass
        return d

    def _build_models_panel(self):
        """Собрать панель моделей (в той же ячейке сетки, что инспектор и голоса)."""
        self._models_on = False
        self.models_panel = ctk.CTkFrame(self, width=348, fg_color=COLOR_INSPECTOR,
                                         corner_radius=R_PANEL, border_width=1,
                                         border_color=COLOR_BORDER)
        self.models_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 8), pady=10)
        self.models_panel.grid_propagate(False)
        self.models_panel.grid_columnconfigure(0, weight=1)
        self.models_panel.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self.models_panel, width=1, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 4))
        self.models_title = ctk.CTkLabel(head, text=_tr("Модель ИИ"),
                                          font=(FONT_FAMILY, 15, "bold"),
                                          text_color=COLOR_TEXT_MAIN)
        self.models_title.pack(side="left")
        self.btn_models_back = ctk.CTkButton(head, text="✕", width=26, height=26,
                                              corner_radius=8, font=FONT_SMALL,
                                              fg_color="transparent", hover_color=COLOR_SELECT,
                                              text_color=COLOR_TEXT_SEC,
                                              command=lambda: self._models_show(False))
        self.btn_models_back.pack(side="right")
        self._tip(self.btn_models_back, _tr("Назад"))

        self.models_sub = ctk.CTkLabel(self.models_panel, text="", font=FONT_TINY,
                                        text_color=COLOR_TEXT_SEC, anchor="w",
                                        justify="left", wraplength=252)
        self.models_sub.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))

        self.models_list = ctk.CTkScrollableFrame(self.models_panel, width=1, fg_color="transparent",
                                                   scrollbar_button_color=COLOR_BORDER,
                                                   scrollbar_button_hover_color=COLOR_TEXT_SEC)
        self.models_list.grid(row=2, column=0, sticky="nsew", padx=(10, 2), pady=(0, 4))
        self.models_list.grid_columnconfigure(0, weight=1)

        foot = ctk.CTkFrame(self.models_panel, width=1, fg_color="transparent")
        foot.grid(row=3, column=0, sticky="ew", padx=14, pady=(2, 4))
        foot.grid_columnconfigure(0, weight=1)
        foot.grid_columnconfigure(1, weight=1)
        self.btn_models_dir = ctk.CTkButton(foot, text="📂 " + _tr("Папка"), width=1, height=30,
                                            corner_radius=8, font=FONT_SMALL,
                                            fg_color=COLOR_FILL_SOFT,
                              hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                              border_width=1, border_color=COLOR_BORDER,
                              command=self._open_models_folder)
        self.btn_models_dir.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self._tip(self.btn_models_dir, _tr("Открыть папку с моделями"))
        b_own = ctk.CTkButton(foot, text="＋ " + _tr("Своя модель"), width=1, height=30,
                              corner_radius=8, font=FONT_SMALL, fg_color=COLOR_FILL_SOFT,
                              hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                              border_width=1, border_color=COLOR_BORDER,
                              command=self._models_pick_file)
        self.btn_models_own = b_own
        b_own.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self._tip(b_own, _tr("Добавить .gguf с диска"))

        b_hf = ctk.CTkButton(self.models_panel, text="🌐 " + _tr("Модели на Hugging Face"),
                             width=1, height=30, corner_radius=8, font=FONT_SMALL,
                             fg_color="transparent", hover_color=COLOR_SELECT,
                             text_color=COLOR_BOOK, border_width=1, border_color=COLOR_BORDER,
                             command=self._open_hf_models)
        self.btn_models_hf = b_hf
        b_hf.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 14))

        self.models_panel.grid_remove()

    def _models_entries(self):
        """Строки панели: пакеты FAIR (есть/нет на диске) + свои GGUF из папки и с диска."""
        out = []
        try:
            cur = self.llm_display.get(self.llm_combo.get(), "")
        except Exception:
            cur = ""
        llm = getattr(self, "llm_models", {}) or {}
        en = (UI_LANG == "en")
        pack_names = set()
        for p in self.MODEL_PACKS:
            nm = p["name"]
            pack_names.add(nm)
            path = llm.get(nm) or os.path.join(self._models_dir(), nm)
            have = os.path.isfile(path)
            mb = 0.0
            try:
                mb = os.path.getsize(path) / 1048576.0
            except Exception:
                mb = 0.0
            url = p.get("url") or ""
            out.append({"name": nm, "label": _tr(p.get("label") or nm), "pack": p,
                        "path": path if have else "", "have": have, "mb": mb,
                        "size_text": (p.get("size_text_en") if en else p.get("size_text")) or "",
                        "note": (p.get("note_en") if en else p.get("note")) or "",
                        "url": url.split("/resolve/")[0] if "/resolve/" in url else url,
                        "current": cur == nm, "own": False})
        for nm in sorted(llm.keys()):
            if nm in pack_names:
                continue
            path = llm.get(nm) or ""
            mb = 0.0
            try:
                mb = os.path.getsize(path) / 1048576.0
            except Exception:
                mb = 0.0
            base = nm[:-5] if nm.lower().endswith(".gguf") else nm
            lab = base[:22].rstrip("-_ ")
            if len(lab) < len(base):
                lab += "…"
            out.append({"name": nm, "label": lab,
                        "pack": None, "path": path, "have": bool(path and os.path.isfile(path)),
                        "mb": mb, "size_text": "", "note": "", "url": "",
                        "current": cur == nm, "own": True})
        return out

    def _models_row(self, parent, ent, idx):
        """Карточка модели: имя, где лежит и сколько занимает, ↗ HF, «Скачать»/«Выбрать»."""
        card = ctk.CTkFrame(parent, width=1, fg_color=(COLOR_ACCENT_SOFT if ent["current"] else COLOR_PANEL),
                            corner_radius=8, border_width=1,
                            border_color=(COLOR_ACCENT if ent["current"] else COLOR_BORDER))
        card.grid(row=idx, column=0, sticky="ew", pady=(0, 6), padx=(0, 2))
        card.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(card, width=1, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=(7, 0))
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top, text=ent["label"], font=(FONT_FAMILY, 12, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w", justify="left",
                     wraplength=126).grid(row=0, column=0, sticky="w")

        act = ctk.CTkFrame(top, width=1, fg_color="transparent")
        act.grid(row=0, column=1, sticky="e")
        if ent.get("url"):
            b_hf = ctk.CTkButton(act, text="↗", width=22, height=22, corner_radius=6,
                                 font=FONT_TINY, fg_color="transparent",
                                 hover_color=COLOR_SELECT, text_color=COLOR_TEXT_SEC,
                                 command=lambda u=ent["url"]: self._open_url(u))
            b_hf.pack(side="left", padx=(0, 3))
            self._tip(b_hf, _tr("Страница модели на Hugging Face"))
        if ent["have"]:
            b_use = ctk.CTkButton(act, text=(_tr("✓ Выбрана") if ent["current"] else _tr("Выбрать")),
                                  width=76, height=24, corner_radius=6, font=FONT_TINY,
                                  fg_color=(COLOR_BRAND if ent["current"] else COLOR_FILL_SOFT),
                                  hover_color=COLOR_BRAND_HOVER,
                                  text_color=(COLOR_ON_ACCENT if ent["current"] else COLOR_TEXT_MAIN),
                                  border_width=(0 if ent["current"] else 1),
                                  border_color=COLOR_BORDER,
                                  state=("disabled" if ent["current"] else "normal"),
                                  command=lambda n=ent["name"]: self._models_use(n))
            b_use.pack(side="left")
        else:
            b_dl = ctk.CTkButton(act, text="⬇ " + _tr("Скачать"), width=80, height=24,
                                 corner_radius=6, font=FONT_TINY, fg_color=COLOR_FILL_SOFT,
                                 hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                 border_width=1, border_color=COLOR_BORDER)
            b_dl.pack(side="left")

        if ent["have"]:
            # где лежит: папка проекта — «models_llm», чужая папка — «вне папки»
            # (полный путь — в подсказке при наведении, в карточке он не влезает)
            where = os.path.dirname(ent["path"]) if ent["path"] else ""
            proj = os.path.normcase(os.path.abspath(self.BASE_DIR))
            inside = os.path.normcase(os.path.abspath(where)).startswith(proj + os.sep)
            bits = [_tr("на диске") + f" {ent['mb']:.0f} " + _tr("МБ"),
                    (_tr("в папке models_llm") if inside else _tr("вне папки"))]
            if ent.get("note"):
                bits.insert(0, ent["note"])
            sub = " · ".join([x for x in bits if x])
        else:
            bits = [_tr("не скачана"), ent.get("size_text") or ""]
            if ent.get("note"):
                bits.insert(0, ent["note"])
            sub = " · ".join([x for x in bits if x])
        sub_lbl = ctk.CTkLabel(card, text=sub, font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                               anchor="w", justify="left", wraplength=236)
        sub_lbl.grid(row=1, column=0, sticky="w", padx=(10, 8), pady=(0, 7))
        if ent["have"] and ent["path"]:
            self._tip(sub_lbl, ent["path"])

        if not ent["have"] and ent.get("pack"):
            bar = ctk.CTkProgressBar(card, height=4, corner_radius=2,
                                     progress_color=COLOR_BRAND, fg_color=COLOR_BORDER)
            bar.set(0)
            bar.grid(row=2, column=0, sticky="ew", padx=(10, 8), pady=(0, 3))
            bar.grid_remove()
            info = ctk.CTkLabel(card, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                                anchor="w", justify="left", wraplength=236)
            info.grid(row=3, column=0, sticky="w", padx=(10, 8), pady=(0, 7))
            info.grid_remove()
            b_dl.configure(command=lambda e=ent, b=bar, i=info: self._models_download_row(e, b, i))

        if ent["have"]:
            def use(_e=None, n=ent["name"]):
                if not ent["current"]:
                    self._models_use(n)
            try:
                card.bind("<Button-1>", use, add="+")
            except Exception:
                pass

    def _models_fill(self):
        """Перерисовать список моделей."""
        if not getattr(self, "models_list", None):
            return
        try:
            for w in self.models_list.winfo_children():
                w.destroy()
            ent = self._models_entries()
            have = sum(1 for e in ent if e["have"])
            self.models_title.configure(text=_tr("Модель ИИ"))
            # подписи кнопок — по языку интерфейса (панель собирается один раз)
            try:
                self.btn_models_dir.configure(text="📂 " + _tr("Папка"))
                self.btn_models_own.configure(text="＋ " + _tr("Своя модель"))
                self.btn_models_hf.configure(text="🌐 " + _tr("Модели на Hugging Face"))
            except Exception:
                pass
            self.models_sub.configure(
                text=f"{_tr('Установлено')}: {have} / {len(ent)} · models_llm\n"
                     + _tr("Модель ИИ: выберите модель для анализа"))
            for i, e in enumerate(ent):
                self._models_row(self.models_list, e, i)
        except Exception as e:
            print(f"⚠️ список моделей: {e}")

    def _models_show(self, on=None):
        """Показать/скрыть панель моделей вместо инспектора (кнопка «Модели» в рейке)."""
        on = (not getattr(self, "_models_on", False)) if on is None else bool(on)
        if not getattr(self, "models_panel", None):
            return
        self._models_on = on
        try:
            if on:
                # панель голосов живёт в той же ячейке — прячем без рекурсии
                if getattr(self, "_voices_on", False):
                    self._voices_on = False
                    self.voices_panel.grid_remove()
                self._models_fill()
                self.sidebar.grid_remove()
                self.models_panel.grid()
                self.models_panel.lift()
                self._rail_mark(self.rail_models)
            else:
                self.models_panel.grid_remove()
                if not getattr(self, "_focus_on", False) and not getattr(self, "_voices_on", False):
                    self.sidebar.grid()
                    self._rail_mark(None)
        except Exception as e:
            print(f"⚠️ панель моделей: {e}")

    def _models_use(self, name):
        """Выбрать модель из панели — тем же путём, что выбор в списке «Модель ИИ»."""
        try:
            disp = next((d for d, a in (self.llm_display or {}).items() if a == name), None)
            if not disp:
                return
            self.llm_combo.set(disp)
            self.on_llm_change(disp)
        except Exception as e:
            print(f"⚠️ выбор модели: {e}")
        self._models_fill()

    def _models_pick_file(self):
        """«Своя модель»: выбрать .gguf с диска, затем обновить панель."""
        try:
            self.pick_llm_file()
        finally:
            self._models_fill()

    def _models_download_row(self, ent, bar, info):
        """⬇ Скачать пакет модели в models_llm — с прогрессом прямо в карточке."""
        pack = ent.get("pack")
        if not pack:
            return
        if getattr(self, "_dl_busy", False):
            self.update_status("⏳ " + _tr("Уже идёт загрузка"))
            return
        self._dl_busy = True
        try:
            bar.grid()
            info.grid()
            bar.set(0)
            info.configure(text=_tr("Подготовка…"))
        except Exception:
            pass
        holder = ctk.CTkToplevel(self)
        holder.withdraw()
        btn_fake = ctk.CTkButton(holder, text="")
        self._dl_pack = pack
        self._dl_cancel = threading.Event()

        def work():
            try:
                self._download_model(holder, bar, info, btn_fake)
            except Exception as e:
                msg = str(e)[:120]
                print(f"⚠️ загрузка модели: {e}")
                try:
                    self.after(0, lambda: info.configure(text="❌ " + msg))
                except Exception:
                    pass
            finally:
                self._dl_busy = False
                try:
                    if holder.winfo_exists():
                        holder.destroy()
                except Exception:
                    pass
                try:
                    self.after(0, self._models_fill)
                except Exception:
                    pass
        threading.Thread(target=work, daemon=True).start()

    def _open_models_folder(self):
        """📂 Открыть папку models_llm в проводнике."""
        try:
            os.startfile(self._models_dir())
        except Exception as e:
            self.update_status(f"⚠️ {e}")

    def _open_url(self, url):
        """Открыть ссылку в браузере (Hugging Face и пр.)."""
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception as e:
            print(f"⚠️ ссылка: {e}")

    def _open_hf_models(self):
        """🌐 Каталог GGUF-моделей на Hugging Face (только для чтения, ничего не качает)."""
        self._open_url("https://huggingface.co/models?library=gguf&sort=downloads")

    # ── библиотека ────────────────────────────────────────────────────────────

    def _lib_dir(self):
        d = os.path.join(DATA_DIR, "library")
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass
        return d

    def _lib_index_path(self):
        return os.path.join(self._lib_dir(), "index.json")

    def _lib_load(self):
        try:
            with open(self._lib_index_path(), encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _lib_save(self):
        try:
            with open(self._lib_index_path(), "w", encoding="utf-8") as f:
                json.dump(self._lib_entries, f, ensure_ascii=False, indent=1)
        except Exception as e:
            print(f"⚠️ библиотека: {e}")

    @staticmethod
    def _lib_kind_of(source, title=""):
        s = (source or "").lower()
        t = (title or "").lower()
        if any(k in s for k in ("youtube", "youtu.be", "rutube", "vk.com/video", "vkvideo")):
            return "video"
        if any(k in s for k in (".epub", ".fb2", ".mobi", ".djvu")) or "книга" in t:
            return "book"
        if any(k in s for k in ("история", "рассказ", "story")) or "история" in t:
            return "story"
        return "article"

    def _lib_ensure_current(self, text=None):
        """Проект для текущего текста: найти по содержимому или создать новый.
        Нужно, чтобы озвучка без анализа тоже попадала в библиотеку отдельным
        проектом (текст + аудио), как и любая другая (17.11.26)."""
        try:
            if text is None:
                text = self.result_box.get("1.0", "end-1c")
        except Exception:
            text = text or ""
        text = (text or "").strip()
        if len(text) < 20:
            return None
        entries = getattr(self, "_lib_entries", None)
        if entries is None:
            entries = self._lib_entries = self._lib_load()
        cur = self._lib_entry()
        if cur and (cur.get("text") or "").strip() == text:
            return cur
        for e in entries:
            if (e.get("text") or "").strip() == text:
                self._lib_current = e.get("id")
                return e
        title = self._lib_title_of(text)
        return self._lib_touch(text, source=getattr(self, "_last_source", "") or "",
                               kind=self._lib_kind_of(getattr(self, "_last_source", ""), title),
                               title=title)

    @staticmethod
    def _lib_title_of(text):
        for line in (text or "").splitlines():
            line = line.strip().strip("#").strip()
            if len(line) >= 3:
                return line[:90]
        return _tr("Без названия")

    def _lib_touch(self, text, source="", kind=None, title=None):
        """Запомнить документ в библиотеке (после анализа или «Без изменений»)."""
        text = (text or "").strip()
        if len(text) < 20:
            return
        entries = getattr(self, "_lib_entries", None)
        if entries is None:
            entries = self._lib_entries = self._lib_load()
        title = (title or self._lib_title_of(text))[:90]
        kind = kind or self._lib_kind_of(source, title)
        words = len(re.findall(r"[\wА-Яа-яЁё]+", text))
        now = time.time()
        # тот же текст — не плодим дубли, только освежаем дату
        for e in entries:
            if (e.get("text") or "") == text:
                e.update({"title": title, "source": source or e.get("source", ""),
                          "kind": kind, "created": now, "words": words, "chars": len(text)})
                self._lib_current = e.get("id")
                self._lib_save()
                self._lib_render()
                return e
        entry = {"id": time.strftime("%Y%m%d-%H%M%S") + f"-{len(entries) % 97}",
                 "title": title, "kind": kind, "source": source or "", "created": now,
                 "words": words, "chars": len(text), "text": text,
                 "audio": "", "duration": 0}
        entries.insert(0, entry)
        self._lib_entries = entries[:300]
        self._lib_current = entry["id"]
        self._lib_save()
        self._lib_render()
        return entry

    def _lib_entry(self, entry_id=None):
        eid = entry_id or getattr(self, "_lib_current", None)
        for e in getattr(self, "_lib_entries", []) or []:
            if e.get("id") == eid:
                return e
        return None

    def _lib_attach_audio(self, wav_path, duration=None):
        """Приложить готовую озвучку к записи библиотеки (копией в library/).

        Все озвучки сохраняются: если у проекта уже есть звук, прежний не затираем,
        а кладём в «версии» (takes) — к любой можно вернуться через меню.
        Если проекта ещё нет (озвучили без анализа) — создаём его здесь (17.11.26)."""
        e = self._lib_entry()
        if not e:
            e = self._lib_ensure_current()
        if not e or not wav_path or not os.path.isfile(wav_path):
            return
        try:
            if duration is None:
                import wave as _w
                with _w.open(wav_path, "rb") as f:
                    duration = f.getnframes() / float(f.getframerate() or 1)
            la = getattr(self, "_last_audio", None) or ("", "", "", 0, "")
            engine = la[1] if len(la) > 1 else ""
            voice = la[2] if len(la) > 2 else ""
            # Библиотека — это проекты: храним ТОЛЬКО последнюю озвучку
            # (просьба Ярослава 18.11.26). Прежние версии не копим, файлы
            # старых версий (<id>_v*.wav) удаляем, чтобы не занимали диск.
            dst = os.path.join(self._lib_dir(), f"{e['id']}.wav")
            # normcase: на Windows «a.wav» и «A.wav» — один файл, иначе SameFileError
            if os.path.normcase(os.path.abspath(wav_path)) != os.path.normcase(os.path.abspath(dst)):
                try:
                    shutil.copyfile(wav_path, dst)
                except shutil.SameFileError:
                    pass
            e.pop("takes", None)
            try:
                for name in os.listdir(self._lib_dir()):
                    if name.startswith(f"{e['id']}_v") and name.lower().endswith(".wav"):
                        os.remove(os.path.join(self._lib_dir(), name))
            except Exception:
                pass
            e["audio"] = dst
            e["duration"] = round(float(duration or 0), 1)
            e["engine"] = engine
            e["voice"] = voice
            e["audio_created"] = time.time()
            self._lib_save()
            self._lib_render()
            self._update_docbar()
        except Exception as ex:
            print(f"⚠️ библиотека (аудио): {ex}")

    def _lib_use_take(self, entry_id, idx):
        """Сделать версию озвучки текущей (прежнюю — обратно в версии)."""
        e = self._lib_entry(entry_id)
        if not e:
            return
        takes = e.get("takes") or []
        if not (0 <= idx < len(takes)):
            return
        t = takes[idx]
        takes[idx] = {"file": e.get("audio") or "", "duration": e.get("duration") or 0,
                      "engine": e.get("engine") or "", "voice": e.get("voice") or "",
                      "created": e.get("audio_created") or 0}
        e["audio"] = t.get("file") or ""
        e["duration"] = t.get("duration") or 0
        e["engine"] = t.get("engine") or ""
        e["voice"] = t.get("voice") or ""
        e["audio_created"] = t.get("created") or 0
        e["takes"] = takes
        self._lib_save()
        self._lib_open(entry_id)

    def _reveal_file(self, path):
        """Показать файл в проводнике (выделенным)."""
        try:
            if path and os.path.isfile(path):
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            elif path:
                os.startfile(os.path.dirname(path))
        except Exception as e:
            print(f"⚠️ проводник: {e}")

    def _lib_set_kind(self, entry_id, kind):
        e = self._lib_entry(entry_id)
        if not e:
            return
        e["kind"] = kind
        self._lib_save()
        self._lib_render()

    def _lib_set_filter(self, key):
        self._lib_filter = key
        self._lib_style_chips()
        self._lib_render()

    def _lib_style_chips(self):
        cur = getattr(self, "_lib_filter", "all")
        for k, b in (getattr(self, "_lib_chips", {}) or {}).items():
            try:
                if k == cur:
                    b.configure(fg_color=COLOR_TEXT_MAIN, text_color=COLOR_BG,
                                border_color=COLOR_TEXT_MAIN, hover_color=COLOR_TEXT_MAIN)
                else:
                    b.configure(fg_color="transparent", text_color=COLOR_TEXT_SEC,
                                border_color=COLOR_BORDER, hover_color=COLOR_SELECT)
            except Exception:
                pass

    @staticmethod
    def _lib_when(ts):
        """«Сегодня» / «Вчера» / дата — как в макете."""
        try:
            d = time.localtime(ts)
            t = time.localtime()
            if (d.tm_year, d.tm_yday) == (t.tm_year, t.tm_yday):
                return _tr("Сегодня")
            y = time.localtime(time.time() - 86400)
            if (d.tm_year, d.tm_yday) == (y.tm_year, y.tm_yday):
                return _tr("Вчера")
            return time.strftime("%d.%m", d)
        except Exception:
            return ""

    @staticmethod
    def _plural(n, one, few, many):
        n = abs(int(n or 0))
        if n % 10 == 1 and n % 100 != 11:
            return one
        if 2 <= n % 10 <= 4 and not (12 <= n % 100 <= 14):
            return few
        return many

    @staticmethod
    def _lib_dur(sec):
        try:
            sec = int(round(float(sec or 0)))
        except Exception:
            sec = 0
        return f"{sec // 60}:{sec % 60:02d}"

    def _lib_render(self):
        """Перерисовать список библиотеки (поиск, фильтр, группы по датам)."""
        try:
            lst = self.lib_list
        except Exception:
            return
        for w in lst.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass
        q = ""
        try:
            q = (self.lib_search.get() or "").strip().lower()
        except Exception:
            pass
        kind = getattr(self, "_lib_filter", "all")
        entries = getattr(self, "_lib_entries", []) or []
        shown = []
        for e in entries:
            if kind != "all" and (e.get("kind") or "article") != kind:
                continue
            if q and q not in (e.get("title") or "").lower() and q not in (e.get("text") or "").lower():
                continue
            shown.append(e)

        glyph = {"article": "≡", "book": "▭", "video": "▶", "note": "✎", "story": "❖"}
        group = None
        for e in shown:
            g = self._lib_when(e.get("created") or 0)
            if g != group:
                group = g
                ctk.CTkLabel(lst, text=(g or "").upper(), font=(FONT_FAMILY, 8, "bold"),
                             text_color=COLOR_TEXT_SEC, anchor="w").pack(
                    fill="x", padx=8, pady=(8, 4))
            active = (e.get("id") == getattr(self, "_lib_current", None))
            row = ctk.CTkFrame(lst, fg_color=COLOR_PANEL if active else "transparent",
                               corner_radius=R_SOFT)
            row.pack(fill="x", padx=4, pady=1)
            ic = ctk.CTkLabel(row, text=glyph.get(e.get("kind") or "article", "≡"),
                              width=28, height=28, corner_radius=7, font=(FONT_FAMILY, 11),
                              fg_color=COLOR_ACCENT_SOFT if active else COLOR_CARD,
                              text_color=COLOR_ACCENT if active else COLOR_TEXT_SEC)
            ic.pack(side="left", padx=(6, 8), pady=7)
            body = ctk.CTkFrame(row, fg_color="transparent")
            body.pack(side="left", fill="x", expand=True, pady=6)
            title = ctk.CTkLabel(body, text=e.get("title") or "", font=(FONT_FAMILY, 11, "bold"),
                                 text_color=COLOR_TEXT_MAIN, anchor="w", justify="left",
                                 wraplength=168)
            title.pack(fill="x")
            dur = self._lib_dur(e.get("duration") or 0)
            meta_bits = [f"{e.get('words') or 0} сл."]
            if e.get("duration"):
                meta_bits.append(dur)
            elif e.get("chars"):
                meta_bits.append(self._lib_dur((e.get("chars") or 0) / 14.0))
            meta = ctk.CTkLabel(body, text=" · ".join(meta_bits), font=FONT_TINY,
                                text_color=COLOR_GREEN if e.get("audio") else COLOR_TEXT_SEC,
                                anchor="w")
            meta.pack(fill="x")
            for w in (row, ic, body, title, meta):
                # клик — выделить, двойной клик — войти в проект (18.11.26)
                w.bind("<Button-1>", lambda _e, i=e.get("id"): self._lib_select(i), add="+")
                w.bind("<Double-Button-1>", lambda _e, i=e.get("id"): self._lib_open(i), add="+")
                w.bind("<Button-3>", lambda _e, i=e.get("id"): self._lib_menu(_e, i), add="+")
                if not active:
                    w.bind("<Enter>", lambda _e, r=row: r.configure(fg_color=COLOR_SELECT), add="+")
                    w.bind("<Leave>", lambda _e, r=row: r.configure(fg_color="transparent"), add="+")

        if not shown:
            ctk.CTkLabel(lst, text=_tr("Пока пусто") + "\n" + _tr("Разберите текст — он появится здесь"),
                         font=FONT_SMALL, text_color=COLOR_TEXT_SEC, justify="left",
                         anchor="w").pack(fill="x", padx=10, pady=14)
        try:
            total = len(entries)
            mb = 0.0
            for e in entries:
                p = e.get("audio") or ""
                if p and os.path.isfile(p):
                    mb += os.path.getsize(p) / 1e6
            word = self._plural(total, _tr("текст"), _tr("текста"), _tr("текстов"))
            self.lib_foot_lbl.configure(text=f"{total} {word} · {mb:.0f} МБ")
        except Exception:
            pass

    def _lib_menu(self, event, entry_id):
        e = self._lib_entry(entry_id)
        if not e:
            return
        m = tk.Menu(self, tearoff=0)
        m.add_command(label=_tr("Открыть"), command=lambda: self._lib_open(entry_id))
        if e.get("audio") and os.path.isfile(e["audio"]):
            m.add_command(label=_tr("Слушать озвучку"),
                          command=lambda: self._lib_open(entry_id, play=True))
        m.add_command(label=_tr("Озвучить заново"),
                      command=lambda: self._lib_open(entry_id, play=True))
        m.add_separator()
        # тип проекта — можно поправить вручную (статья / книга / видео / история)
        tm = tk.Menu(m, tearoff=0)
        for k, lbl in (("article", _tr("Статья")), ("book", _tr("Книга")),
                       ("video", _tr("Видео")), ("story", _tr("История")),
                       ("note", _tr("Заметка"))):
            tm.add_command(label=("● " if (e.get("kind") or "article") == k else "   ") + lbl,
                           command=lambda k=k: self._lib_set_kind(entry_id, k))
        m.add_cascade(label=_tr("Тип проекта"), menu=tm)
        # «Версии озвучки» больше не показываем: проект хранит только последнюю
        # озвучку (просьба Ярослава 18.11.26).
        if e.get("audio"):
            m.add_command(label=_tr("Показать файл озвучки"),
                          command=lambda p=e["audio"]: self._reveal_file(p))
        m.add_separator()
        m.add_command(label=_tr("Удалить из библиотеки"),
                      command=lambda: self._lib_delete(entry_id))
        try:
            _style_tk_menu(m)
            m.tk_popup(event.x_root, event.y_root)
        except Exception:
            pass

    def _lib_delete(self, entry_id):
        e = self._lib_entry(entry_id)
        self._lib_entries = [x for x in getattr(self, "_lib_entries", [])
                             if x.get("id") != entry_id]
        files = []
        if e:
            if e.get("audio"):
                files.append(e["audio"])
            for t in (e.get("takes") or []):
                if t.get("file"):
                    files.append(t["file"])
        for p in files:
            try:
                if p and os.path.isfile(p):
                    os.remove(p)
            except Exception:
                pass
        if getattr(self, "_lib_current", None) == entry_id:
            self._lib_current = None
        self._lib_save()
        self._lib_render()

    def _lib_open(self, entry_id, play=False):
        e = self._lib_entry(entry_id)
        if not e:
            return
        self._lib_current = entry_id
        # Режим «Книга по голосам» скрывает обычное поле текста (book_view вместо
        # result_box) — при входе в проект из библиотеки выходим из него и чистим
        # фрагменты прошлой книги, иначе новый текст просто не видно (18.11.26).
        if getattr(self, "book_mode", False):
            try:
                self._book_disable()
            except Exception:
                pass
        self.book_items = []
        self.book_source = ""
        try:
            self._book_render_view()
            self._book_refresh_panel([self.BOOK_AUTHOR])
        except Exception:
            pass
        self._set_box_text(e.get("text") or "", generated=False)
        self.box_is_source = False
        self._last_source = e.get("source") or ""
        try:
            self.crumb_cur.configure(text=e.get("title") or _tr("Текст"))
        except Exception:
            pass
        if e.get("audio") and os.path.isfile(e["audio"]):
            self._last_audio = (e.get("text") or "", e.get("engine") or self.current_engine,
                                e.get("voice") or self.tts_combo.get(), self.speech_rate, e["audio"])
            # Озвучка проекта сразу грузится в нижнюю панель: Play/Pause готовы к работе
            self._load_player_audio(e["audio"], e)
        else:
            self._load_player_audio("", e)
        self._update_docbar()
        self._lib_render()
        self._rail_mark(self.rail_lib)
        if play:
            self.after(150, self.play_result)

    def _lib_select(self, entry_id):
        """Одиночный клик — выделить проект (подсветка), без открытия."""
        if getattr(self, "_lib_current", None) == entry_id:
            return
        self._lib_current = entry_id
        self._lib_render()

    def _load_player_audio(self, path, entry=None):
        """Показать озвучку проекта в нижней панели (Play/Pause без автозапуска)."""
        title = (entry or {}).get("title") or _tr("Текст")
        try:
            if path and os.path.isfile(path):
                with wave.open(path) as w:
                    sr, ch = w.getframerate(), w.getnchannels()
                    raw = w.readframes(w.getnframes())
                    dur = w.getnframes() / float(sr or 1)
                data = np.frombuffer(raw, dtype=np.int16)
                if ch > 1:
                    data = data.reshape(-1, ch)
                self._close_play_stream()
                self._play_data, self._play_sr = data, sr
                self._play_pos = 0
                self._play_paused = False
                self._play_done = True
                self._playing = False
                self.player_title.configure(text=title)
                self.player_sub.configure(text=self._lib_dur(dur))
                self.progress_bar.set(0)
                self._pp_state(False)
            else:
                self._play_data, self._play_sr = None, None
                self._play_pos, self._play_done = 0, True
                self._playing = False
                self.player_title.configure(text=_tr("Готов к озвучке"))
                self.player_sub.configure(text="")
                self.progress_bar.set(0)
                self._pp_state(False)
        except Exception as ex:
            print(f"⚠️ плеер проекта: {ex}")

    def _build_library(self):
        """Правая панель «Библиотека»: поиск, фильтры, список, счётчик."""
        self.library = ctk.CTkFrame(self, width=272, fg_color=COLOR_INSPECTOR,
                                    corner_radius=R_PANEL, border_width=1,
                                    border_color=COLOR_BORDER)
        self.library.grid(row=0, column=3, sticky="nsew", padx=(0, 10), pady=10)
        self.library.grid_propagate(False)
        self.library.grid_rowconfigure(3, weight=1)
        self.library.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(self.library, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        self.lib_title_lbl = ctk.CTkLabel(head, text=_tr("Библиотека"),
                                          font=(FONT_FAMILY, 14, "bold"),
                                          text_color=COLOR_TEXT_MAIN)
        self.lib_title_lbl.pack(side="left")
        # Крестик закрытия панели (просьба Ярослава 17.11.26). Раньше справа висела
        # пилюля-счётчик: её принимали за кнопку закрытия, а она не кликалась.
        # Счётчик и так есть в подвале — «N текстов · X МБ».
        self.lib_close_btn = ctk.CTkButton(head, text="✕", width=24, height=24,
                                           corner_radius=6, font=(FONT_FAMILY, 12),
                                           fg_color="transparent", hover_color=COLOR_SELECT,
                                           text_color=COLOR_TEXT_SEC,
                                           command=lambda: self._toggle_library(False))
        self.lib_close_btn.pack(side="right")
        self._tip(self.lib_close_btn, _tr("Закрыть библиотеку"))

        self.lib_search = ctk.CTkEntry(self.library,
                                       placeholder_text=_tr("Поиск по текстам · Ctrl K"),
                                       font=FONT_SMALL, height=30, corner_radius=8,
                                       fg_color=COLOR_PANEL, border_width=1,
                                       border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN)
        self.lib_search.grid(row=1, column=0, sticky="ew", padx=14)
        self.lib_search.bind("<KeyRelease>", lambda e: self._lib_render())
        try:
            self._bind_clipboard_keys(self.lib_search._entry)
            self._attach_text_menu(self.lib_search._entry)
        except Exception:
            pass

        chips = ctk.CTkFrame(self.library, fg_color="transparent")
        chips.grid(row=2, column=0, sticky="ew", padx=12, pady=(8, 6))
        _chip_row1 = ctk.CTkFrame(chips, fg_color="transparent")
        _chip_row1.pack(fill="x")
        _chip_row2 = ctk.CTkFrame(chips, fg_color="transparent")
        _chip_row2.pack(fill="x", pady=(4, 0))
        self._lib_filter = "all"
        self._lib_chips = {}
        self._lib_chip_labels = {"all": "Все", "article": "Статьи", "book": "Книги",
                                 "video": "Видео", "story": "Истории", "note": "Заметки"}
        # Пять чипов в один ряд не влезали (нужно 276 px при 248 доступных) и
        # «Истории» обрезались — раскладываем в два ряда (17.11.26).
        for key, label, _row in (("all", _tr("Все"), _chip_row1),
                                 ("article", _tr("Статьи"), _chip_row1),
                                 ("book", _tr("Книги"), _chip_row1),
                                 ("video", _tr("Видео"), _chip_row2),
                                 ("story", _tr("Истории"), _chip_row2)):
            b = ctk.CTkButton(_row, text=label, height=24, corner_radius=R_PILL,
                              font=(FONT_FAMILY, 9), fg_color="transparent", hover_color=COLOR_SELECT,
                              border_width=1, border_color=COLOR_BORDER,
                              text_color=COLOR_TEXT_SEC, width=0,
                              command=lambda k=key: self._lib_set_filter(k))
            b.pack(side="left", padx=(0, 4))
            self._lib_chips[key] = b
        self._lib_style_chips()

        self.lib_list = ctk.CTkScrollableFrame(self.library, fg_color="transparent",
                                               scrollbar_button_color=COLOR_BORDER,
                                               scrollbar_button_hover_color=COLOR_TEXT_SEC)
        self.lib_list.grid(row=3, column=0, sticky="nsew", padx=(6, 4), pady=(0, 4))

        foot = ctk.CTkFrame(self.library, fg_color="transparent")
        foot.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 12))
        self.lib_foot_lbl = ctk.CTkLabel(foot, text="", font=FONT_TINY,
                                         text_color=COLOR_TEXT_SEC)
        self.lib_foot_lbl.pack(side="left")

        self._lib_entries = self._lib_load()
        self._lib_render()

    def _focus_lib_search(self):
        """Ctrl+K: курсор в поиск библиотеки (панель при этом показывается)."""
        self._toggle_library(force=True)
        try:
            self.lib_search.focus_set()
            self.lib_search._entry.select_range(0, "end")
        except Exception:
            pass

    def _retr_v21(self):
        """Подписи редизайна 2.1 — заново под текущий язык (собраны из частей)."""
        try:
            self.btn_len_custom.configure(text=_tr("Своя"))
            self.btn_play.configure(text="▶  " + _tr("Озвучить"))
            self.btn_book.configure(text="📖  " + _tr("Книга по голосам"))
            self.btn_book_emo.configure(text="🎭  " + _tr("Эмоции"))
            self.crumb_root.configure(text=_tr("Библиотека"))
            self.lib_title_lbl.configure(text=_tr("Библиотека"))
            self.lib_search.configure(placeholder_text=_tr("Поиск по текстам · Ctrl K"))
            for k, b in (getattr(self, "_lib_chips", {}) or {}).items():
                raw = self._lib_chip_labels.get(k)
                if raw:
                    b.configure(text=_tr(raw))
            if not getattr(self, "_lib_current", None):
                self.crumb_cur.configure(text=_tr("Новый текст"))
            self._lib_style_chips()
            self._lib_render()
            self._update_docbar()
            self._sync_docbar_voice()
            self._sync_vox_voice_field()      # описание голоса — на новом языке
        except Exception as e:
            print(f"⚠️ подписи 2.1: {e}")

    def _toggle_library(self, force=None):
        """Скрыть/показать правую панель. force=True — показать, False — скрыть."""
        if not hasattr(self, "library"):
            return
        cur = bool(getattr(self, "_lib_shown", True))
        show = (not cur) if force is None else bool(force)
        self._lib_shown = show
        try:
            if show:
                self.library.grid()
                self._rail_mark(self.rail_lib)
            else:
                self.library.grid_remove()
                self._rail_mark(None)
        except Exception:
            pass

    # ── строка «Длина · голос · счётчик» ─────────────────────────────────────

    LEN_PRESETS = {"10%": "Только суть (10%)", "30%": "Очень кратко (30%)",
                   "50%": "Кратко (50%)", "100%": "Речь для озвучки (100%)"}

    def _on_len_segment(self, label):
        preset = self.LEN_PRESETS.get(label)
        if not preset:
            return
        try:
            self.preset_menu.set(preset)
        except Exception:
            pass
        try:
            self.on_preset_select(preset)
        except Exception as e:
            print(f"⚠️ длина: {e}")

    def _sync_len_segment(self, preset=None):
        """Подсветить сегмент длины, если пресет — один из четырёх основных."""
        try:
            name = preset or self.preset_menu.get()
        except Exception:
            return
        for label, value in self.LEN_PRESETS.items():
            if value == name:
                try:
                    self.len_seg.set(label)
                except Exception:
                    pass
                return

    def _sync_docbar_voice(self):
        """Чип голоса в строке документа: «EN-Ryan-high · PIPER»."""
        try:
            voice = _voice_pretty(self.tts_combo.get() or "—")
            eng = (self.current_engine or "").upper()
            self.doc_voice_chip.configure(text=f"{voice} · {eng}" if eng else voice)
        except Exception:
            pass

    def _docbar_voice_click(self):
        """Быстрый выбор голоса из строки документа — тем же списком, что в инспекторе."""
        try:
            values = list(self.tts_combo.cget("values") or [])
        except Exception:
            values = []
        if not values:
            return
        m = tk.Menu(self, tearoff=0)
        cur = self.tts_combo.get()
        for v in values:
            # показываем красивое имя, а выбираем файл
            m.add_command(label=("● " if v == cur else "   ") + _voice_pretty(v),
                          command=lambda val=v: self._docbar_pick_voice(val))
        try:
            x = self.doc_voice_chip.winfo_rootx()
            y = self.doc_voice_chip.winfo_rooty() + self.doc_voice_chip.winfo_height()
            _style_tk_menu(m)
            m.tk_popup(x, y)
        except Exception:
            pass

    def _docbar_pick_voice(self, name):
        try:
            self.tts_combo.set(name)
            self.on_tts_change(name)
        except Exception as e:
            print(f"⚠️ голос: {e}")

    def _update_docbar(self):
        """Счётчик слов и оценка длительности озвучки в строке документа."""
        try:
            text = self.result_box.get("1.0", "end-1c")
        except Exception:
            return
        words = len(re.findall(r"[\wА-Яа-яЁё]+", text or ""))
        sec = (len(text or "") / 14.0) if text else 0
        audio = getattr(self, "_last_audio", None)
        if audio and audio[4] and os.path.isfile(audio[4]) and audio[0] == text:
            try:
                import wave as _w
                with _w.open(audio[4], "rb") as f:
                    sec = f.getnframes() / float(f.getframerate() or 1)
            except Exception:
                pass
        try:
            self.doc_words_label.configure(text=f"{words} " + _tr("слов") +
                                                (f" · {self._lib_dur(sec)}" if words else ""))
        except Exception:
            pass
        # подпись в плеере: что и каким голосом будет звучать
        try:
            e = self._lib_entry()
            title = (e or {}).get("title") or (self.crumb_cur.cget("text") if hasattr(self, "crumb_cur") else "")
            self.player_title.configure(text=title or _tr("Готов к озвучке"))
            voice = _voice_pretty(self.tts_combo.get()) if hasattr(self, "tts_combo") else ""
            bits = [b for b in (voice, (self.current_engine or "").upper()) if b]
            self.player_sub.configure(text=" · ".join(bits) + (f" · {self._lib_dur(sec)}" if words else ""))
        except Exception:
            pass

    # ── режим фокуса ─────────────────────────────────────────────────────────

    def _toggle_focus(self, force=None):
        """Скрыть панели и оставить только текст (Ctrl+B; Esc или кнопка
        «Полный вид» в шапке — выйти, 16.11.26)."""
        cur = bool(getattr(self, "_focus_on", False))
        on = (not cur) if force is None else bool(force)
        self._focus_on = on
        for w in (getattr(self, "rail", None), getattr(self, "sidebar", None),
                  getattr(self, "library", None), getattr(self, "voices_panel", None),
                  getattr(self, "models_panel", None)):
            if w is None:
                continue
            try:
                if on:
                    w.grid_remove()
                else:
                    w.grid()
            except Exception:
                pass
        # из фокуса — обратно: если была открыта панель голосов, вернуть её
        try:
            if not on and getattr(self, "_voices_on", False):
                self.sidebar.grid_remove()
                if getattr(self, "_models_on", False):
                    self.models_panel.grid_remove()
                self.voices_panel.grid()
            elif not on and getattr(self, "_models_on", False):
                self.sidebar.grid_remove()
                self.models_panel.grid()
        except Exception:
            pass
        # кнопка выхода из фокуса живёт в шапке (в фокусе рейки и панелей нет)
        try:
            if getattr(self, "btn_focus_exit", None) is not None:
                if on:
                    self.btn_focus_exit.grid()
                else:
                    self.btn_focus_exit.grid_remove()
        except Exception:
            pass
        try:
            self.update_status(_tr("Фокус: Esc — выйти, Ctrl+B — панели") if on
                               else _tr("Полный вид"))
        except Exception:
            pass

    def setup_ui(self):
        # ── каркас 2.1: рейка · инспектор · документ · библиотека ────────────
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_rail()          # узкая рейка иконок слева
        self._build_library()       # правая панель «Библиотека»

        # главная область создаётся ДО шапки: шапка живёт внутри неё
        self.main_area = ctk.CTkFrame(self, fg_color=COLOR_DOC, corner_radius=R_PANEL,
                                      border_width=1, border_color=COLOR_BORDER)
        self.main_area.grid(row=0, column=2, sticky="nsew", pady=10)
        self.main_area.grid_rowconfigure(3, weight=1)      # лист документа тянется
        self.main_area.grid_columnconfigure(0, weight=0)   # панель «Книга по голосам»
        self.main_area.grid_columnconfigure(1, weight=1)   # поле текста

        # ---------------- верхняя панель ----------------
        topbar = ctk.CTkFrame(self.main_area, fg_color="transparent", height=46)
        topbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(10, 0))
        topbar.grid_columnconfigure(0, weight=1)

        # слева — «хлебные крошки»: где мы и что открыто (макет 2.1)
        crumbs = ctk.CTkFrame(topbar, fg_color="transparent")
        crumbs.grid(row=0, column=0, sticky="w")
        self.crumb_root = ctk.CTkLabel(crumbs, text=_tr("Библиотека"), font=FONT_TINY,
                                       text_color=COLOR_TEXT_SEC)
        self.crumb_root.pack(side="left")
        ctk.CTkLabel(crumbs, text="/", font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC).pack(side="left", padx=6)
        self.crumb_cur = ctk.CTkLabel(crumbs, text=_tr("Новый текст"),
                                      font=(FONT_FAMILY, 12, "bold"),
                                      text_color=COLOR_TEXT_MAIN)
        self.crumb_cur.pack(side="left")

        # кнопка благодарности; исчезает после перехода к оплате
        self.donate_btn = None
        if not getattr(self, "donate_done", False):
            self.donate_btn = ctk.CTkButton(topbar, text=_tr("Благодарить"), width=104, height=26,
                                            corner_radius=R_PILL, font=FONT_SMALL,
                                            fg_color="transparent", hover_color=COLOR_SELECT,
                                            border_width=1, border_color=COLOR_BORDER,
                                            text_color=COLOR_ACCENT,
                                            command=self._open_donate_dialog)
            self.donate_btn.grid(row=0, column=4, sticky="e", padx=(10, 0))

        self.status_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        self.status_frame.grid(row=0, column=1, sticky="e", padx=(18, 10))
        # статус — «пилюлей» (макет 2.1): подложка меняет цвет по состоянию
        self.status_pill = ctk.CTkFrame(self.status_frame, fg_color=COLOR_GREEN_SOFT,
                                        corner_radius=R_PILL)
        self.status_pill.pack(side="right")
        self.status_label_main = ctk.CTkLabel(self.status_pill, text=_tr("Готово"),
                                              font=FONT_SMALL,
                                              text_color=COLOR_TEXT_SEC, anchor="e",
                                              justify="right")
        self.status_label_main.pack(side="right", padx=10, pady=3)

        # кнопки языка — узкие, чтобы не растягивали шапку
        # язык — компактный выпадающий список: в шапке видно только текущий язык,
        # остальные выбираются из списка (просьба Ярослава 13.11.26)
        self.lang_toggle = ctk.CTkOptionMenu(topbar, values=["RU", "EN"], width=62,
                                             height=28, corner_radius=8,
                                             font=(FONT_FAMILY, 12, "bold"),
                                             fg_color=COLOR_CARD2,
                                             button_color=COLOR_FILL_SOFT,
                                             button_hover_color=COLOR_SELECT,
                                             text_color=COLOR_TEXT_MAIN,
                                             dropdown_fg_color=COLOR_CARD2,
                                             dropdown_text_color=COLOR_TEXT_MAIN,
                                             dropdown_hover_color=COLOR_SELECT,
                                             command=self._set_lang)
        self.lang_toggle.set("EN" if UI_LANG == "en" else "RU")   # как в прошлый раз
        self.lang_toggle.grid(row=0, column=2, sticky="e", padx=(0, 6))

        # тема — рядом с языком. СЕЙЧАС СКРЫТА (Ярослав, 13.11.26): показывается,
        # только если THEMES_ENABLED = True; иначе шапка остаётся как была.
        self.theme_toggle = None
        if THEMES_ENABLED:
            theme_vals = [_tr("Светлая"), _tr("Тёмная")]
            self.theme_toggle = ctk.CTkOptionMenu(topbar, values=theme_vals, width=112,
                                                  height=28, corner_radius=8,
                                                  font=(FONT_FAMILY, 12, "bold"),
                                                  fg_color=COLOR_CARD2,
                                                  button_color=COLOR_FILL_SOFT,
                                                  button_hover_color=COLOR_SELECT,
                                                  text_color=COLOR_TEXT_MAIN,
                                                  dropdown_fg_color=COLOR_CARD2,
                                                  dropdown_text_color=COLOR_TEXT_MAIN,
                                                  dropdown_hover_color=COLOR_SELECT,
                                                  command=self._set_theme)
            self.theme_toggle.set(theme_vals[1] if getattr(self, "theme", "light") == "dark"
                                  else theme_vals[0])
            self.theme_toggle.grid(row=0, column=3, sticky="e", padx=(0, 6))

        # Шестерёнки рядом с переключателем языка БОЛЬШЕ НЕТ (просьба Ярослава
        # 17.11.26: «значок настройки рядом с переключателем языков убери вообще —
        # он у нас есть в другом месте»). Настройки открываются из рейки
        # (rail_settings → _open_settings). Атрибут оставлен None на случай
        # внешних обращений.
        self.btn_settings = None

        # выход из режима фокуса: рейки и панелей там нет, поэтому кнопка живёт
        # в шапке и появляется только в фокусе (просьба Ярослава 16.11.26)
        self.btn_focus_exit = ctk.CTkButton(topbar, text="⤢  " + _tr("Полный вид"),
                                            width=112, height=26, corner_radius=R_PILL,
                                            font=FONT_SMALL, fg_color=COLOR_FILL_SOFT,
                                            hover_color=COLOR_SELECT,
                                            text_color=COLOR_TEXT_MAIN, border_width=1,
                                            border_color=COLOR_BORDER,
                                            command=lambda: self._toggle_focus(False))
        self.btn_focus_exit.grid(row=0, column=6, sticky="e", padx=(6, 0))
        self.btn_focus_exit.grid_remove()
        self._tip(self.btn_focus_exit, _tr("Выйти из фокуса") + " · Esc")

        # ---------------- инспектор (левая панель) ----------------
        # Одна плоская панель с прокруткой: разделы разделены «волосяными» линиями,
        # без карточек с рамками и глянцем (макет 2.1).
        self.sidebar = ctk.CTkScrollableFrame(self, width=348, fg_color=COLOR_INSPECTOR,
                                              corner_radius=R_PANEL, border_width=1,
                                              border_color=COLOR_BORDER,
                                              scrollbar_button_color=COLOR_BORDER,
                                              scrollbar_button_hover_color=COLOR_TEXT_SEC)
        self.sidebar.grid(row=0, column=1, sticky="nsew", padx=(10, 8), pady=10)

        def make_card(title):
            sec = ctk.CTkFrame(self.sidebar, width=1, fg_color="transparent")
            sec.pack(fill="x", padx=12, pady=(0, 0))
            head = ctk.CTkFrame(sec, width=1, fg_color="transparent")
            head.pack(fill="x", pady=(3, 2))
            ctk.CTkLabel(head, text=_tr(title), font=FONT_SECTION,
                         text_color=COLOR_TEXT_SEC).pack(side="left")
            ctk.CTkFrame(sec, width=1, fg_color=COLOR_HAIR, height=1).pack(fill="x", pady=(0, 4))
            return sec

        # ----- Источник -----
        src = make_card("ИСТОЧНИК")

        url_row = ctk.CTkFrame(src, width=1, fg_color="transparent")
        url_row.pack(fill="x", padx=12, pady=(0, 7))
        url_row.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(url_row, placeholder_text=_tr("Ссылка на статью или видео"),
                                      font=FONT_NORMAL, height=32, corner_radius=3,
                                      fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                                      text_color=COLOR_TEXT_MAIN)
        self.url_entry.grid(row=0, column=0, sticky="ew")

        self.btn_paste = ctk.CTkButton(url_row, text="📋", width=34, height=32, corner_radius=3,
                                       font=FONT_SMALL, fg_color=COLOR_FILL_SOFT,
                                       hover_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                                       command=self.paste_url)
        self.btn_paste.grid(row=0, column=1, padx=(6, 0))

        try:
            # add="+" обязателен: без него перетирается обработчик customtkinter,
            # который убирает placeholder «Ссылка на статью или видео» при фокусе
            self.url_entry._entry.bind("<FocusIn>", self._url_select_all, add="+")
            self.url_entry._entry.bind("<Button-1>", self._url_select_all, add="+")
            self._bind_ctrl_v(self.url_entry._entry, self._url_paste)
            self._attach_text_menu(self.url_entry._entry)
            self._bind_clipboard_keys(self.url_entry._entry)
        except Exception as e:
            print(f"⚠️ Привязки url: {e}")

        preset_row = ctk.CTkFrame(src, width=1, fg_color="transparent")
        preset_row.pack(fill="x", padx=12, pady=(0, 7))
        preset_row.grid_columnconfigure(0, weight=1)

        preset_head = ctk.CTkFrame(preset_row, width=1, fg_color="transparent")
        preset_head.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(preset_head, text=_tr("Сжатие"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC).pack(side="left")
        ctk.CTkButton(preset_head, text="＋", width=26, height=22, corner_radius=6,
                      font=FONT_NORMAL, fg_color="transparent", hover_color=COLOR_SELECT,
                      text_color=COLOR_TEXT_MAIN, border_width=1, border_color=COLOR_BORDER,
                      command=self.edit_selected_preset).pack(side="right")

        self.preset_menu = ctk.CTkOptionMenu(preset_row, values=self.preset_values(),
                                             command=self.on_preset_select,
                                             font=FONT_SMALL, height=30, corner_radius=8,
                                             fg_color=COLOR_CARD2, button_color=COLOR_FILL_SOFT,
                                             button_hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                             dropdown_fg_color=COLOR_CARD2, dropdown_text_color=COLOR_TEXT_MAIN,
                                             dropdown_hover_color=COLOR_SELECT)
        self.preset_menu.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        self.instruction_entry = ctk.CTkTextbox(src, height=74, corner_radius=3, font=FONT_SMALL, wrap="word",
                                                fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER,
                                                text_color=COLOR_TEXT_MAIN)
        self.instruction_entry.pack(fill="x", padx=12, pady=(0, 6))
        # текст промпта переводит _translate_instruction, а не общий обход _apply_lang
        # (иначе обход подменял в нём отдельные слова вроде «Скорость» или «Готово»)
        self.instruction_entry._no_auto_tr = True
        self._style_text_selection(self.instruction_entry)
        self.instruction_entry._textbox.bind("<FocusIn>", lambda e: self.instruction_entry.configure(height=150), add="+")
        self.instruction_entry._textbox.bind("<FocusOut>", lambda e: self.instruction_entry.configure(height=74), add="+")
        self._bind_ctrl_v(self.instruction_entry._textbox,
                          lambda e: self._paste_widget(self.instruction_entry, e))
        self._bind_clipboard_keys(self.instruction_entry._textbox)
        self._dnd_attach(self.instruction_entry)
        self._attach_text_menu(self.instruction_entry._textbox,
                               on_insert=lambda t: self.instruction_entry.insert("insert", t))

        run_row = ctk.CTkFrame(src, width=1, fg_color="transparent")
        run_row.pack(fill="x", padx=12, pady=(0, 4))
        run_row.grid_columnconfigure(0, weight=1)

        self.btn_process = ctk.CTkButton(run_row, text="Запустить анализ", command=self.start_full_process,
                                         height=34, corner_radius=3, font=(FONT_FAMILY, 12, "bold"),
                                         fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                                         text_color=COLOR_ON_ACCENT)
        self.btn_process.grid(row=0, column=0, sticky="ew")

        self.btn_cancel = ctk.CTkButton(run_row, text="Остановить", width=104, height=34, corner_radius=3,
                                        font=(FONT_FAMILY, 12), fg_color=COLOR_FILL_SOFT,
                                        hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                        border_width=1, border_color=COLOR_BORDER,
                                        command=self.cancel_processes)
        self.btn_cancel.grid(row=0, column=1, padx=(6, 0))

        self.auto_play_cb = ctk.CTkSwitch(src, text="Озвучивать сразу после анализа", variable=self.auto_play_var,
                                          font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                                          progress_color=COLOR_BRAND, fg_color=COLOR_SWITCH_OFF,
                                          button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                                          command=self.save_settings)
        self.auto_play_cb.pack(fill="x", padx=12, pady=(0, 0))

        # Разметка эмоциями нужна только движку Vox (образцы эмоций живут в его голосе),
        # поэтому на Piper переключатель гаснет — см. _sync_emo_auto().
        self.emo_auto_cb = ctk.CTkSwitch(src, text="Добавить эмоции", variable=self.emo_auto_var,
                                         font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                                         progress_color="#F2C94C", fg_color=COLOR_SWITCH_OFF,
                                         button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                                         command=self._on_emo_auto_toggle)
        self.emo_auto_cb.pack(fill="x", padx=12, pady=(0, 0))

        # ----- Модель ИИ -----
        ai = make_card("МОДЕЛЬ ИИ")

        llm_row = ctk.CTkFrame(ai, width=1, fg_color="transparent")
        llm_row.pack(fill="x", padx=12, pady=(0, 3))
        llm_row.grid_columnconfigure(0, weight=1)

        # как верхний список «Сжатие»: тот же CTkOptionMenu и те же цвета
        self.llm_combo = ctk.CTkOptionMenu(llm_row, values=[], font=FONT_SMALL, height=30,
                                           corner_radius=3, command=self.on_llm_change,
                                           fg_color=COLOR_CARD2, button_color=COLOR_FILL_SOFT,
                                           button_hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                           dropdown_fg_color=COLOR_CARD2, dropdown_text_color=COLOR_TEXT_MAIN,
                                           dropdown_hover_color=COLOR_SELECT)
        self.llm_combo.grid(row=0, column=0, sticky="ew")

        self.btn_llm_browse = ctk.CTkButton(llm_row, text="…", width=26, height=30,
                                            corner_radius=8, font=FONT_NORMAL,
                                            fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                            text_color=COLOR_TEXT_MAIN,
                                            command=self.pick_llm_file)
        self.btn_llm_browse.grid(row=0, column=2, padx=(6, 0))

        # ⬇ «скачать модель» из строки выбора УБРАНА (просьба Ярослава 13.11.26):
        # она стояла между выбором модели и «Другая модель» и мешала. Скачивание
        # осталось в диалоге «Модель ИИ» (_offer_model_download) — не возвращать.

        # Раскладка блока (рисунок Ярослава 17.11.26): слева в одну строку
        # «Процессор [тумблер] Видеокарта»; справа на той же строке —
        # «Чанки [тумблер]»; вторым рядом справа — «по главам ✓ [поле числа]».
        # Поле числа одно: при включённых главах показывает число глав.
        mode_row = ctk.CTkFrame(ai, width=1, fg_color="transparent")
        mode_row.pack(fill="x", padx=12, pady=(2, 3))
        mode_row.grid_columnconfigure(1, weight=1)

        gpu_row = ctk.CTkFrame(mode_row, width=1, fg_color="transparent")
        gpu_row.grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.lbl_mode_cpu = ctk.CTkLabel(gpu_row, text="Процессор", font=FONT_SMALL,
                                         text_color=COLOR_TEXT_MAIN, anchor="w")
        self.lbl_mode_cpu.pack(side="left")

        self.llm_gpu_cb = ctk.CTkSwitch(gpu_row, text="", variable=self.llm_gpu_var, width=36,
                                        progress_color=COLOR_BRAND, fg_color=COLOR_SWITCH_OFF,
                                        button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                                        command=self._on_gpu_toggle)
        self.llm_gpu_cb.pack(side="left", padx=(6, 6))

        self.lbl_mode_gpu = ctk.CTkLabel(gpu_row, text="Видеокарта", font=FONT_SMALL,
                                         text_color=COLOR_TEXT_SEC, anchor="w")
        self.lbl_mode_gpu.pack(side="left")

        chunk_box = ctk.CTkFrame(mode_row, width=1, fg_color="transparent")
        chunk_box.grid(row=0, column=1, sticky="e")
        self.lbl_chunks = ctk.CTkLabel(chunk_box, text="Чанки", font=FONT_SMALL,
                                       text_color=COLOR_TEXT_SEC, anchor="e")
        self.lbl_chunks.pack(side="left")
        self.chunk_cb = ctk.CTkSwitch(chunk_box, text="", variable=self.chunk_var, width=36,
                                      progress_color=COLOR_BRAND, fg_color=COLOR_SWITCH_OFF,
                                      button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                                      command=self._on_chunks_toggle)
        self.chunk_cb.pack(side="left", padx=(5, 0))

        chap_box = ctk.CTkFrame(mode_row, width=1, fg_color="transparent")
        chap_box.grid(row=1, column=1, sticky="e", pady=(3, 0))
        self.lbl_chapters = ctk.CTkLabel(chap_box, text="по главам", font=FONT_SMALL,
                                         text_color=COLOR_TEXT_SEC, anchor="e")
        self.lbl_chapters.pack(side="left")
        self.chapters_cb = ctk.CTkCheckBox(chap_box, text="", variable=self.chapters_var,
                                           width=22, checkbox_width=18, checkbox_height=18,
                                           corner_radius=3, border_width=1,
                                           border_color=COLOR_BORDER, fg_color=COLOR_BRAND,
                                           hover_color=COLOR_BRAND_HOVER,
                                           checkmark_color=COLOR_ON_ACCENT, font=FONT_TINY,
                                           command=self._on_chapters_toggle)
        self.chapters_cb.pack(side="left", padx=(6, 0))
        # поле числа — рядом с «по главам» (одно: чанков или глав)
        self.chunk_entry = ctk.CTkEntry(chap_box, textvariable=self.chunk_count_var,
                                        width=40, height=26, corner_radius=3,
                                        fg_color=COLOR_CARD2, border_color=COLOR_BORDER,
                                        text_color=COLOR_TEXT_MAIN, font=FONT_TINY,
                                        justify="center")
        self.chunk_entry.pack(side="left", padx=(4, 0))
        self.chunk_entry.bind("<KeyRelease>", self._on_chunk_key)
        self.chunk_entry.bind("<FocusOut>", self._commit_chunk_count)
        self.chunk_entry.bind("<Return>", self._commit_chunk_count)

        # строка с токенами/знаками/VRAM переехала сюда же: слева она, галочка
        # «по главам» справа — отдельной строкой вислового текста больше нет
        # (просьба Ярослава 10.11.26)
        self.llm_limit_label = ctk.CTkLabel(ai, text="…", font=FONT_TINY,
                                            text_color=COLOR_TEXT_SEC, anchor="w",
                                            justify="left", wraplength=300)
        self.llm_limit_label.pack(fill="x", padx=12, pady=(0, 4))
        self._sync_chunk_menu()

        ctx_row = ctk.CTkFrame(ai, width=1, fg_color="transparent")
        ctx_row.pack(fill="x", padx=12, pady=(0, 2))
        ctx_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(ctx_row, text="Контекст", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC).grid(row=0, column=0, sticky="w")

        self.ctx_entry = ctk.CTkEntry(ctx_row, font=FONT_TINY, width=78, justify="right", height=26,
                                      corner_radius=3, fg_color=COLOR_CARD2, border_width=1,
                                      border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN)
        self.ctx_entry.grid(row=0, column=2, sticky="e")
        self.ctx_entry.bind("<Return>", lambda e: self._apply_ctx_exact())
        self.ctx_entry.bind("<FocusOut>", lambda e: self._apply_ctx_exact())
        self._attach_text_menu(self.ctx_entry._entry)

        self.ctx_slider = ctk.CTkSlider(ctx_row, from_=MIN_CTX, to=8192, number_of_steps=8192 - MIN_CTX,
                                        command=self._on_ctx_slider, height=16, width=110,
                                        progress_color=COLOR_BRAND, button_color=COLOR_BRAND,
                                        button_hover_color=COLOR_BRAND_HOVER, fg_color=COLOR_BORDER)
        self.ctx_slider.grid(row=0, column=1, sticky="ew", padx=7)

        # ----- Озвучка -----
        tts = make_card("ОЗВУЧКА")

        self.engine_menu = SegmentToggle(tts, values=self.ENGINE_VALUES,
                                         labels=["Piper", "Vox", "Qwen"],
                                         command=self.on_engine_change, height=30, btn_width=86)
        self.engine_menu.pack(fill="x", padx=12, pady=(0, 3))

        # Пояснение к выбранному движку (для Vox — требование к видеопамяти)
        self.engine_hint = ctk.CTkLabel(tts, text="", font=FONT_SMALL, text_color=COLOR_TEXT_MAIN,
                                        anchor="w", justify="left", wraplength=272)
        self.engine_hint.pack(fill="x", padx=12, pady=(0, 4))

        # дополнение Vox не стоит — рядом с движком кнопка, чтобы можно было поставить вручную
        self.btn_vox_install = ctk.CTkButton(
            tts, text="⬇ " + _tr("Установить дополнение Vox"), font=FONT_SMALL, height=28,
            corner_radius=3, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
            text_color=COLOR_TEXT_MAIN, command=self._offer_vox)
        if not self._vox_installed():
            self.btn_vox_install.pack(fill="x", padx=12, pady=(0, 5))

        voice_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        voice_row.pack(fill="x", padx=12, pady=(0, 5))
        voice_row.grid_columnconfigure(0, weight=1)
        self._tts_voice_row = voice_row

        # ----- Vox: поле голоса + вылетающая палитра (Ярослав, 11.11.26) -----
        # Дропдаун не прокручивается и с ростом списка уезжает за экран. Вместо
        # него поле с текущим голосом открывает палитру: чипы-номера по 15 в ряду,
        # когда ряд заполнен — строится следующий; без прокрутки. Под полем —
        # строка «имя — описание» выбранного голоса, как у Qwen.
        self.vox_field_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        self.vox_voice_btn = ctk.CTkButton(
            self.vox_field_row, text="", height=30, corner_radius=3, font=FONT_SMALL,
            anchor="w", fg_color=COLOR_CARD2, hover_color=COLOR_SELECT,
            text_color=COLOR_TEXT_MAIN, command=self._open_vox_voice_palette)
        self.vox_voice_btn.pack(fill="x")
        self.vox_voice_desc = ctk.CTkEntry(
            self.vox_field_row, font=FONT_TINY, height=24, corner_radius=3,
            fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
            text_color=COLOR_TEXT_SEC, state="readonly",
            placeholder_text=_tr("выбери голос или запиши новый"))
        self.vox_voice_desc.pack(fill="x", pady=(4, 0))

        # ----- Qwen3-TTS: инструменты движка (видны только когда выбран Qwen) -----
        self.qwen_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        self.qwen_row.grid_columnconfigure(0, weight=1)
        self.qwen_row.grid_columnconfigure(1, weight=1)
        self.btn_qwen_design = ctk.CTkButton(
            self.qwen_row, text=_tr("✨ Дизайн голоса"), height=28, corner_radius=3,
            font=FONT_SMALL, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
            text_color=COLOR_TEXT_MAIN, command=self._qwen_design_dialog)
        self.btn_qwen_design.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 3))
        self.btn_qwen_design.bind("<Button-3>", self._qwen_size_menu)
        self.btn_qwen_cfg = ctk.CTkButton(
            self.qwen_row, text=_tr("⚙ Настройки Qwen"), height=28, corner_radius=3,
            font=FONT_SMALL, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
            text_color=COLOR_TEXT_MAIN, command=self._qwen_settings_dialog)
        self.btn_qwen_cfg.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.btn_qwen_cfg.bind("<Button-3>", self._qwen_size_menu)
        self.btn_qwen_cfg.bind("<Button-3>", self._qwen_size_menu)
        # ----- Vox: вкладка движка (видна только когда выбран Vox) — выбор варианта -----
        # «✨ Дизайн голоса» у Vox — на том же месте, что и у Qwen: слева в ряду
        # инструментов движка (просьба Ярослава, 10.11.26)
        self.vox_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        self.vox_row.grid_columnconfigure(0, weight=1)
        self.vox_row.grid_columnconfigure(1, weight=1)
        self.btn_vox_design = ctk.CTkButton(
            self.vox_row, text=_tr("✨ Дизайн голоса"), height=28, corner_radius=3,
            font=FONT_SMALL, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
            text_color=COLOR_TEXT_MAIN, command=self._vox_design_dialog)
        self.btn_vox_cfg = ctk.CTkButton(
            self.vox_row, text=_tr("⚙ Настройки Vox"), height=28, corner_radius=3,
            font=FONT_SMALL, fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
            text_color=COLOR_TEXT_MAIN, command=self._vox_settings_dialog)
        # в ряд кнопки ставит _show_vox_tools (grid + grid_remove, как у Qwen-ряда)
        self.qwen_instruct_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        self.qwen_instruct_row.grid_columnconfigure(1, weight=1)
        self.qwen_instruct = ctk.CTkEntry(
            self.qwen_instruct_row, font=FONT_TINY, height=26, corner_radius=3,
            fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
            text_color=COLOR_TEXT_SEC, state="readonly",
            placeholder_text=_tr("характер задаётся в «✨ Дизайн голоса»"))
        self.qwen_instruct.grid(row=0, column=1, sticky="ew")
        self.qwen_seed_var = ctk.StringVar(value="0")
        self.qwen_fixed_var = ctk.BooleanVar(value=False)

        # как верхний список «Сжатие»: тот же CTkOptionMenu и те же цвета;
        # класс _VoiceOptionMenu показывает «EN-Ryan-high», внутри хранит имя файла
        self.tts_combo = _VoiceOptionMenu(voice_row, values=[], font=FONT_SMALL, height=30,
                                           corner_radius=3, command=self.on_tts_change,
                                           fg_color=COLOR_CARD2, button_color=COLOR_FILL_SOFT,
                                           button_hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                           dropdown_fg_color=COLOR_CARD2, dropdown_text_color=COLOR_TEXT_MAIN,
                                           dropdown_hover_color=COLOR_SELECT)
        self.tts_combo.grid(row=0, column=0, sticky="ew")

        self.rate_row = ctk.CTkFrame(tts, width=1, fg_color="transparent")
        self.rate_row.pack(fill="x", padx=12, pady=(0, 6))
        self.rate_row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(self.rate_row, text="Скорость", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC).grid(row=0, column=0, sticky="w")
        self.rate_slider = ctk.CTkSlider(self.rate_row, from_=0.5, to=1.5, number_of_steps=10,
                                         command=self._on_rate_slider, height=16, width=120,
                                         progress_color=COLOR_BRAND, button_color=COLOR_BRAND,
                                         button_hover_color=COLOR_BRAND_HOVER, fg_color=COLOR_BORDER)
        self.rate_slider.grid(row=0, column=1, sticky="ew", padx=7)
        self.rate_slider.set(1.0)
        _no_wheel_slider(self.rate_slider)   # колесо мыши не меняет скорость (просьба 09.12.26)
        self.rate_label = ctk.CTkLabel(self.rate_row, text="×1.0", font=(FONT_FAMILY, 10, "bold"),
                                       text_color=COLOR_TEXT_MAIN, width=36, anchor="e")
        self.rate_label.grid(row=0, column=2, sticky="e")

        # «Образец голоса» — отдельная большая кнопка во всю ширину
        self.btn_add_voice = ctk.CTkButton(tts, text="🎙  Образец голоса", height=30,
                                           corner_radius=3, font=FONT_SMALL,
                                           fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                                           text_color=COLOR_TEXT_MAIN,
                                           border_width=1, border_color=COLOR_BORDER,
                                           command=lambda: self.add_custom_voice())
        self.btn_add_voice.pack(fill="x", padx=12, pady=(0, 6), before=self.rate_row)
        self.btn_add_voice.pack_forget()  # показываем только для кастомных голосов

        # загрузить СВОЙ файл голоса Piper — та же кнопка-слот, что «Образец голоса» у Vox
        self.btn_import_piper = ctk.CTkButton(tts, text=_tr("📂  Свой голос Piper…"), height=30,
                                              corner_radius=3, font=FONT_SMALL,
                                              fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                                              text_color=COLOR_TEXT_MAIN,
                                              border_width=1, border_color=COLOR_BORDER,
                                              command=lambda: self._import_piper_voice(None, None))
        self.btn_import_piper.pack(fill="x", padx=12, pady=(0, 10), before=self.rate_row)
        self.btn_import_piper.pack_forget()  # показываем только для Piper

        # ---- карточка памяти: последней в левом столбце, под «ОЗВУЧКОЙ» (макет Ярослава) ----
        self.mem_panel = self._build_mem_panel(self.sidebar)

        # вторая «страница» той же левой панели — список голосов движка (16.11.26)
        self._build_voices_panel()
        self._build_models_panel()

        # ---------------- документ ----------------
        # Строка «Длина · голос · счётчик» (макет 2.1): пресеты сжатия под рукой,
        # справа — живой счётчик слов и оценка длительности озвучки.
        docbar = ctk.CTkFrame(self.main_area, fg_color="transparent")
        docbar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=18, pady=(12, 0))
        docbar.grid_columnconfigure(5, weight=1)
        ctk.CTkLabel(docbar, text=_tr("Длина"), font=FONT_SECTION,
                     text_color=COLOR_TEXT_SEC).grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.len_seg = SegmentToggle(docbar, values=["10%", "30%", "50%", "100%"],
                                     command=self._on_len_segment, height=26, btn_width=44)
        self.len_seg.grid(row=0, column=1, sticky="w")
        self.btn_len_custom = ctk.CTkButton(docbar, text=_tr("Своя"), width=56, height=26,
                                            corner_radius=R_PILL, font=FONT_TINY,
                                            fg_color="transparent", hover_color=COLOR_SELECT,
                                            border_width=1, border_color=COLOR_BORDER,
                                            text_color=COLOR_TEXT_SEC,
                                            command=self.edit_selected_preset)
        self.btn_len_custom.grid(row=0, column=2, padx=(6, 10))

        self.doc_voice_chip = ctk.CTkButton(docbar, text="", height=26, corner_radius=R_PILL,
                                            font=FONT_TINY, fg_color=COLOR_CARD,
                                            hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN,
                                            border_width=1, border_color=COLOR_BORDER,
                                            width=118, command=self._docbar_voice_click)
        self.doc_voice_chip.grid(row=0, column=3, sticky="w")

        self.doc_words_label = ctk.CTkLabel(docbar, text="", font=FONT_TINY,
                                            text_color=COLOR_TEXT_SEC)
        self.doc_words_label.grid(row=0, column=5, sticky="e", padx=(10, 2))

        header = ctk.CTkFrame(self.main_area, fg_color="transparent")
        header.grid(row=2, column=0, columnspan=2, sticky="ew", padx=18, pady=(10, 6))
        header.grid_columnconfigure(2, weight=1)

        ctk.CTkLabel(header, text="", font=(FONT_FAMILY, 10, "bold"),
                     text_color=COLOR_TEXT_SEC).grid(row=0, column=0, sticky="w", padx=(0, 0))

        self.char_count_label = ctk.CTkLabel(header, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC)
        self.char_count_label.grid(row=0, column=1, padx=(10, 0), sticky="w")

        # порядок в шапке (Ярослав, 14.11.26): «📖 Книга по голосам» — слева от
        # «Ударение», своим цветом (тёмная зелень). Кнопка «Вставить» убрана.
        self.btn_book = ctk.CTkButton(header, text=_tr("📖  Книга по голосам"),
                                      command=self._book_toggle,
                                      width=146, height=26, corner_radius=R_PILL, font=FONT_SMALL,
                                      fg_color="transparent", hover_color=COLOR_SELECT,
                                      border_width=1, border_color=COLOR_BOOK,
                                      text_color=COLOR_BOOK)
        self.btn_book.grid(row=0, column=2, sticky="e", padx=(6, 0))

        # 🎭 быстрая разметка эмоций: как анализ «Без изменений» с «Добавить эмоции»
        self.btn_book_emo = ctk.CTkButton(header, text=_tr("🎭  Эмоции"),
                                          command=self._emo_quick,
                                          width=104, height=26, corner_radius=3, font=FONT_SMALL,
                                          fg_color="transparent", hover_color=COLOR_SELECT,
                                          text_color=COLOR_BRAND, border_width=1,
                                          border_color=COLOR_BRAND)
        self.btn_book_emo.grid(row=0, column=3, padx=(6, 0))

        self.btn_stress = ctk.CTkButton(header, text=_tr("Ударение"), command=self._open_stress_dialog,
                                        width=84, height=26, corner_radius=3, font=FONT_SMALL,
                                        fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                        text_color=COLOR_TEXT_MAIN)
        self.btn_stress.grid(row=0, column=4, padx=(6, 0))

        self.btn_file = ctk.CTkButton(header, text="Файл", command=self.insert_file,
                                      width=62, height=26, corner_radius=3, font=FONT_SMALL,
                                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                      text_color=COLOR_TEXT_MAIN)
        self.btn_file.grid(row=0, column=5, padx=(6, 0))

        self.btn_clear = ctk.CTkButton(header, text="Очистить", command=self._clear_box,
                                       width=74, height=26, corner_radius=3, font=FONT_SMALL,
                                       fg_color="transparent", hover_color=COLOR_FILL_SOFT,
                                       text_color=COLOR_TEXT_SEC)
        self.btn_clear.grid(row=0, column=6, padx=(6, 0))

        # ---------------- панель «Книга по голосам» (левая колонка текста) ----------------
        # Видна только в режиме книги: список персонажей, у каждого свой голос.
        self.book_panel = ctk.CTkFrame(self.main_area, fg_color=COLOR_CARD, corner_radius=R_CARD,
                                       border_width=1, border_color=COLOR_BORDER, width=232)
        self.book_panel.grid(row=3, column=0, sticky="nsw", padx=(18, 6), pady=(0, 4))
        self.book_panel.grid_propagate(False)   # длинное имя персонажа не должно её раздувать
        self.book_panel.grid_remove()

        self.book_title_lbl = ctk.CTkLabel(self.book_panel, text=_tr("Голоса персонажей"),
                                           font=(FONT_FAMILY, 11, "bold"), text_color=COLOR_HEAD,
                                           anchor="w")
        self.book_title_lbl.pack(fill="x", padx=10, pady=(10, 0))
        self.book_hint = ctk.CTkLabel(self.book_panel, text="", font=FONT_TINY,
                                      text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                                      wraplength=200)
        self.book_hint.pack(fill="x", padx=10, pady=(0, 6))

        # голос по умолчанию: смена переносит голос на всех, у кого стоял прежний.
        # Геометрия ровно как у строк персонажей ниже: то же поле, та же линия справа.
        book_def = ctk.CTkFrame(self.book_panel, fg_color="transparent")
        book_def.pack(fill="x", padx=6, pady=(0, 6))
        book_def.grid_columnconfigure(0, weight=1)
        self.book_def_lbl = ctk.CTkLabel(book_def, text=_tr("По умолчанию"), font=FONT_TINY,
                                         text_color=COLOR_TEXT_SEC, anchor="w")
        self.book_def_lbl.grid(row=0, column=0, sticky="w", padx=(2, 4))
        self.book_def_menu = ctk.CTkOptionMenu(book_def, values=[""], width=104, height=24,
                                               font=FONT_TINY, corner_radius=3,
                                               fg_color=COLOR_CARD2, button_color=COLOR_FILL_SOFT,
                                               button_hover_color=COLOR_SELECT,
                                               text_color=COLOR_TEXT_MAIN,
                                               dropdown_fg_color=COLOR_CARD2,
                                               dropdown_text_color=COLOR_TEXT_MAIN,
                                               dropdown_hover_color=COLOR_SELECT,
                                               command=self._book_set_default)
        self.book_def_menu.grid(row=0, column=1, sticky="e")
        self.book_def_sep = ctk.CTkFrame(self.book_panel, fg_color=COLOR_BORDER, height=1)
        self.book_def_sep.pack(fill="x", padx=6, pady=(0, 6))

        self.book_rows = ctk.CTkScrollableFrame(self.book_panel, fg_color="transparent",
                                                scrollbar_button_color=COLOR_BORDER)
        self.book_rows.pack(fill="both", expand=True, padx=6, pady=(0, 4))
        self.book_rows.grid_columnconfigure(0, weight=1)

        book_foot = ctk.CTkFrame(self.book_panel, fg_color="transparent")
        book_foot.pack(fill="x", padx=10, pady=(0, 10))
        # одна кнопка вместо «↻ Разметить заново» + галочки «Нейросетью» (Ярослав, 13.11.26)
        self.btn_book_split = ctk.CTkButton(book_foot, text=_tr("✨ Разметить голоса нейросетью"), height=26,
                                            corner_radius=3, font=FONT_TINY,
                                            fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                                            text_color=COLOR_ON_ACCENT,
                                            command=lambda: self._book_apply_split(use_llm=True))
        self.btn_book_split.pack(fill="x", pady=(0, 4))
        self.btn_book_add = ctk.CTkButton(book_foot, text=_tr("➕ Добавить персонажа"), height=26,
                                          corner_radius=3, font=FONT_TINY,
                                          fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                                          text_color=COLOR_TEXT_MAIN, border_width=1,
                                          border_color=COLOR_BORDER,
                                          command=self._book_add_character)
        self.btn_book_add.pack(fill="x", pady=(6, 0))

        self.result_box = ctk.CTkTextbox(self.main_area, wrap="word", font=FONT_READ,
                                         corner_radius=0, fg_color=COLOR_DOC,
                                         text_color=COLOR_TEXT_MAIN,
                                         border_width=0)
        self.result_box.grid(row=3, column=1, sticky="nsew", padx=(6, 18), pady=(0, 4))
        self._style_text_selection(self.result_box)
        # поля и интерлиньяж «как в книге»: мера строки 62–68 знаков, воздух по краям
        try:
            self.result_box._textbox.configure(padx=54, pady=28, spacing1=3,
                                               spacing2=4, spacing3=9)
        except Exception:
            pass

        # -------- список фрагментов «Книги по голосам» (та же ячейка, вместо поля) --------
        self.book_view = ctk.CTkTextbox(self.main_area, wrap="word", font=(FONT_FAMILY, 12),
                                        corner_radius=0, fg_color=COLOR_DOC,
                                        text_color=COLOR_TEXT_MAIN,
                                        border_width=0)
        self.book_view.grid(row=3, column=1, sticky="nsew", padx=(6, 18), pady=(0, 4))
        self.book_view.grid_remove()
        try:
            _btb = self.book_view._textbox
            _btb.configure(tabs=(120,))
            _btb.bind("<Button-1>", self._book_on_click, add="+")
            # курсор-рука над ▶ озвученного фрагмента (15.11.26): у тегов Tk Text
            # опции cursor нет, поэтому ведём курсор по <Motion>
            _btb.bind("<Motion>", self._book_hover_cursor, add="+")
            _btb.bind("<Leave>", lambda e, t=_btb: t.configure(cursor="xterm"), add="+")
            _btb.bind("<Button-3>", self._book_on_menu, add="+")
            # Delete/Backspace по выделенным фрагментам — удалить их все (13.11.26)
            _btb.bind("<Delete>", self._book_delete_selected, add="+")
            _btb.bind("<BackSpace>", self._book_delete_selected, add="+")
        except Exception as _e:
            print(f"⚠️ Список фрагментов: {_e}")
        self._dnd_attach(self.result_box)      # брось документ сюда — он откроется

        try:
            tb = self.result_box._textbox
            self._bind_ctrl_v(tb, lambda e: self._paste_result(e))
            self._bind_clipboard_keys(tb)
            self._attach_text_menu(tb, on_insert=lambda t: self._insert_result(t),
                                   on_stress=self._open_stress_dialog)
            tb.bind("<<Modified>>", self._on_box_modified, add="+")
            tb.bind("<FocusIn>", self._on_box_focus, add="+")
        except Exception as e:
            print(f"⚠️ Привязки result: {e}")

        stats_row = ctk.CTkFrame(self.main_area, fg_color="transparent")
        stats_row.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 4))
        stats_row.grid_columnconfigure(0, weight=1)

        self.stats_label = ctk.CTkLabel(stats_row, text="", font=FONT_TINY,
                                        text_color=COLOR_TEXT_SEC, anchor="w")
        self.stats_label.grid(row=0, column=0, sticky="w")

        self.btn_restore = ctk.CTkButton(stats_row, text="↩ Исходный текст", command=self._restore_source,
                                         width=136, height=24, corner_radius=3, font=FONT_TINY,
                                         fg_color="transparent", hover_color=COLOR_FILL_SOFT,
                                         text_color=COLOR_ACCENT)
        self.btn_restore.grid(row=0, column=1, sticky="e")
        self.btn_restore.grid_remove()

        # ── плеер 2.1: «стеклянная» плашка внизу, круглая акцентная кнопка,
        #    название и голос над тонкой полосой прогресса ─────────────────────
        self.audio_control_frame = ctk.CTkFrame(self.main_area, height=78, corner_radius=14,
                                                fg_color=COLOR_PLAYER, border_width=1,
                                                border_color=COLOR_BORDER)
        self.audio_control_frame.grid(row=5, column=0, columnspan=2, sticky="ew", padx=18, pady=(0, 14))
        self.audio_control_frame.grid_columnconfigure(1, weight=1)

        self.btn_play = ctk.CTkButton(self.audio_control_frame, text="▶  " + _tr("Озвучить"),
                                      command=self.play_result,
                                      width=118, height=44, corner_radius=22,
                                      font=(FONT_FAMILY, 12, "bold"),
                                      fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                                      text_color=COLOR_ON_ACCENT)
        self.btn_play.grid(row=0, column=0, padx=(14, 12), pady=16)

        pcenter = ctk.CTkFrame(self.audio_control_frame, fg_color="transparent")
        pcenter.grid(row=0, column=1, sticky="ew", pady=(12, 12))
        pcenter.grid_columnconfigure(0, weight=1)
        self.player_title = ctk.CTkLabel(pcenter, text=_tr("Готов к озвучке"),
                                         font=(FONT_FAMILY, 11, "bold"),
                                         text_color=COLOR_TEXT_MAIN, anchor="w")
        self.player_title.grid(row=0, column=0, sticky="w")
        self.player_sub = ctk.CTkLabel(pcenter, text="", font=FONT_TINY,
                                       text_color=COLOR_TEXT_SEC, anchor="e")
        self.player_sub.grid(row=0, column=1, sticky="e", padx=(8, 0))
        self.progress_bar = ctk.CTkProgressBar(pcenter, height=4, corner_radius=2,
                                               progress_color=COLOR_BRAND, fg_color=COLOR_BORDER)
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(7, 0))
        self.progress_bar.set(0)

        pacts = ctk.CTkFrame(self.audio_control_frame, fg_color="transparent")
        pacts.grid(row=0, column=2, sticky="e", padx=(10, 12))
        self._make_pp_icons()
        self.btn_stop = ctk.CTkButton(pacts, text="", image=self._stop_icon,
                                      width=38, height=38, corner_radius=10,
                                      fg_color="transparent", hover_color=COLOR_SELECT,
                                      text_color=COLOR_TEXT_MAIN,
                                      command=self.stop_playback)
        self.btn_stop.pack(side="left", padx=2)
        # Play/Pause — комбинированный значок ⏯; когда играет — кнопка тёмная
        self.btn_pp = ctk.CTkButton(pacts, text="", image=self._pp_light,
                                    width=38, height=38, corner_radius=10,
                                    fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                    text_color=COLOR_TEXT_MAIN,
                                    command=self._toggle_play_pause)
        self.btn_pp.pack(side="left", padx=2)
        self.btn_save_audio = ctk.CTkButton(pacts, text="", image=self._save_icon,
                                            width=38, height=38, corner_radius=10,
                                            fg_color="transparent", hover_color=COLOR_SELECT,
                                            text_color=COLOR_TEXT_MAIN,
                                            command=self._save_last_audio)
        self.btn_save_audio.pack(side="left", padx=2)

        self._mem_tick()

        self.bind("<Control-Return>", lambda e: self.start_full_process())
        self.bind("<F5>", lambda e: self.play_result())
        # горячие клавиши 2.1 (макет): панели, поиск по библиотеке, выход из фокуса
        self.bind("<Control-b>", lambda e: (self._toggle_focus(), "break")[1])
        self.bind("<Control-B>", lambda e: (self._toggle_focus(), "break")[1])
        self.bind("<Control-k>", lambda e: (self._focus_lib_search(), "break")[1])
        self.bind("<Control-K>", lambda e: (self._focus_lib_search(), "break")[1])
        self.bind("<Escape>", lambda e: (self._toggle_focus(False), "break")[1]
                  if getattr(self, "_focus_on", False) else None)
        self.after(40, self._place_window)

    def _place_window(self):
        """Ставит окно по центру экрана и не даёт содержимому его раздуть."""
        try:
            self.update_idletasks()
            w, h = 1400, 880
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            # на маленьком экране окно не должно вылезать за края
            w = min(w, max(1100, sw - 60))
            h = min(h, max(680, sh - 90))
            x = max(10, (sw - w) // 2)
            y = max(10, (sh - h) // 3)
            self.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    def _clear_box(self):
        self._set_box_text("", generated=False)
        self._show_placeholder()
        if getattr(self, "book_mode", False):
            self.book_items = []
            self.book_source = ""
            self._book_render_view()
            self._book_refresh_panel([self.BOOK_AUTHOR])

    def _placeholder_text(self):
        """Заглушка пустого поля на языке интерфейса (переводим явно, без таблицы)."""
        return self.PLACEHOLDER_EN if UI_LANG == "en" else self.PLACEHOLDER

    def _show_placeholder(self):
        self._suppress_box_events = True
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", self._placeholder_text())
        try:
            self.result_box.configure(text_color=COLOR_TEXT_SEC)
        except Exception:
            pass
        self._suppress_box_events = False
        self._placeholder_active = True
        self._result_is_generated = False
        self.box_is_source = False
        try:
            self.result_box._textbox.edit_modified(False)
        except Exception:
            pass
        self._update_char_count()

    def _hide_placeholder(self):
        if not self._placeholder_active:
            return
        self._placeholder_active = False
        self._suppress_box_events = True
        self.result_box.delete("1.0", "end")
        self._suppress_box_events = False
        try:
            self.result_box.configure(text_color=COLOR_TEXT_MAIN)
        except Exception:
            pass

    def _on_box_focus(self, event=None):
        if self._placeholder_active:
            self._hide_placeholder()

    # Длинная ОДНА строка — главный тормоз поля результата: Tk раскладывает всю
    # логическую строку заново при каждом скролле/вводе. Замер 13.11.26 на книге
    # 220 тыс. зн.: одной строкой — 13 с на одно «колёсико» и 1,5 с на символ;
    # после нарезки на строки ≤1200 зн. — 0,01 с и 0,000 с. Нарезка только по
    # границам предложений (потом по запятой, потом по пробелу), поэтому смысл,
    # маркеры эмоций и озвучка не страдают (TTS режет текст по \s+ сам).
    LONG_LINE_LIMIT = 1200

    def _break_long_lines(self, text, limit=None):
        """Разбить слишком длинные строки на абзацы, короткие не трогать."""
        if not text:
            return text
        limit = limit or self.LONG_LINE_LIMIT
        lines = str(text).split("\n")
        if max(len(l) for l in lines) <= limit:
            return text
        out = []
        for line in lines:
            rest = line
            while len(rest) > limit:
                window = rest[:limit]
                cut = -1
                for pat in (r"(?<=[.!?…])\s", r"(?<=[,;:])\s", r"\s"):
                    best = -1
                    for m in re.finditer(pat, window):
                        best = m.start() + 1          # режем ПОСЛЕ знака/пробела
                    if best > limit * 0.5:
                        cut = best
                        break
                if cut <= 0:
                    cut = limit
                out.append(rest[:cut].rstrip())
                rest = rest[cut:].lstrip()
            out.append(rest)
        return "\n".join(out)

    def _style_doc_title(self):
        """Первая строка документа — засечный заголовок (тег; сам текст не меняется)."""
        try:
            tb = self.result_box._textbox
            tb.tag_configure("doctitle", font=(FONT_READ[0], 21, "bold"),
                             spacing1=4, spacing3=12,
                             foreground=_mode_color(COLOR_TEXT_MAIN))
            tb.tag_remove("doctitle", "1.0", "end")
            first = tb.get("1.0", "1.end").strip()
            rest = tb.get("2.0", "end-1c").strip()
            if not first or not rest or len(first) > 90:
                return
            if first[-1] in ".,;:!?":
                return
            tb.tag_add("doctitle", "1.0", "1.end")
        except Exception:
            pass

    def _set_box_text(self, text, generated=False):
        text = self._break_long_lines(text)
        self._suppress_box_events = True
        self._placeholder_active = False
        try:
            self.result_box.configure(text_color=COLOR_TEXT_MAIN)
        except Exception:
            pass
        self.result_box.delete("1.0", "end")
        if text:
            self.result_box.insert("1.0", text)
        self._suppress_box_events = False
        self._style_doc_title()
        self._result_is_generated = bool(generated and text)
        self.box_is_source = bool(text) and not generated
        try:
            self.result_box._textbox.edit_modified(False)
            self.result_box._textbox.mark_set("insert", "1.0")
            self.result_box._textbox.see("1.0")
        except Exception:
            pass
        self._update_char_count()
        self._update_docbar()
        self._refresh_chapters_count()   # «по главам»: показать число глав (13.11.26)
        try:
            if self._last_source and generated:
                self.btn_restore.grid()
            else:
                self.btn_restore.grid_remove()
        except Exception:
            pass
        # новый результат анализа — сразу в библиотеку (2.1)
        if generated and text:
            try:
                entry = self._lib_touch(text, source=getattr(self, "_last_source", "") or "")
                self.crumb_cur.configure(text=(entry or {}).get("title") or _tr("Новый текст"))
                self._update_docbar()      # подпись плеера — уже с новым заголовком
            except Exception as e:
                print(f"⚠️ библиотека: {e}")

    def _on_box_modified(self, event=None):
        try:
            tb = self.result_box._textbox
            if not tb.edit_modified():
                return
            tb.edit_modified(False)
        except Exception:
            pass
        if self._suppress_box_events:
            return
        if self._placeholder_active:
            self._hide_placeholder()
            self._update_char_count()
            return
        self._result_is_generated = False
        self.box_is_source = bool(self.result_box.get("1.0", "end-1c").strip())
        self._update_char_count()
        self._update_docbar()

    def _update_char_count(self):
        try:
            if self._placeholder_active:
                self.char_count_label.configure(text="")
                return
            n = len(self.result_box.get("1.0", "end-1c").strip())
            self.char_count_label.configure(
                text=_tr(f"{n:,} зн.".replace(",", " ")) if n else "")
        except Exception:
            pass

    # ================= КНИГА ПО ГОЛОСАМ (Ярослав, 14.11.26) =================
    # Справа — список фрагментов «номер · персонаж | фраза», слева — панель
    # персонажей с голосами. Голоса проставляются автоматически, любой можно
    # поправить вручную: голос персонажа — в панели, персонажа фрагмента — в меню.

    BOOK_AUTHOR = "Автор"
    BOOK_COLORS = ("#8a5a2b", "#3f6a5a", "#7a4a6a", "#5a6a2b", "#2b5a7a",
                   "#8a3b2b", "#4a5a8a", "#6a4a2b", "#2b6a6a", "#7a5a8a")

    # ---------- разбор книги на реплики (правила) ----------

    @staticmethod
    def _book_is_dialogue(p):
        """Абзац-реплика: начинается с тире (русская типографика диалога).

        Модель часто отдаёт обычный дефис вместо длинного тире — принимаем все три вида.
        """
        return bool(re.match(r"^[—–-]\s*", (p or "").lstrip()))

    def _book_author_context(self, paras, idx):
        """Соседние АВТОРСКИЕ абзацы — в них обычно стоит «сказал Иван»."""
        out = []
        if idx > 0 and not self._book_is_dialogue(paras[idx - 1]):
            out.append(paras[idx - 1])
        if idx + 1 < len(paras) and not self._book_is_dialogue(paras[idx + 1]):
            out.append(paras[idx + 1])
        return out

    @staticmethod
    def _book_gender_of_verb(verb):
        """Форма глагола речи выдаёт пол: «сказала» — ж., «сказал» — м."""
        v = (verb or "").lower()
        if v.endswith("ли"):
            return ""
        return "f" if v.endswith(("а", "я")) else "m"

    def _book_attribution_in(self, text):
        """(слово, пол) — ближайшее к глаголу речи имя/местоимение в куске текста."""
        # «сказал дядя Нанди» — сначала ищем титул + имя, иначе имя теряется
        for m in BOOK_AFTER_TITLE_RE.finditer(text or ""):
            name = f"{m.group(2).lower().capitalize()} {m.group(3)}"
            if self._book_is_not_name(name):
                continue
            return name, self._book_gender_of_verb(m.group(1))
        for m in BOOK_AFTER_RE.finditer(text or ""):
            if self._book_is_not_name(m.group(2)):
                continue
            return m.group(2), self._book_gender_of_verb(m.group(1))
        for m in BOOK_BEFORE_RE.finditer(text or ""):
            if self._book_is_not_name(m.group(1)):
                continue
            return m.group(1), self._book_gender_of_verb(m.group(2))
        m = BOOK_EPITHET_RE.search(text or "")
        if m:
            for stem, name in BOOK_EPITHETS.items():
                if m.group(1).lower().startswith(stem):
                    return name, self._book_guess_gender(name)
        return None, ""

    def _book_collect_names(self, text):
        """{имя: сколько раз названо}, {имя: пол}, {прочие имена: сколько}.

        Основной круг — имена рядом с глаголами речи (именительный падеж).
        Запасной — прочие имена собственные внутри предложений: они нужны, чтобы
        понять, кого заменяет «он/она» в начале главы («смотрел на Марью»).
        """
        names, gender = {}, {}
        for m in BOOK_AFTER_TITLE_RE.finditer(text or ""):
            w = f"{m.group(2).lower().capitalize()} {m.group(3)}"
            if self._book_is_not_name(w):
                continue
            names[w] = names.get(w, 0) + 1
            gender.setdefault(w, self._book_gender_of_verb(m.group(1)))
        for m in BOOK_AFTER_RE.finditer(text or ""):
            w = m.group(2)
            if w.lower() in ("он", "она", "они") or w in BOOK_STOP:
                continue
            if self._book_is_not_name(w):       # пользователь сказал: это не персонаж
                continue
            names[w] = names.get(w, 0) + 1
            gender.setdefault(w, self._book_gender_of_verb(m.group(1)))
        for m in BOOK_BEFORE_RE.finditer(text or ""):
            w = m.group(1)
            if w in BOOK_STOP or self._book_is_not_name(w):
                continue
            names[w] = names.get(w, 0) + 1
            gender.setdefault(w, self._book_gender_of_verb(m.group(2)))
        # «Нанди» из «дядя Нанди» — не отдельный персонаж
        titled = {m.group(2) for m in BOOK_TITLE_NAME_RE.finditer(text or "")}
        extra = {}
        for sent in re.split(r"(?<=[.!?…])\s+|\n+", text or ""):
            words = re.findall(r"[А-ЯЁ][а-яё\-]{1,20}", sent)
            for w in words[1:]:            # первое слово — начало предложения
                if w in BOOK_STOP or w in names or w in titled:
                    continue
                extra[w] = extra.get(w, 0) + 1
        # падежные формы сводим к именительному: «Марью»/«Марьей» -> «Марья»
        # (именительный берём из слов автора — «спросила Марья»)
        canon = {}
        for w in names:
            canon.setdefault(w[:3].lower().replace("ё", "е"), w)
        merged = {}
        for w, c in extra.items():
            base = canon.get(w[:3].lower().replace("ё", "е")) or w
            merged[base] = merged.get(base, 0) + c
        return names, gender, merged

    @staticmethod
    def _book_guess_gender(name):
        """Пол по окончанию имени — грубо, только для «он/она»."""
        return "f" if (name or "").lower().endswith(("а", "я")) else "m"

    def _book_pick_name(self, counts, gender, extra, want):
        """Самый частый персонаж нужного пола — когда «он/она» ещё не к кому отнести."""
        cands = dict(extra or {})
        cands.update(counts or {})
        best, best_n = None, -1
        for n, c in cands.items():
            g = (gender or {}).get(n) or self._book_guess_gender(n)
            if want and g != want:
                continue
            if c > best_n:
                best, best_n = n, c
        return best

    def _book_dialogue_parts(self, p):
        """Абзац-реплика -> [('dlg'|'auth'|'reply', текст)].

        «— Привет! — сказал он. — Как дела?» даёт реплику, слова автора и продолжение.
        Кусок между тире с маленькой буквы или с глаголом речи — это слова автора.
        """
        body = re.sub(r"^\s*[—–-]\s*", "", p or "")
        # разделитель внутри строки — тире с пробелами; дефис тоже принимаем:
        # нейросеть нередко возвращает «-» вместо «—» (вопрос Ярослава 13.11.26)
        raw = re.split(r"\s+[—–-]\s+", body)
        out = []
        for i, part in enumerate(raw):
            part = part.strip()
            if not part:
                continue
            # метка «Автор:» могла остаться от прошлого прохода — это слова автора,
            # а не реплика (иначе в тексте висело «— Автор: отвечал Страшила»)
            if re.match(r"^" + re.escape(self.BOOK_AUTHOR) + r"\s*:", part, re.I):
                out.append(("auth", re.sub(r"^[^:]+:\s*[—–-]?\s*", "", part)))
                continue
            if i % 2 == 0:
                out.append(("dlg", part))
            else:
                if BOOK_VERB_RE.search(part) or part[:1].islower():
                    out.append(("auth", part))
                else:
                    out.append(("reply", part))   # вторая реплика без слов автора
        return out or [("dlg", (p or "").strip())]

    def _book_split_rules(self, text):
        """Правила: текст -> ([(имя, фраза)], {имя: реплик}).

        Реплика получает имя из слов автора рядом (в этом же абзаце, затем в
        соседних). Без слов автора диалог двух персонажей чередуется.
        """
        paras = [p.strip() for p in re.split(r"\n+", text or "") if p.strip()]
        counts, gender, extra = self._book_collect_names("\n".join(paras))
        seen, lines = [], []
        last_named, recent = None, []

        def put(speaker, phrase):
            phrase = (phrase or "").strip()
            if phrase:
                lines.append((speaker, phrase))

        def push(spk):
            if not recent or recent[-1] != spk:
                recent.append(spk)
                del recent[:-4]

        for idx, p in enumerate(paras):
            # метка «Имя:» в начале абзаца — говорящий известен сразу,
            # в том числе с обращением: «Дядя Нанди: — Пойдём скорее.»
            forced_name = ""
            _lab = re.match(r"^([А-ЯЁ][^:\n]{0,38}?):\s*", p)
            if _lab and _lab.group(1).strip().lower() != self.BOOK_AUTHOR.lower():
                _rest = p[_lab.end():].strip()
                if _rest:
                    forced_name = _lab.group(1).strip()
                    p = "— " + re.sub(r"^[—–-]\s*", "", _rest)
            if not self._book_is_dialogue(p):
                put(self.BOOK_AUTHOR, re.sub(r"^\[\[(.+?)\]\]$", r"\1", p))
                continue

            name, g = ((forced_name, self._book_guess_gender(forced_name)) if forced_name
                       else self._book_attribution_in(p))
            if not name:
                for ctx in self._book_author_context(paras, idx):
                    name, g = self._book_attribution_in(ctx)
                    if name:
                        break
            if not name:
                # имени в именительном нет, но персонаж уже размечен («успокоился страшила»)
                name = self._book_known_in(p, list(counts) + self._book_known_names())
                if name:
                    g = self._book_guess_gender(name)
            if name:
                low = name.lower()
                if low in ("он", "она", "они"):
                    want = {"он": "m", "она": "f", "они": ""}[low]
                    name = (next((n for n in reversed(seen)
                                  if not want
                                  or (gender.get(n) or self._book_guess_gender(n)) == want), None)
                            or last_named
                            or self._book_pick_name(counts, gender, extra, want))
                elif name in BOOK_STOP:
                    name = None
                if name:
                    gender.setdefault(name, g or self._book_guess_gender(name))
                    last_named = name
                    if name not in seen:
                        seen.append(name)
            if not name:
                # слов автора нет: в диалоге двух персонажей реплики чередуются
                if len(recent) >= 2 and recent[-1] != recent[-2]:
                    name = recent[-2]
                elif recent:
                    name = recent[-1]
                else:
                    name = "Неизвестный"     # реплику читает отдельный голос, не автор

            parts = self._book_dialogue_parts(p)
            for kind, chunk in parts:
                if kind == "auth":
                    put(self.BOOK_AUTHOR, chunk)
                elif kind == "reply":
                    other = (recent[-2] if len(recent) >= 2 and recent[-1] != recent[-2]
                             else name)
                    put(other, chunk)
                    push(other)
                else:
                    put(name, chunk)
                    push(name)

        got = {}
        for spk, _ in lines:
            got[spk] = got.get(spk, 0) + 1
        for spk in seen:                       # порядок: сперва частые персонажи
            got.setdefault(spk, 0)
        order = sorted(got.items(), key=lambda kv: (kv[0] != self.BOOK_AUTHOR, -kv[1]))
        return lines, dict(order)

    def _book_render(self, lines):
        """[(имя, фраза)] -> текст «Имя: фраза» построчно (для модели и обмена)."""
        out = []
        for spk, phrase in lines:
            phrase = " ".join((phrase or "").split())
            if phrase:
                out.append(f"{spk}: {phrase}")
        return "\n".join(out)

    @staticmethod
    def _book_name_like(s):
        """Похоже на имя персонажа, а не на «Внимание» из обычного текста."""
        s = (s or "").strip()
        if not s or len(s) > 40 or re.search(r"[.!?;,\"»«()\[\]]", s):
            return False
        words = [w for w in s.split() if w]
        if not words or not all(w[:1].isupper() for w in words):
            return False
        # «Надо: …», «Пора: …» — это первое слово реплики, а не персонаж
        return not (len(words) == 1 and words[0] in BOOK_STOP)

    def _book_parse_text(self, text):
        """Размеченный текст -> [(имя, фраза)]. Строка без «Имя:» — продолжение прежнего."""
        out, last = [], self.BOOK_AUTHOR
        for raw in (text or "").split("\n"):
            line = raw.strip()
            if not line:
                continue
            m = re.match(r"^([^:]{1,40}?):\s+(.+)$", line)
            if m and not self._book_is_not_name(m.group(1)) and (
                    m.group(1) in self.book_cast or self._book_name_like(m.group(1))):
                last = m.group(1).strip()
                out.append((last, m.group(2).strip()))
            else:
                out.append((last, line))
        return out

    def _book_looks_marked(self, text):
        """В тексте уже разметка «Имя: фраза»?"""
        lines = [l.strip() for l in (text or "").split("\n") if l.strip()]
        if len(lines) < 2:
            return False
        good = 0
        for l in lines:
            if ":" not in l:
                continue
            head = l.split(":", 1)[0]
            if self._book_name_like(head):
                good += 1
        return good / len(lines) >= 0.4

    # ---------- фрагменты: состояние, отрисовка, клики ----------

    def _book_names(self):
        out = []
        for it in self.book_items:
            n = it.get("speaker") or self.BOOK_AUTHOR
            if n not in out:
                out.append(n)
        return out

    def _book_set_items(self, lines, keep_sel=False):
        """[(имя, фраза)] -> фрагменты + перерисовка списка и панели."""
        self.book_items = [{"speaker": spk or self.BOOK_AUTHOR, "text": (txt or "").strip()}
                           for spk, txt in lines if (txt or "").strip()]
        if not keep_sel:
            self._book_sel = None
        self._book_render_view()
        self._book_refresh_panel(self._book_names())

    def _book_view_text(self):
        """Фрагменты как текст «Имя: фраза» — для модели и для обычного режима."""
        return self._book_render([(it.get("speaker"), it.get("text")) for it in self.book_items])

    def _book_render_view(self):
        """Перерисовать список фрагментов (одно поле Tk: тянет тысячи строк)."""
        try:
            tb = self.book_view._textbox
        except Exception as e:
            print(f"⚠️ Список фрагментов: {e}")
            return
        tb.configure(state="normal")
        tb.delete("1.0", "end")
        if not self.book_items:
            tb.configure(state="disabled")
            return
        colors = {}
        for it in self.book_items:
            n = it.get("speaker") or self.BOOK_AUTHOR
            if n not in colors:
                colors[n] = self.BOOK_COLORS[len(colors) % len(self.BOOK_COLORS)]
        for n, c in colors.items():
            tb.tag_configure(f"spk:{n}", foreground=c)
        tb.tag_configure("selrow", background=COLOR_SELECT[0])
        tb.tag_configure("fragnum", foreground=COLOR_TEXT_SEC[0])
        # ▶ в столбце слева — у фрагментов, чей звук уже лежит в кэше книги
        _man = self._book_cache_manifest()
        _cd = self._book_cache_dir()
        tb.tag_configure("playmark", foreground=COLOR_BRAND[0])
        tb.tag_configure("playmark_off", foreground=COLOR_BORDER[0])
        heads, lines = [], []
        for i, it in enumerate(self.book_items, 1):
            f = os.path.join(_cd, f"frag_{i - 1:05d}.wav")
            ready = (os.path.isfile(f)
                     and (_man.get(str(i - 1)) or {}).get("sig") == self._book_frag_sig(i - 1))
            mark = "▶" if ready else " "
            head = f"{mark} {i:>4}  "
            name = self._book_short(it.get("speaker") or self.BOOK_AUTHOR, 13)
            heads.append((head, name, ready))
            text = " ".join((it.get("text") or "").split())
            lines.append(f"{head}{name}\t{text}")
        tb.insert("1.0", "\n".join(lines))
        for i, (head, name, ready) in enumerate(heads, 1):
            tb.tag_add("playmark" if ready else "playmark_off", f"{i}.0", f"{i}.1")
            if ready:
                tb.tag_add(f"pl{i - 1}", f"{i}.0", f"{i}.1")
            tb.tag_add("fragnum", f"{i}.2", f"{i}.{len(head)}")
            spk = self.book_items[i - 1].get("speaker") or self.BOOK_AUTHOR
            tb.tag_add(f"spk:{spk}", f"{i}.{len(head)}", f"{i}.{len(head) + len(name)}")
        sel = getattr(self, "_book_sel", None)
        if sel is not None and 0 <= sel < len(self.book_items):
            tb.tag_add("selrow", f"{sel + 1}.0", f"{sel + 1}.end+1c")
        tb.configure(state="disabled")

    def _book_line_at(self, event):
        """Номер фрагмента под курсором (0-based) или None."""
        try:
            idx = self.book_view._textbox.index(f"@{event.x},{event.y}")
            return int(str(idx).split(".")[0]) - 1
        except Exception:
            return None

    def _book_hover_cursor(self, event):
        """Курсор-рука над ▶ озвученного фрагмента в списке (15.11.26).

        У тегов Tk Text нет опции cursor, поэтому смотрим позицию мыши и сами
        переключаем курсор поля: над меткой ▶ — hand2, иначе обычный xterm."""
        try:
            tb = self.book_view._textbox
            tags = tb.tag_names(f"@{event.x},{event.y}")
            hit = any(re.fullmatch(r"pl\d+", str(t)) for t in tags)
            cur = "hand2" if hit else "xterm"
            if str(tb.cget("cursor")) != cur:
                tb.configure(cursor=cur)
        except Exception:
            pass

    def _book_on_click(self, event):
        idx = self._book_line_at(event)
        if idx is None or not (0 <= idx < len(self.book_items)):
            return
        # клик по ▶ в столбце — проиграть готовый звук фрагмента
        try:
            tb = self.book_view._textbox
            if f"pl{idx}" in tb.tag_names(f"@{event.x},{event.y}"):
                self._book_play_fragment(idx)
                return "break"
        except Exception:
            pass
        self._book_sel = idx
        it = self.book_items[idx]
        tb = self.book_view._textbox
        try:   # слово под мышью — из него берётся ударение для персонажа (15.11.26)
            self._book_click_pos = tb.index(f"@{event.x},{event.y}")
            tb.mark_set("insert", self._book_click_pos)
        except Exception:
            self._book_click_pos = ""
        try:
            tb.tag_remove("selrow", "1.0", "end")
            tb.tag_add("selrow", f"{idx + 1}.0", f"{idx + 1}.end+1c")
        except Exception:
            pass
        self.update_status(f"Фрагмент {idx + 1} · {it.get('speaker')} — "
                           f"правый клик: сменить персонажа или текст")

    def _book_word_span(self, tb, pos):
        """Слово под позицией в списке фрагментов → (idx, начало, конец, слово)
        в ИСХОДНОМ тексте фрагмента. В списке текст показан с нормализованными
        пробелами (« ».join(split())), поэтому строим карту «символ списка →
        символ исходника» и берём слово точно по ней (без догадок по счёту слов)."""
        try:
            line, col = (int(x) for x in str(pos).split("."))
        except Exception:
            return None
        idx = line - 1
        if not (0 <= idx < len(self.book_items)):
            return None
        it = self.book_items[idx]
        name = it.get("speaker") or self.BOOK_AUTHOR
        head_len = 8                      # "▶" + " " + 4 цифры + 2 пробела
        off = head_len + len(self._book_short(name, 13)) + 1
        shown = tb.get(f"{line}.0", f"{line}.end")
        if col < off or off >= len(shown):
            return None
        local = col - off
        # карта: индекс в нормализованном тексте -> индекс в исходном
        orig = it.get("text") or ""
        norm_chars, norm_map = [], []
        prev_ws = False
        for i, ch in enumerate(orig):
            if ch.isspace():
                if prev_ws:
                    continue
                norm_chars.append(" ")
                norm_map.append(i)
                prev_ws = True
            else:
                norm_chars.append(ch)
                norm_map.append(i)
                prev_ws = False
        norm = "".join(norm_chars)
        if not norm:
            return None
        local = max(0, min(local, len(norm) - 1))
        # знак ударения U+0301 — часть слова (иначе повторная расстановка
        # заменяла одну гласную целым словом и слово «удлинялось», 09.12.26)
        _cls = r"[А-Яа-яЁёA-Za-z\u0301]"
        # границы слова вокруг local
        if not re.match(_cls, norm[local]):
            m2 = re.match(_cls + "+", norm[local:])
            if not m2:
                m1 = re.search(_cls + "+$", norm[:local + 1])
                if not m1:
                    return None
                s_n, e_n = m1.start(), m1.end()
            else:
                s_n, e_n = local, local + len(m2.group())
        else:
            s_n = local
            while s_n > 0 and re.match(_cls, norm[s_n - 1]):
                s_n -= 1
            e_n = local + 1
            while e_n < len(norm) and re.match(_cls, norm[e_n]):
                e_n += 1
        word = norm[s_n:e_n]
        if not word:
            return None
        start = norm_map[s_n]
        end = norm_map[e_n - 1] + 1
        return idx, start, end, orig[start:end]

    def _book_stress_in_text(self):
        """ПКМ по слову в книге → «Поставить ударение…»: знак вставляется прямо
        в текст фрагмента (видно в списке и в озвучке). Просьба Ярослава 09.12.26."""
        tb = getattr(getattr(self, "book_view", None), "_textbox", None)
        if tb is None:
            return
        pos = getattr(self, "_book_click_pos", "") or ""
        span = self._book_word_span(tb, pos) if pos else None
        if not span:
            self.update_status(_tr("⚠ Щёлкните слово в тексте фрагмента — "
                                   "из него берём ударение"))
            return
        idx, s, e, word = span

        def apply(v):
            it = self.book_items[idx]
            it["text"] = (it.get("text") or "")[:s] + v + (it.get("text") or "")[e:]
            self._book_sel = idx
            self._book_render_view()
            self.update_status(_tr("✅ Ударение поставлено") + f": {v}")

        self._stress_choose(tb, pos, parent=self, on_pick=apply)

    def _book_on_menu(self, event):
        idx = self._book_line_at(event)
        if idx is None or not (0 <= idx < len(self.book_items)):
            return
        self._book_on_click(event)
        it = self.book_items[idx]
        m = Menu(self, tearoff=0)
        sub = Menu(m, tearoff=0)
        _style_book_menu(m)
        _style_book_menu(sub)
        names = self._book_names()
        for extra in self.book_cast:
            if extra not in names:
                names.append(extra)
        if not names:
            names = [self.BOOK_AUTHOR]
        for n in names:
            sub.add_command(label=("✔ " if n == it.get("speaker") else "    ") + n,
                            command=lambda n=n, i=idx: self._book_assign_character(i, n))
        m.add_cascade(label=_tr("Персонаж"), menu=sub)
        _spk_now = it.get("speaker") or self.BOOK_AUTHOR
        m.add_command(label=_tr("Поставить ударение…"),
                      command=self._book_stress_in_text)
        m.add_command(label=_tr("Ударение для персонажа…"),
                      command=lambda s=_spk_now: self._book_stress_from_cursor(s))
        m.add_command(label=_tr("Изменить текст…"),
                      command=lambda i=idx: self._book_edit_fragment(i))
        m.add_command(label=_tr("Изменить громкость…"),
                      command=lambda i=idx: self._book_volume_dialog(i))
        m.add_separator()
        m.add_command(label=_tr("Озвучить этот фрагмент"),
                      command=lambda i=idx: self._book_play_from(i))
        m.add_command(label=_tr("Собрать книгу из озвученного"),
                      command=lambda: self._book_build_from_cache(play=True))
        m.add_command(label=_tr("Вставить строку выше"),
                      command=lambda i=idx: self._book_insert_fragment(i))
        m.add_command(label=_tr("Удалить фрагмент"),
                      command=lambda i=idx: self._book_delete_fragment(i))
        try:
            m.tk_popup(event.x_root, event.y_root)
        finally:
            try:
                m.grab_release()
            except Exception:
                pass

    def _book_assign_character(self, idx, name):
        if not (0 <= idx < len(self.book_items)):
            return
        self.book_items[idx]["speaker"] = name
        if name not in self.book_cast:
            self.book_cast[name] = self._book_default_voice()
        self._book_render_view()
        self._book_refresh_panel(self._book_names())
        self.save_settings()
        self.update_status(f"Фрагмент {idx + 1} — {name}")

    def _book_edit_fragment(self, idx, stress_hint=False):
        if not (0 <= idx < len(self.book_items)):
            return
        it = self.book_items[idx]
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Изменить текст фрагмента"))
        dlg.geometry("560x320" if stress_hint else "560x300")
        _center_on_parent(dlg)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.transient(self)
        top_row = ctk.CTkFrame(dlg, fg_color="transparent")
        top_row.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkLabel(top_row, text=f"{idx + 1} · {it.get('speaker')}", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(side="left")
        if stress_hint:
            hint_row = ctk.CTkFrame(dlg, fg_color="transparent")
            hint_row.pack(fill="x", padx=16, pady=(0, 4))
            ctk.CTkLabel(hint_row, text=_tr("Выделите слово в тексте и нажмите «Ударение»"),
                         font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w").pack(side="left")
        else:
            hint_row = ctk.CTkFrame(dlg, fg_color="transparent")
            hint_row.pack(fill="x", padx=16, pady=(0, 4))
        box = ctk.CTkTextbox(dlg, wrap="word", font=(FONT_FAMILY, 13), fg_color=COLOR_CARD,
                             text_color=COLOR_TEXT_MAIN, border_width=1,
                             border_color=COLOR_BORDER)
        box.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        box.insert("1.0", it.get("text") or "")

        def pick_stress():
            """Ударение для слова, выделенного в поле (или под курсором)."""
            tb = box._textbox
            try:
                pos = tb.index("sel.first") if tb.tag_ranges("sel") else tb.index("insert")
            except Exception:
                pos = tb.index("insert")
            self._stress_choose(tb, pos, parent=dlg)

        # кнопка «Ударение» — вверху справа, под номером фрагмента (как нарисовал Ярослав)
        ctk.CTkButton(hint_row, text=_tr("Ударение"), command=pick_stress, width=110, height=26,
                      corner_radius=3, font=FONT_SMALL,
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_SELECT,
                      text_color=COLOR_TEXT_MAIN, border_width=1,
                      border_color=COLOR_BORDER).pack(side="right")

        def save():
            txt = box.get("1.0", "end-1c").strip()
            if txt:
                self.book_items[idx]["text"] = txt
                self._book_render_view()
                self.update_status(f"✅ Фрагмент {idx + 1} изменён")
            dlg.destroy()

        foot = ctk.CTkFrame(dlg, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(foot, text=_tr("Сохранить"), width=120, height=30, corner_radius=3,
                      fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                      text_color=COLOR_ON_ACCENT, command=save).pack(side="right")
        ctk.CTkButton(foot, text=_tr("Отмена"), width=100, height=30, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC, command=dlg.destroy).pack(side="right", padx=(0, 8))
        # высота по содержимому: при фиксированных 300/320 низ с «Сохранить»/«Отмена»
        # уезжал за край окна и кнопок не было видно (баг Ярослава 13.11.26)
        dlg.update_idletasks()
        need_h = max(320 if stress_hint else 300, dlg.winfo_reqheight() + 10)
        dlg.geometry(f"560x{need_h}")
        box.focus_set()

    def _book_volume_dialog(self, idx):
        """Громкость реплики: ползунок −5…+5, как у эмоции в настройках голоса.

        Значение уходит в паспорт эмоции этого персонажа (тот же `gain`, что
        у ползунка в окне эмоций) и запоминается для будущих озвучек.
        Если эмоции нет — в общую громкость персонажа `book_gain`."""
        if not (0 <= idx < len(self.book_items)):
            return
        it = self.book_items[idx]
        spk = it.get("speaker") or self.BOOK_AUTHOR
        # образцы эмоций живут у ГОЛОСА («Алсу»), а не у персонажа («Озма») —
        # ищем эмоцию по голосу, который озвучивает этого персонажа (14.11.26)
        voice = (self.book_cast or {}).get(spk) or self._book_default_voice() or self.current_tts_name or ""
        emo, has_sample = "", False
        try:
            for e, _frag in self._split_emotion_segments(it.get("text") or "", voice):
                if e:
                    emo, has_sample = e, True
                    break
        except Exception:
            emo = ""
        if not emo:
            # маркер эмоции в тексте есть, но образца для неё нет — всё равно показываем её
            emo = self._book_marker_emotion(it.get("text") or "")

        def cur_steps():
            if emo and has_sample:
                try:
                    _vid, info = self._find_voice(voice)
                    return int((((info or {}).get("samples") or {}).get(emo) or {}).get("gain") or 0)
                except Exception:
                    return 0
            return int((getattr(self, "book_gain", {}) or {}).get(spk) or 0)

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Изменить громкость"))
        dlg.geometry("380x214")
        _center_on_parent(dlg)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.transient(self)
        wrap = ctk.CTkFrame(dlg, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=18, pady=14)

        head = f"{emo} · {spk}" if emo else f"{_tr('Без эмоции')} · {spk}"
        ctk.CTkLabel(wrap, text=head, font=(FONT_FAMILY, 13, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x")
        hint = (_tr("Громкость реплики (как ползунок эмоции)") if (emo and has_sample)
                else (_tr("Громкость реплики (как ползунок эмоции)")
                      + "\n" + _tr("образец этой эмоции не записан — меняется общая громкость персонажа")))
        ctk.CTkLabel(wrap, text=hint, font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w",
                     justify="left").pack(fill="x", pady=(0, 8))

        val_lbl = ctk.CTkLabel(wrap, text="", font=(FONT_FAMILY, 18), text_color=COLOR_TEXT_MAIN)
        val_lbl.pack(anchor="w")
        # из чего складывается громкость реплики — видно сразу (просьба Ярослава 15.11.26)
        formula_lbl = ctk.CTkLabel(wrap, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                                   anchor="w", justify="left", wraplength=330)
        formula_lbl.pack(fill="x", pady=(0, 2))

        # постоянные слагаемые: громкость голоса и (при правке эмоции) база персонажа
        try:
            _voice_steps = int(self._voice_gain(voice) or 0) if voice else 0
        except Exception:
            _voice_steps = 0
        _char_base = int((getattr(self, "book_gain", {}) or {}).get(spk) or 0)
        _edits_emotion = bool(emo and has_sample)

        def show(v):
            s = int(round(float(v)))
            val_lbl.configure(text=f"{s:+d}" if s else "0",
                              text_color=COLOR_TEXT_MAIN)   # любое значение — тёмным (09.12.26)
            parts = []
            if _voice_steps:
                parts.append((_tr("голос"), _voice_steps))
            if _edits_emotion:
                parts.append((_tr("персонаж"), _char_base))
                parts.append((_tr("эмоция"), s))
            else:
                parts.append((_tr("персонаж"), s))
            try:
                formula_lbl.configure(text=self._gain_formula(parts))
            except Exception as e:
                print(f"⚠️ Итог громкости: {e}")
            return s

        slider = ctk.CTkSlider(wrap, from_=-5, to=5, number_of_steps=10, height=16,
                               button_color=COLOR_BRAND, progress_color=COLOR_BRAND,
                               command=show)
        slider.pack(fill="x", pady=(6, 2))
        steps_row = ctk.CTkFrame(wrap, fg_color="transparent")
        steps_row.pack(fill="x")
        ctk.CTkLabel(steps_row, text=_tr("тише"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC).pack(side="left")
        ctk.CTkLabel(steps_row, text=_tr("громче"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC).pack(side="right")
        slider.set(cur_steps())
        show(cur_steps())

        def save_and_close():
            steps = max(-5, min(5, int(round(float(slider.get())))))
            if emo and has_sample:
                written = False
                try:
                    _vid, info = self._find_voice(voice)
                    smp = ((info or {}).get("samples") or {}).get(emo)
                    if isinstance(smp, dict):
                        smp["gain"] = steps
                        written = True
                except Exception as e:
                    print(f"⚠️ Громкость эмоции: {e}")
                if not written:
                    self.book_gain[spk] = steps
            else:
                self.book_gain[spk] = steps
            self.save_settings()
            self._book_render_view()
            self.update_status(f"🔊 Громкость {head}: {steps:+d}" if steps
                               else f"🔊 Громкость {head}: 0")
            dlg.destroy()

        foot = ctk.CTkFrame(wrap, fg_color="transparent")
        foot.pack(fill="x", pady=(12, 0))
        ctk.CTkButton(foot, text=_tr("Готово"), width=110, height=30, corner_radius=3,
                      fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                      text_color=COLOR_ON_ACCENT, command=save_and_close).pack(side="right")
        ctk.CTkButton(foot, text=_tr("Сброс"), width=90, height=30, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC,
                      command=lambda: (slider.set(0), show(0))).pack(side="right", padx=(0, 8))
        ctk.CTkButton(foot, text=_tr("Отмена"), width=90, height=30, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC, command=dlg.destroy).pack(side="right", padx=(0, 8))
        # высота по содержимому: строка «итог» добавилась — фиксированных 214 мало
        try:
            dlg.update_idletasks()
            dlg.geometry(f"380x{max(214, dlg.winfo_reqheight() + 10)}")
        except Exception:
            pass
        dlg.after(60, dlg.grab_set)

    def _book_insert_fragment(self, idx):
        """ПКМ → «Вставить строку выше»: новая пустая реплика перед указанной.

        Персонаж берётся у строки, по которой щёлкнули (часто добавляют ещё одну
        реплику тому же герою); текст сразу открывается в окне правки.
        """
        if not (0 <= idx <= len(self.book_items)):
            return
        base = self.book_items[idx] if 0 <= idx < len(self.book_items) else {}
        spk = base.get("speaker") or self.BOOK_AUTHOR
        self.book_items.insert(idx, {"speaker": spk, "text": ""})
        self._book_sel = idx
        self._book_render_view()
        self._book_refresh_panel(self._book_names())
        try:
            self.book_view.see(f"{idx + 1}.0")
        except Exception:
            pass
        self.update_status(_tr("✏ Вставлена пустая строка"))
        self._book_edit_fragment(idx)      # сразу ввести текст; отмена оставит строку

    def _book_delete_selected(self, event=None):
        """Delete/Backspace: удалить выделенные мышкой фрагменты."""
        sel = self._book_selected_indices()
        if not sel:
            return None
        self._book_delete_fragment(sel[0])
        return "break"

    def _book_selected_indices(self):
        """Фрагменты, выделенные мышкой в списке (тег sel), — по номерам строк."""
        try:
            tb = self.book_view._textbox
            if not tb.tag_ranges("sel"):
                return []
            a = int(str(tb.index("sel.first")).split(".")[0]) - 1
            b = int(str(tb.index("sel.last")).split(".")[0]) - 1
            lo, hi = min(a, b), max(a, b)
            return [i for i in range(lo, hi + 1) if 0 <= i < len(self.book_items)]
        except Exception:
            return []

    def _book_delete_fragment(self, idx):
        """Удалить фрагмент — или ВСЕ выделенные мышкой (ПКМ → «Удалить фрагмент»)."""
        if not (0 <= idx < len(self.book_items)):
            return
        sel = self._book_selected_indices()
        targets = sel if (len(sel) > 1 and idx in sel) else [idx]
        if len(targets) > 1:
            names = ", ".join(f"{i + 1}" for i in targets[:12])
            more = "" if len(targets) <= 12 else "…"
            ok = messagebox.askyesno(
                _tr("Удалить фрагменты"),
                _tr("Удалить выделенные фрагменты?") + f"\n\n{len(targets)}: {names}{more}")
            if not ok:
                return
        else:
            it = self.book_items[idx]
            head = f"{idx + 1} · {it.get('speaker') or self.BOOK_AUTHOR}"
            body = (it.get("text") or "").strip()
            if len(body) > 120:
                body = body[:120] + "…"
            if not messagebox.askyesno(_tr("Удалить фрагмент"),
                                       f"{head}\n\n{body}\n\n{_tr('Удалить?')}"):
                return
        for i in sorted(targets, reverse=True):
            if 0 <= i < len(self.book_items):
                del self.book_items[i]
        self._book_sel = None
        self._book_render_view()
        self._book_refresh_panel(self._book_names())
        self.save_settings()
        self.update_status(f"🗑 {_tr('Удалено фрагментов')}: {len(targets)}")

    # ---------- кэш озвучки по фрагментам (переозвучка одной строки) ----------
    def _book_cache_dir(self):
        """Папка кэша текущей книги: BASE_DIR/book_cache/<хеш book_key>."""
        key = (getattr(self, "book_key", "") or "book").strip() or "book"
        h = hashlib.md5(key.encode("utf-8")).hexdigest()[:10]
        d = os.path.join(self.BASE_DIR, "book_cache", h)
        try:
            os.makedirs(d, exist_ok=True)
        except Exception as e:
            print(f"⚠️ Кэш книги: {e}")
        return d

    def _book_cache_manifest_path(self):
        return os.path.join(self._book_cache_dir(), "manifest.json")

    def _book_cache_manifest(self):
        try:
            with open(self._book_cache_manifest_path(), encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _book_cache_write_manifest(self, data):
        try:
            with open(self._book_cache_manifest_path(), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        except Exception as e:
            print(f"⚠️ Манифест кэша: {e}")

    def _book_frag_sig(self, idx):
        """Подпись фрагмента: текст + голос. Громкости сюда НЕ входят — они
        накладываются при прослушке/сборке, поэтому ползунки не требуют
        переозвучки (15.11.26)."""
        try:
            it = self.book_items[idx]
        except Exception:
            return ""
        name = it.get("speaker") or self.BOOK_AUTHOR
        voice = (self.book_cast or {}).get(name) or ""
        # скорость тоже меняет звук — при её смене фрагмент надо переозвучить
        rate = getattr(self, "speech_rate", 1.0)
        raw = f"g2|{it.get('text') or ''}|{voice}|{rate}"
        # свои ударения персонажа меняют звук — со сменой правил фрагмент переозвучиваем
        _st = self._book_stress_rules(name)
        if _st:
            raw += "|s" + hashlib.md5(repr(sorted(_st.items())).encode("utf-8")).hexdigest()[:8]
        return hashlib.md5(raw.encode("utf-8")).hexdigest()[:16]

    def _book_cache_file(self, idx):
        return os.path.join(self._book_cache_dir(), f"frag_{idx:05d}.wav")

    def _book_cache_ok(self, idx):
        """Есть готовый звук ИМЕННО этого текста и голоса."""
        f = self._book_cache_file(idx)
        if not os.path.isfile(f):
            return False
        man = self._book_cache_manifest().get(str(idx)) or {}
        return man.get("sig") == self._book_frag_sig(idx)

    def _book_cache_save(self, idx, arr, sr, marks=None):
        """Записать звук фрагмента в кэш книги + подпись в манифест.

        marks — разметка кусков [[длина, голос, эмоция], ...]: по ней при
        прослушке накладываются ползунки громкости (в самом WAV их нет)."""
        if arr is None or not sr:
            return
        try:
            f = self._book_cache_file(idx)
            with wave.open(f, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(np.asarray(arr, dtype=np.int16).tobytes())
            man = self._book_cache_manifest()
            man[str(idx)] = {"sig": self._book_frag_sig(idx), "v": 2,
                             "dur": round(float(len(arr)) / float(sr), 2),
                             "file": os.path.basename(f),
                             "marks": [[int(m[0]), m[1] or "", (m[2] or None) if len(m) > 2 else None]
                                       for m in (marks or [])]}
            self._book_cache_write_manifest(man)
        except Exception as e:
            print(f"⚠️ Кэш фрагмента {idx + 1}: {e}")

    def _book_cache_store(self, segs, seg_frag, sr, seg_marks=None):
        """После книжного синтеза: сохранить каждый фрагмент отдельным WAV."""
        if not (segs and seg_frag and sr):
            return
        buf, buf_m = {}, {}
        for k, (arr, fi) in enumerate(zip(segs, seg_frag)):
            if fi is None:
                continue
            buf.setdefault(fi, []).append(arr)
            if seg_marks and k < len(seg_marks):
                buf_m.setdefault(fi, []).append(seg_marks[k])
        for fi, parts in buf.items():
            try:
                self._book_cache_save(fi, np.concatenate(parts), sr, buf_m.get(fi))
            except Exception as e:
                print(f"⚠️ Кэш фрагмента {fi + 1}: {e}")
        if buf:
            print(f"💾 В кэш книги записано фрагментов: {len(buf)}")

    def _book_play_fragment(self, idx):
        """▶ в столбце: проиграть готовый звук фрагмента (без синтеза).

        Звук в кэше хранится без ручных громкостей — накладываем их сейчас,
        поэтому ползунки слышны сразу, без переозвучки (15.11.26)."""
        f = self._book_cache_file(idx)
        if not os.path.isfile(f):
            return
        try:
            with wave.open(f, "rb") as w:
                sr = w.getframerate()
                arr = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
            arr = self._book_apply_marks(idx, arr)
            arr = self._book_limit_peak(arr)
            tmp = os.path.join(self._book_cache_dir(), "frag_play.wav")
            with wave.open(tmp, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(np.asarray(arr, dtype=np.int16).tobytes())
            self._play_wav(tmp)
            self.update_status(f"▶ Фрагмент {idx + 1} · {len(arr) / sr:.1f} с")
        except Exception as e:
            print(f"⚠️ Прослушивание фрагмента: {e}")

    def _book_play_voice(self, name):
        """▶ у персонажа: прослушать образец выбранного голоса."""
        voice = self.book_cast.get(name) or self._book_default_voice() or ""
        if not voice:
            return
        vid, info = self._find_voice(voice)
        path = (info or {}).get("path") or ""
        if not path or not os.path.exists(path):
            self.update_status(f"🔇 {voice}: {_tr('образца нет — запишите голос в карточке «ОЗВУЧКА»')}")
            return
        # ▶ открывает образец голоса с ползунком ОБЩЕЙ громкости персонажа (14.11.26)
        try:
            if getattr(self, "_book_sample_dlg", None) and self._book_sample_dlg.winfo_exists():
                self._book_sample_dlg.destroy()
        except Exception:
            pass
        self._voice_preview_stop()

        dlg = ctk.CTkToplevel(self)
        self._book_sample_dlg = dlg
        dlg.title(_tr("Образец голоса"))
        dlg.geometry("380x262")
        _center_on_parent(dlg)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.transient(self)
        wrap = ctk.CTkFrame(dlg, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=18, pady=14)

        ctk.CTkLabel(wrap, text=f"{name} · {voice}", font=(FONT_FAMILY, 13, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x")
        ctk.CTkLabel(wrap, text=_tr("Общая громкость голоса"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", pady=(0, 6))

        val_lbl = ctk.CTkLabel(wrap, text="", font=(FONT_FAMILY, 18), text_color=COLOR_TEXT_MAIN)
        val_lbl.pack(anchor="w")

        def store(v):
            s = max(-5, min(5, int(round(float(v)))))
            val_lbl.configure(text=f"{s:+d}" if s else "0",
                              text_color=COLOR_TEXT_MAIN)   # любое значение — тёмным (09.12.26)
            if s:
                self.book_gain[name] = s
            else:
                self.book_gain.pop(name, None)
            return s

        slider = ctk.CTkSlider(wrap, from_=-5, to=5, number_of_steps=10, height=16,
                               button_color=COLOR_BRAND, progress_color=COLOR_BRAND,
                               command=store)
        slider.pack(fill="x", pady=(4, 2))
        _row = ctk.CTkFrame(wrap, fg_color="transparent")
        _row.pack(fill="x")
        ctk.CTkLabel(_row, text=_tr("тише"), font=FONT_TINY, text_color=COLOR_TEXT_SEC).pack(side="left")
        ctk.CTkLabel(_row, text=_tr("громче"), font=FONT_TINY, text_color=COLOR_TEXT_SEC).pack(side="right")
        start = int((getattr(self, "book_gain", {}) or {}).get(name) or 0)
        slider.set(start)
        store(start)

        def play_sample():
            steps = max(-5, min(5, int(round(float(slider.get())))))
            self._voice_preview_stop()
            self.update_status(f"▶ {voice}" + (f" · {steps:+d}" if steps else ""))

            def work():
                try:
                    with wave.open(path) as w:
                        sr = w.getframerate()
                        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
                    if steps:
                        data = VoiceRecorderDialog._apply_gain(data, steps)
                    if getattr(self, "book_mode", False):
                        data = self._book_limit_peak(data)
                    sd.play(data, samplerate=sr, blocking=True)
                except Exception as e:
                    print(f"⚠️ Прослушка голоса: {e}")
            threading.Thread(target=work, daemon=True).start()

        def save_and_close():
            store(slider.get())
            self.save_settings()
            s = int(round(float(slider.get())))
            self.update_status(f"🔊 {_tr('Общая громкость')} {name}: " + (f"{s:+d}" if s else "0"))
            dlg.destroy()

        foot = ctk.CTkFrame(wrap, fg_color="transparent")
        foot.pack(fill="x", pady=(12, 0))
        # ровные промежутки: [растяжка][▶][8px][■][8px][Готово][растяжка]
        foot.grid_columnconfigure(0, weight=1)
        foot.grid_columnconfigure(6, weight=1)
        ctk.CTkButton(foot, text="▶  " + _tr("Прослушать"), width=130, height=30, corner_radius=3,
                      cursor="hand2",
                      fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                      text_color=COLOR_ON_ACCENT,
                      command=play_sample).grid(row=0, column=1)
        # ■ стоп — рядом с прослушиванием (просьба Ярослава 09.12.26)
        ctk.CTkButton(foot, text="■", width=36, height=30, corner_radius=3,
                      cursor="hand2", font=(FONT_FAMILY, 11, "bold"),
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN,
                      command=self._voice_preview_stop).grid(row=0, column=3, padx=(8, 8))
        ctk.CTkButton(foot, text=_tr("Готово"), width=100, height=30, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC,
                      command=save_and_close).grid(row=0, column=5)
        # Готово не должно обрезаться при масштабе интерфейса >100 % (09.12.26):
        # окно подгоняем под фактическую ширину/высоту содержимого
        try:
            dlg.update_idletasks()
            w = max(380, int(dlg.winfo_reqwidth()) + 6)
            h = max(262, int(dlg.winfo_reqheight()) + 6)
            dlg.geometry(f"{w}x{h}")
            _center_on_parent(dlg)
        except Exception:
            pass
        # Автопрослушивания при открытии окна больше нет: звук — только по кнопке
        # «▶ Прослушать» (просьба Ярослава 09.12.26)

    def _voice_preview_stop(self):
        self._voice_preview_on = False
        try:
            sd.stop()
        except Exception:
            pass

    def _book_play_from(self, idx):
        """«Озвучить этот фрагмент»: синтез только одной строки + правка кэша книги."""
        if not (0 <= idx < len(self.book_items)):
            return
        if not (self.book_items[idx].get("text") or "").strip():
            messagebox.showwarning(_tr("Внимание"), _tr("Фрагмент пустой — введите текст."))
            return
        self._book_single = idx
        self._book_start = 0
        self.play_result()

    def _book_build_from_cache(self, play=True, warn=True):
        """Собрать книгу из уже озвученных фрагментов — без синтеза остальных.

        warn=False — тихая пересборка после «Озвучить этот фрагмент»: если кэш
        книги ещё неполный, просто ничего не делаем и не мешаем окном (14.11.26).
        """
        missing = [i for i in range(len(self.book_items))
                   if (self.book_items[i].get("text") or "").strip() and not self._book_cache_ok(i)]
        if missing:
            names = ", ".join(str(i + 1) for i in missing[:12]) + ("…" if len(missing) > 12 else "")
            if warn:
                messagebox.showwarning(
                    _tr("Собрать книгу"),
                    _tr("Нет озвучки фрагментов: ") + f"{len(missing)} ({names})\n\n"
                    + _tr("Озвучьте книгу целиком или эти фрагменты."))
            else:
                self.update_status(_tr("Фрагмент озвучен; полная сборка — когда будут озвучены все"))
            return None
        sr = None
        parts = []
        man = self._book_cache_manifest()      # один раз на всю книгу
        for i in range(len(self.book_items)):
            if not (self.book_items[i].get("text") or "").strip():
                continue
            try:
                with wave.open(self._book_cache_file(i), "rb") as w:
                    sr_i = w.getframerate()
                    if sr is None:
                        sr = sr_i
                    elif sr_i != sr:
                        sr = None      # разные частоты — приводим ниже через первый файл
                    arr_i = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
                # 🔊 ползунки голоса/персонажа/эмоции — поверх звука из кэша
                parts.append(self._book_apply_marks(i, arr_i, man))
            except Exception as e:
                print(f"⚠️ Сборка книги, фрагмент {i + 1}: {e}")
        if not parts or not sr:
            messagebox.showwarning(_tr("Собрать книгу"), _tr("Не удалось прочитать кэш."))
            return None
        audio = np.concatenate(parts).astype(np.int16)
        if getattr(self, "book_mode", False):
            audio = self._book_limit_peak(audio)
        out = os.path.join(self._book_cache_dir(), "book_full.wav")
        try:
            with wave.open(out, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(audio.tobytes())
        except Exception as e:
            messagebox.showerror(_tr("Собрать книгу"), f"{e}")
            return None
        self._last_audio = ("book-cache", self.current_engine, "book", self.speech_rate, out)
        self.update_status("🎧 " + _tr("Книга собрана из озвученных фрагментов") + f": {len(parts)}")
        if play:
            self._play_wav(out)
        return out

    # ---------- панель голосов и режим ----------

    def _book_voice_values(self):
        """Голоса, доступные персонажам: список голосов текущего движка."""
        if self.current_engine == "Piper":
            return sorted(self.tts_models.keys())
        if self.current_engine == "Qwen":
            vals = list(QWEN_DISPLAY)
            return vals + [v for v in self.voice_values("Qwen") if v not in vals]
        return self.voice_values("Vox")

    @staticmethod
    def _book_short(name, keep=15):
        name = (name or "").strip()
        return name if len(name) <= keep else name[:keep - 1] + "…"

    def _book_update_hint(self):
        try:
            self.book_hint.configure(text=_tr(
                "Голоса проставляются сами. Правый клик по фрагменту — сменить персонажа или текст."))
        except Exception:
            pass

    def _book_refresh_panel(self, names=None):
        """Перерисовать список персонажей с выбором голоса у каждого."""
        if not self.book_mode:
            return
        if names is None:
            names = self._book_names()
        uniq = []
        for n in ([self.BOOK_AUTHOR] + list(names) + list(getattr(self, "book_extra", []) or [])):
            if n and n not in uniq and not self._book_is_not_name(n):
                uniq.append(n)
        try:
            for w in list(self.book_rows.winfo_children()):
                w.destroy()
        except Exception:
            pass
        values = self._book_voice_values()
        default = self._book_default_voice()
        for i, name in enumerate(uniq):
            cur = self.book_cast.get(name) or default or (values[0] if values else "")
            if cur:
                self.book_cast[name] = cur
            row_vals = values if (cur in values or not cur) else values + [cur]
            row = ctk.CTkFrame(self.book_rows, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", pady=1)
            row.grid_columnconfigure(0, weight=1)
            _lbl = ctk.CTkLabel(row, text=self._book_short(name), font=FONT_TINY,
                                text_color=COLOR_TEXT_MAIN, anchor="w")
            _lbl.grid(row=0, column=0, sticky="w", padx=(2, 4))
            # ПКМ по имени: «Это не персонаж» — запоминается для всей книги (14.11.26)
            for _w in (_lbl, row):
                _w.bind("<Button-3>", lambda e, n=name: self._book_panel_menu(n, e))
            # ▶ — прослушать образец выбранного голоса прямо здесь (14.11.26)
            ctk.CTkButton(row, text="▶", width=22, height=22, corner_radius=3,
                          cursor="hand2", font=(FONT_FAMILY, 10), fg_color="transparent",
                          hover_color=COLOR_SELECT, text_color=COLOR_TEXT_SEC,
                          command=lambda n=name: self._book_play_voice(n)).grid(
                row=0, column=2, sticky="e", padx=(3, 0))
            try:
                menu = ctk.CTkOptionMenu(row, values=row_vals or [""], width=104, height=24,
                                         font=FONT_TINY, corner_radius=3,
                                         fg_color=COLOR_CARD2, button_color=COLOR_FILL_SOFT,
                                         button_hover_color=COLOR_SELECT,
                                         text_color=COLOR_TEXT_MAIN,
                                         dropdown_fg_color=COLOR_CARD2,
                                         dropdown_text_color=COLOR_TEXT_MAIN,
                                         dropdown_hover_color=COLOR_SELECT,
                                         command=lambda v, n=name: self._book_set_cast(n, v))
                if cur:
                    menu.set(cur)
                menu.grid(row=0, column=1, sticky="e")
            except Exception as e:
                print(f"⚠️ Панель книги: {e}")
        # «голос по умолчанию» над списком персонажей
        try:
            dv = default or (values[0] if values else "")
            self.book_def_menu.configure(values=values if (dv in values or not values) else values + [dv])
            if dv:
                self.book_def_menu.set(dv)
        except Exception as e:
            print(f"⚠️ Голос по умолчанию: {e}")
        self._book_update_hint()
        self._book_align_default()

    def _book_align_default(self, tries=0):
        """Строка «По умолчанию» — ровно над меню персонажей (то же поле, тот же край).

        Отступы считаются АБСОЛЮТНО от краёв панели (не накоплением), и только когда
        панель уже разложена: иначе на пустом поле замеры приходят мусорные и панель
        раздувается, выдавливая кнопки шапки за край окна (баг 14.11.26)."""
        try:
            rows = [w for w in self.book_rows.winfo_children() if len(w.winfo_children()) > 1]
            if not rows:
                return
            ref_label, ref_menu = rows[0].winfo_children()[:2]
            p = self.book_panel
            ready = (p.winfo_ismapped() and ref_menu.winfo_ismapped()
                     and ref_menu.winfo_width() > 10 and p.winfo_width() > 50)
            if not ready:
                if tries < 6:
                    self.after(40, lambda: self._book_align_default(tries + 1))
                return
            p_left, p_right = p.winfo_rootx(), p.winfo_rootx() + p.winfo_width()
            pad_l = ref_label.winfo_rootx() - (p_left + 6)     # как у имени персонажа
            pad_r = (p_right - 6) - (ref_menu.winfo_rootx() + ref_menu.winfo_width())
            if 0 <= pad_l <= 80:
                self.book_def_lbl.grid_configure(padx=(max(2, pad_l), 4))
            if 0 <= pad_r <= 80:
                self.book_def_menu.grid_configure(padx=(0, pad_r))
        except Exception as e:
            print(f"⚠️ Выравнивание «По умолчанию»: {e}")

    def _book_switch_key(self, key):
        """Переключить таблицу голосов на другую книгу: у каждой книги свой набор.

        Текущий набор уходит в book_casts[прежняя книга], у новой книги набор
        поднимается из памяти (если она уже размечалась — голоса вернутся)."""
        key = (key or "").strip() or "—"
        if key == (getattr(self, "book_key", "") or ""):
            return
        old = getattr(self, "book_key", "") or ""
        if old:
            self.book_casts[old] = dict(self.book_cast)
        self.book_key = key
        self.book_cast = dict(self.book_casts.get(key) or {})
        print(f"📚 Книга «{key}»: знакомых персонажей {len(self.book_cast)}")

    def _book_casts_pack(self):
        """Все наборы голосов по книгам + текущий (для settings.json)."""
        casts = {k: dict(v) for k, v in (getattr(self, "book_casts", {}) or {}).items() if v}
        key = (getattr(self, "book_key", "") or "").strip()
        if key:
            casts[key] = dict(getattr(self, "book_cast", {}) or {})
        return casts

    def _book_not_key(self):
        """Ключ книги для памяти «это не персонаж»: название, иначе отпечаток текста."""
        d = getattr(self, "__dict__", {}) or {}      # не getattr на полях: у «фальшивого self» уводит в tkinter
        key = (d.get("book_key") or "").strip()
        if key and key != "—":
            return key
        src = (d.get("book_source") or "").strip()
        if src:
            return "text:" + hashlib.md5(src[:400].encode("utf-8", "ignore")).hexdigest()[:10]
        return "—"

    def _book_not_list(self):
        """Слова текущей книги, которые пользователь пометил как «не персонаж»."""
        d = getattr(self, "__dict__", {}) or {}
        table = d.get("book_not_names") or {}
        return list(table.get(self._book_not_key()) or [])

    def _book_is_not_name(self, name):
        """Пользователь сказал: «Кого» — не персонаж (память по книге)."""
        n = (name or "").strip().lower().replace("ё", "е")
        if not n:
            return False
        return any(n == w for w in self._book_not_list())

    def _book_drop_name(self, name):
        """ПКМ → «Это не персонаж»: запомнить для книги и убрать из текста/панели."""
        name = (name or "").strip()
        if not name or name == self.BOOK_AUTHOR:
            return
        key = self._book_not_key()
        d = self.__dict__
        table = d.setdefault("book_not_names", {})
        words = table.setdefault(key, [])
        low = name.lower().replace("ё", "е")
        if low not in words:
            words.append(low)
        # фрагменты этого «персонажа» — словам автора: имя было ложным
        changed = 0
        for it in (self.book_items or []):
            if (it.get("speaker") or "") == name:
                it["speaker"] = self.BOOK_AUTHOR
                changed += 1
        (self.book_cast or {}).pop(name, None)
        if name in (getattr(self, "book_extra", []) or []):
            try:
                self.book_extra.remove(name)
            except Exception:
                pass
        self.save_settings()
        try:
            self._book_render_view()
        except Exception:
            pass
        try:
            self._book_refresh_panel()
        except Exception:
            pass
        self.update_status(_tr("🚫 Не персонаж: ") + f"«{name}»"
                           + (f" · {_tr('фрагментов')}: {changed}" if changed else ""))

    def _book_panel_menu(self, name, event=None):
        """ПКМ по персонажу в панели: прослушать голос / это не персонаж.

        Ударения здесь НЕТ: они ставятся только в списке фрагментов (15.11.26)."""
        m = tk.Menu(self, tearoff=0)
        _style_book_menu(m)
        m.add_command(label=_tr("▶ Прослушать голос"),
                      command=lambda n=name: self._book_play_voice(n))
        m.add_separator()
        m.add_command(label=_tr("Это не персонаж"),
                      command=lambda n=name: self._book_drop_name(n))
        try:
            m.tk_popup(event.x_root, event.y_root)
        finally:
            m.grab_release()

    def _book_stress_from_cursor(self, name):
        """ПКМ по персонажу → ударение в слово под курсором, как у обычного слова.

        Слово берётся из текста книги (место последнего щелчка в списке фрагментов),
        открывается стандартное окно «Ударение» с вариантами; выбранный вариант не
        вставляется в текст, а запоминается персонажу (15.11.26)."""
        tb = getattr(getattr(self, "book_view", None), "_textbox", None)
        if tb is None:
            return
        # ❗position «insert» не берём: она стоит в начале строки, и в окно
        # всегда попадало имя первого персонажа («Автор») — баг 15.11.26
        pos = getattr(self, "_book_click_pos", "") or ""
        word = ""
        if pos:
            word, _a, _b = self._stress_word_at(tb, pos)
        if not word:
            self.update_status(_tr("⚠ Сначала щёлкните слово в тексте книги — "
                                   "из него берём ударение"))
            try:
                messagebox.showinfo(
                    _tr("Ударение"),
                    _tr("Щёлкните слово в тексте книги, где нужно ударение, "
                        "и снова откройте это меню."),
                    parent=self)
            except Exception:
                pass
            return
        # если правило уже есть — окно покажет слово с ним: текущий вариант подсвечен,
        # доступна кнопка «Убрать ударение»
        cur = self._book_stress_rules(name).get(word.replace(self._ACCENT, "").lower())
        self._stress_choose(tb, pos, word=cur or word,
                            on_pick=lambda v, w=word: self._book_stress_save(name, w, v))

    def _book_stress_save(self, name, word, variant):
        """Запомнить ударение персонажу; вариант без знака ударения — снять правило."""
        key = getattr(self, "book_key", "") or ""
        clean = word.replace(self._ACCENT, "").lower()
        chars = self.book_stress.setdefault(key, {})
        rules = chars.setdefault(name, {})
        if self._ACCENT not in variant:
            rules.pop(clean, None)
            if not rules:
                chars.pop(name, None)
            if not chars:
                self.book_stress.pop(key, None)
            self.save_settings()
            self.update_status(_tr("Ударение убрано"))
            return
        rules[clean] = variant
        self.save_settings()
        msg = _tr("✅ Ударение запомнено") + f": {name} — {variant}"
        try:    # если слово стоит в реплике другого персонажа — предупредим
            line = int(str(getattr(self, "_book_click_pos", "") or "").split(".")[0]) - 1
            spk = (self.book_items[line] or {}).get("speaker")
            if spk and spk != name:
                msg += f" · слово из реплики «{spk}»"
        except Exception:
            pass
        self.update_status(msg)

    def _book_set_cast(self, name, voice):
        self.book_cast[name] = voice
        self.book_default = self._book_default_voice()   # не терять выбранный «по умолчанию»
        self.save_settings()
        if UI_LANG == "en":
            self.update_status(f"✅ {name} — voice “{voice}”")
        else:
            self.update_status(f"✅ {name} — голос «{voice}»")

    def _book_default_voice(self):
        """Голос по умолчанию: для новых персонажей и для подстановки пустым строкам."""
        vals = self._book_voice_values()
        cur = getattr(self, "book_default", "") or self.tts_combo.get()
        if vals and cur not in vals:
            cur = vals[0]
        return cur or (vals[0] if vals else "")

    def _book_set_default(self, voice):
        """Смена голоса по умолчанию переносит его на всех, у кого стоял прежний."""
        old = self._book_default_voice()
        self.book_default = voice
        changed = 0
        for name in list(self.book_cast):
            if (self.book_cast.get(name) or old) == old:
                self.book_cast[name] = voice
                changed += 1
        self._book_refresh_panel()
        self.save_settings()
        if UI_LANG == "en":
            self.update_status(f"✅ Default voice “{voice}”: {changed} characters updated")
        else:
            self.update_status(f"✅ Голос по умолчанию «{voice}»: заменён у {changed} персонаж(ей) книги")

    def _book_add_character(self):
        """Добавить персонажа вручную — если автоматика кого-то не распознала."""
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Новый персонаж"))
        dlg.geometry("420x190")
        _center_on_parent(dlg)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.transient(self)
        dlg.grab_set()
        ctk.CTkLabel(dlg, text=_tr("Имя персонажа"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=16, pady=(16, 4))
        entry = ctk.CTkEntry(dlg, font=FONT_SMALL, fg_color=COLOR_CARD2,
                             text_color=COLOR_TEXT_MAIN, border_color=COLOR_BORDER)
        entry.pack(fill="x", padx=16)
        entry.focus_set()
        ctk.CTkLabel(dlg, text=_tr("Потом назначьте его фрагментам: правый клик → «Персонаж»."),
                     font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w",
                     wraplength=380, justify="left").pack(fill="x", padx=16, pady=(8, 0))

        def add(_e=None):
            name = entry.get().strip()
            if not name:
                return
            self.book_cast.setdefault(name, self._book_default_voice())
            if name not in (self.book_extra or []):
                self.book_extra = list(getattr(self, "book_extra", []) or []) + [name]
            self._book_refresh_panel(self._book_names() + [name])
            self.save_settings()
            self.update_status(f"✅ Персонаж «{name}» добавлен")
            dlg.destroy()

        entry.bind("<Return>", add)
        foot = ctk.CTkFrame(dlg, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(12, 14))
        ctk.CTkButton(foot, text=_tr("Добавить"), width=120, height=30, corner_radius=3,
                      fg_color=COLOR_BOOK, hover_color=COLOR_BOOK_HOVER,
                      text_color=COLOR_BOOK_TEXT, command=add).pack(side="right")
        ctk.CTkButton(foot, text=_tr("Отмена"), width=100, height=30, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC, command=dlg.destroy).pack(side="right", padx=(0, 8))

    def _book_stress_rules(self, name):
        """Свои ударения персонажа в текущей книге: {слово строчными: слово с U+0301}."""
        key = getattr(self, "book_key", "") or ""
        rules = ((getattr(self, "book_stress", {}) or {}).get(key) or {}).get(name or "")
        return dict(rules) if isinstance(rules, dict) else {}

    def _book_apply_stress(self, text, name):
        """Ударения персонажа во всех целых словах реплики (регистр не важен).

        Слова, уже размеченные вручную (знак U+0301 в тексте), не трогаем —
        ручная разметка фрагмента главнее правила (15.11.26)."""
        rules = self._book_stress_rules(name)
        if not rules or not text:
            return text
        accent = self._ACCENT

        def repl(m):
            w = m.group(0)
            if accent in w:
                return w
            v = rules.get(w.lower())
            if not v:
                return w
            # регистр исходного слова сохраняем: «ЗАМОК» → «ЗА́МОК», «Замок» → «За́мок»
            if w.isupper():
                return v.upper()
            if w[:1].isupper():
                return v[:1].upper() + v[1:]
            return v.lower()

        return re.sub(r"[А-Яа-яЁё]+", repl, text)

    def _book_segments(self, items=None):
        """Фрагменты -> [(голос, фраза)] для многоголосого синтеза."""
        default = self.current_tts_name or self.tts_combo.get()
        out, unknown = [], set()
        src = self.book_items if items is None else items
        for pos, it in enumerate(src):
            if not (it.get("text") or "").strip():
                continue                    # пустая строка (её только что вставили) — не озвучиваем
            name = it.get("speaker") or self.BOOK_AUTHOR
            voice = self.book_cast.get(name)
            if not voice:
                voice = default
                unknown.add(name)
            # третий элемент — номер фрагмента: по нему звук раскладывается в кэш
            fi = it.get("_idx", pos) if isinstance(it, dict) else pos
            # свои ударения персонажа (правый клик по нему в панели) — на всю реплику
            txt = self._book_apply_stress(it.get("text") or "", name)
            out.append((voice, txt, fi))
        if unknown:
            print(f"⚠️ Персонажи без голоса (озвучены основным): {', '.join(sorted(unknown))}")
        return out

    def _book_show_view(self, on):
        """Переключить правую колонку: список фрагментов или обычное поле текста."""
        try:
            if on:
                self.result_box.grid_remove()
                self.book_view.grid(row=3, column=1, sticky="nsew", padx=(6, 18), pady=(0, 4))
            else:
                self.book_view.grid_remove()
                self.result_box.grid()
        except Exception as e:
            print(f"⚠️ Переключение вида книги: {e}")

    def _book_toggle(self):
        if self.book_mode:
            self._book_disable()
        else:
            self._book_enable()

    def _book_widen(self, on):
        """Режим книги занимает место слева — расширяем окно, чтобы текст не сжался."""
        try:
            m = re.match(r"(\d+)x(\d+)([+-]\d+)([+-]\d+)", self.geometry())
            if not m:
                return
            w, h, x, y = (int(m.group(1)), int(m.group(2)),
                          int(m.group(3)), int(m.group(4)))
            if on:
                self._book_geo_before = f"{w}x{h}{x:+d}{y:+d}"
                target = min(self.winfo_screenwidth() - 40, max(w, 1400))
                if target > w:
                    x = max(10, min(x, self.winfo_screenwidth() - target - 10))
                    self.geometry(f"{target}x{h}{x:+d}{y:+d}")
            else:
                before = getattr(self, "_book_geo_before", None)
                if before:
                    self.geometry(before)
                    self._book_geo_before = None
        except Exception as e:
            print(f"⚠️ Геометрия режима книги: {e}")

    def _book_enable(self):
        self.book_mode = True
        # голоса помнятся по книге: подхватываем набор последнего загруженного файла
        if getattr(self, "_pending_key", ""):
            self._book_switch_key(self._pending_key)
        self._book_widen(True)
        try:
            self.book_panel.grid()
            self.btn_book.configure(fg_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT,
                                    border_color=COLOR_BRAND_HOVER)
        except Exception:
            pass
        self._book_show_view(True)
        self._book_update_hint()
        try:
            text = self.result_box.get("1.0", "end-1c")
        except Exception:
            text = ""
        if self._placeholder_active or not (text or "").strip():
            self.book_items = []
            self.book_source = ""
            self._book_render_view()
            self._book_refresh_panel([self.BOOK_AUTHOR])
            self.update_status("📖 Режим «Книга по голосам»: вставьте книгу — размечу по персонажам")
            self.save_settings()
            return
        if self._book_looks_marked(text):
            # исходник для повторной разметки — чистые фразы без «Имя:»
            self.book_source = "\n".join(t for _n, t in self._book_parse_text(text))
            self._book_set_items(self._book_parse_text(text))
            self.update_status("📖 Текст уже размечен — выбирайте голоса слева")
            self.save_settings()
        else:
            self.book_source = text
            self._book_apply_split()
        self.save_settings()

    def _book_disable(self):
        self.book_mode = False
        self._book_widen(False)
        try:
            self.book_panel.grid_remove()
            # вне режима — контурная зелёная кнопка (было: залитая медью, текст
            # оставался тёмно-зелёным и его не читалось — Ярослав, 16.11.26)
            self.btn_book.configure(fg_color="transparent", text_color=COLOR_BOOK,
                                    border_color=COLOR_BOOK)
        except Exception:
            pass
        self._book_show_view(False)
        if self.book_items and not self._placeholder_active:
            self._set_box_text("\n".join(it.get("text") or "" for it in self.book_items),
                               generated=False)
        self.update_status("📖 Режим книги выключен")
        self.save_settings()

    def _book_items_text(self):
        """Текущие фрагменты как текст «Имя: фраза».

        Нужен для ПОВТОРНОЙ разметки: если брать исходник книги, удалённые
        пользователем фрагменты возвращаются (14.11.26).
        """
        parts = []
        for it in (self.book_items or []):
            t = (it.get("text") or "").strip()
            if not t:
                continue
            spk = it.get("speaker") or self.BOOK_AUTHOR
            # «Надо», «Пора» и прочие первые слова реплик, попавшие в имена
            # от прошлой разметки, отдаём модели как слова автора — она
            # переопределит говорящего по атрибуции (14.11.26)
            if spk != self.BOOK_AUTHOR and self._book_is_not_name(spk):
                spk = self.BOOK_AUTHOR
            elif spk != self.BOOK_AUTHOR and spk not in (self.book_cast or {}) \
                    and not self._book_name_like(spk):
                spk = self.BOOK_AUTHOR
            parts.append(f"{spk}: {t}")
        return "\n".join(parts)

    def _book_source_text(self):
        """Исходный (нерзмеченный) текст книги — для ПЕРВОЙ разметки."""
        if self.book_source and len(self.book_source) > 20:
            return self.book_source
        try:
            text = self.result_box.get("1.0", "end-1c")
        except Exception:
            text = ""
        return text if text.strip() else self._book_view_text()

    def _book_apply_split(self, use_llm=False, fresh=False, src=None):
        """Разметить книгу по голосам (кнопка режима и «↻ Разметить заново»).

        src — текст для разметки; по умолчанию сохранённый исходник книги.
        fresh=True — пришла НОВАЯ книга: голоса персонажей, которых в ней нет,
        из панели убираем (у той же книги назначения сохраняются)."""
        if src is None:
            has_items = any((it.get("text") or "").strip() for it in (self.book_items or []))
            if has_items and not use_llm:
                # книга уже размечена: правила трогают только фрагменты, где
                # остались неразмеченные реплики («— …»), остальное не пересобираем —
                # иначе из исходника возвращаются удалённые строки (14.11.26)
                lines = []
                for it in self.book_items:
                    t = (it.get("text") or "").strip()
                    if not t:
                        continue
                    spk = it.get("speaker") or self.BOOK_AUTHOR
                    if "—" in t or "–" in t:
                        sub, _c = self._book_split_rules(t)
                        lines.extend(sub or [(spk, t)])
                    else:
                        lines.append((spk, t))
                self._book_set_items(lines)
                self.update_status(_tr("✅ Разметка обновлена") + f": {len(lines)}")
                return
            # нейросеть получает текущий список — удалённые фрагменты не вернутся
            src = self._book_items_text() if has_items else self._book_source_text()
        if not (src or "").strip():
            messagebox.showinfo(_tr("Книга по голосам"), _tr("Сначала вставьте книгу или текст."))
            return
        if use_llm:
            self._book_split_with_llm(src)
            return
        try:
            self.update_status(_tr("⏳ Разметка по персонажам…"))
            self.update_idletasks()
        except Exception:
            pass
        lines, counts = self._book_split_rules(src)
        if not lines:
            messagebox.showinfo(_tr("Книга по голосам"), _tr("Не удалось разобрать текст на реплики."))
            return
        self.book_source = src
        if fresh:
            # панель показывает персонажей ТОЛЬКО загруженного участка;
            # голоса, назначенные раньше, остаются в book_cast и вернутся,
            # когда этот персонаж снова появится в тексте
            self.book_extra = []
        self._book_set_items(lines)
        n_spk = max(0, len(counts) - 1)
        if UI_LANG == "en":
            self.update_status(f"✅ Done: {len(lines)} fragments, {n_spk} characters")
        else:
            self.update_status(f"✅ Готово: фрагментов {len(lines)}, персонажей {n_spk}")

    # ---------- разметка нейросетью ----------

    def _book_split_with_llm(self, src):
        llm_name = self.llm_combo.get()
        actual = self.llm_display.get(llm_name, llm_name)
        path = self.llm_models.get(actual)
        if not path or not os.path.exists(path):
            if UI_LANG == "en":
                msg = (f"Model file not found: {path}\n"
                       "Choose a model in the “AI MODEL” card.")
            else:
                msg = (f"Файл модели не найден: {path}\n"
                       "Выберите модель в карточке «МОДЕЛЬ ИИ».")
            messagebox.showwarning(_tr("Книга по голосам"), msg)
            return
        self._book_llm_src = src
        self.cancel_event.clear()
        self._last_pct = -1
        self.progress_bar.stop()
        self.progress_bar.set(0)
        self.update_status(_tr("⏳ Разметка нейросетью…"))
        threading.Thread(target=self._book_llm_worker,
                         args=(src, llm_name, path), daemon=True).start()

    def _book_llm_parts(self, text, limit):
        """Куски книги, которые модель в состоянии принять за один раз."""
        budget = max(600, int(limit * 0.55))
        parts, cur = [], ""
        for p in re.split(r"\n+", text or ""):
            p = p.strip()
            if not p:
                continue
            if len(p) > budget:
                for sub in self.split_text_chunks(p, budget):
                    if cur:
                        parts.append(cur)
                        cur = ""
                    parts.append(sub)
                continue
            if cur and len(cur) + 1 + len(p) > budget:
                parts.append(cur)
                cur = ""
            cur = (cur + "\n" + p) if cur else p
        if cur:
            parts.append(cur)
        return parts or [text]

    def _llm_plain(self, system, user):
        """Прямой вызов модели без правил пресетов (CPU-путь llama-cpp)."""
        full = []
        stream = self.llm_model.create_chat_completion(
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
            max_tokens=4096, temperature=0.2, stream=True)
        for chunk in stream:
            if self.cancel_event.is_set():
                break
            try:
                piece = (chunk["choices"][0].get("delta", {}) or {}).get("content") or ""
            except Exception:
                piece = ""
            if piece:
                full.append(piece)
        return "".join(full)

    def _llm_load_for_worker(self, llm_name, path, n_ctx):
        """Поднять модель анализа в фоновом потоке; вернуть gpu_url или None."""
        if self.llm_gpu_var.get():
            self._safe_ui(lambda: self.update_status("Загрузка модели на видеокарту…"))
            port = self._ensure_gpu_server(path, n_ctx)
            return f"http://127.0.0.1:{port}/v1/chat/completions"
        if not (self.llm_model is not None and self.llm_model_path == path
                and self.llm_model_ctx == n_ctx):
            self.unload_llm()
            self.llm_model = Llama(model_path=path, n_ctx=n_ctx, n_gpu_layers=0,
                                   n_threads=-1, flash_attn=True, verbose=False)
            self.llm_model_path = path
            self.llm_model_ctx = n_ctx
        return None

    def _book_llm_call(self, part, gpu_url):
        system = ("Ты — разметчик художественного текста для озвучки. Ты НЕ пересказываешь "
                  "и НЕ переписываешь текст: только ставишь перед каждой репликой имя говорящего.")
        user = ("Разбей текст на реплики и СОЗДАВАЙ НОВЫЕ СТРОКИ там, где в тексте есть "
                "слова автора. Каждая реплика и каждые слова автора — отдельная строка:\n"
                "Имя: текст реплики\n"
                "Автор: слова автора\n"
                "Пример:\n"
                "— Рад, что понравилось, — заметила Озма. — Пойдём дальше.\n"
                "Озма: — Рад, что понравилось,\n"
                "Автор: — заметила Озма.\n"
                "Озма: — Пойдём дальше.\n"
                "Правила:\n"
                "- слова персонажа помечай именем этого персонажа (как он назван в тексте);\n"
                "- слова автора (описания, «сказал он», «подумала она») помечай: Автор: ...;\n"
                "- если имя рядом не названо, но ясно из смысла — используй его; не выдумывай новых;\n"
                "- слова автора ВНУТРИ реплики, после второго тире, всегда ОТДЕЛЬНОЙ строкой "
                "с пометкой Автор: «Озма: — Правда?» + «Автор: — заметила Озма.»;\n"
                "- НЕ меняй ни одного слова: не сокращай, не переставляй, не добавляй ничего, "
                "кроме «Имя: » в начале реплики;\n"
                "- длинное тире (—) и кавычки сохраняй КАК ЕСТЬ: не выбрасывай их, не заменяй "
                "дефисом и не склеивай реплики из-за них;\n"
                "- никаких пояснений и заголовков — только размеченный текст.\n\n"
                f"ТЕКСТ:\n{part}")
        if gpu_url:
            out = self.summarize_via_server(system, user, gpu_url,
                                            expected_chars=int(len(part) * 1.2))
        else:
            out = self._llm_plain(system, user)
        return (out or "").strip()

    def _book_marked_ok(self, got, part=""):
        """Модель действительно разметила (а не пересказала) — иначе правила."""
        lines = [l.strip() for l in (got or "").split("\n") if l.strip()]
        if not lines:
            return False
        good = sum(1 for l in lines
                   if ":" in l and self._book_name_like(l.split(":", 1)[0]))
        if good / len(lines) < 0.6:
            return False
        if part:
            ratio = len(got) / max(1, len(part))
            if not (0.75 <= ratio <= 1.8):
                return False
        return True

    def _book_known_names(self):
        """Имена, которые уже выделены разметкой: персонажи книги и фрагменты.

        Нейросеть (или правила) уже назвала персонажей — по этому списку узнаём имя
        в словах автора после тире, даже если оно стоит в другом падеже.
        """
        out = []
        d = self.__dict__      # не getattr: у «фальшивого self» без Tk он лезет в tkinter
        items = [it.get("speaker") for it in (d.get("book_items") or []) if isinstance(it, dict)]
        for n in (list(d.get("book_cast") or {}) + items + list(d.get("book_extra") or [])):
            n = (n or "").strip()
            if n and n != self.BOOK_AUTHOR and n not in out:
                out.append(n)
        return out

    @staticmethod
    def _book_stem(name, n=5):
        """Основа имени для поиска в любом падеже: «Озма» → «озм» (Озмы/Озму/Озмой)."""
        s = (name or "").strip().lower().replace("ё", "е")[:n]
        if len(s) > 3 and s[-1] in "аеиоуыэюяйь":
            s = s[:-1]                     # отбрасываем падежное окончание
        return s

    def _book_known_in(self, text, names=None):
        """Известное имя разметки внутри текста — по основе, в любом падеже."""
        names = names if names is not None else self._book_known_names()
        low = (text or "").lower().replace("ё", "е")
        if not low:
            return None
        for n in names:
            st = self._book_stem(n)
            if len(st) >= 3 and re.search(r"\b" + re.escape(st) + r"[а-яё]*\b", low):
                return n
        return None

    def _book_pop_attribution(self, body):
        """Хвост реплики «— глагол речи …» → (реплика без хвоста, слова автора).

        Модель часто оставляет атрибуцию внутри реплики («Озма: — Правда? — заметила
        Озма»), хотя правила её отделяют. Признак слов автора — начинается с глагола
        речи (BOOK_VERB_RE): «— заметила Озма», «— Рассмеялась Озма», «— Заинтересовался
        соломенный человек». Обычная вторая реплика («— А ты кто?») так не начинается.
        """
        body = (body or "").strip()
        last = None
        for m in re.finditer(r"\s+[—–-]\s+(.+)$", body):
            last = m
        if not last:
            return body, ""
        tail = last.group(1).strip()
        if len(tail) > 120 or not BOOK_VERB_RE.match(tail):
            return body, ""
        head = body[:last.start()].strip()
        if not head:
            return body, ""
        return head, "— " + tail

    def _book_fix_llm_attribution(self, marked):
        """Отделить слова автора, которые модель оставила внутри реплики.

        «Озма: — Правда? — заметила Озма.» → две строки: реплика Озмы и «Автор: — заметила
        Озма.». Если модель ошибочно пометила всю строку автором, но в атрибуции названо
        имя — реплика достаётся этому имени.
        """
        out, changed = [], 0
        for raw in (marked or "").split("\n"):
            line = raw.strip()
            if not line:
                continue
            name, sep, body = line.partition(":")
            if not sep:
                out.append(line)
                continue
            name, body = name.strip(), body.strip()
            # метка, которую текст не подтверждает («Надо», «Кого»), а в теле есть
            # настоящая атрибуция («— сказал дядя Нанди») — берём имя оттуда
            if name and name != self.BOOK_AUTHOR and self._book_name_like(name):
                _d = getattr(self, "__dict__", {}) or {}      # не getattr: у «фальшивого self» уводит в tkinter
                known = self._book_true_names(_d.get("_book_llm_src") or "")
                known |= set((_d.get("book_cast") or {}).keys())
                if name not in known:
                    who, _g = self._book_attribution_in(body)
                    if who and who != self.BOOK_AUTHOR:
                        name = who
            if name and self._book_is_not_name(name):
                # пользователь пометил слово как «не персонаж» — как слова автора
                name = self.BOOK_AUTHOR
            if not self._book_name_like(name):
                # модель приняла первое слово реплики за имя («Надо: — Надо идти,
                # — сказал дядя Нанди.»): срезаем ложную метку и достаём
                # говорящего из атрибуции (14.11.26)
                name = self.BOOK_AUTHOR
            # модель вставила «Автор:» ПРЯМО ВНУТРЬ строки: «Рад, что понравилось,
            # — Автор: отвечал большой Страшила». Разворачиваем в два фрагмента.
            mm = re.search(r"\s+[—–-]?\s*" + re.escape(self.BOOK_AUTHOR) + r"\s*:\s*", body)
            if mm and mm.start() > 0:
                head = body[:mm.start()].strip(" ,;:—–-")
                tail = body[mm.end():].strip()
                if head and tail:
                    out.append(f"{name}: {head}")
                    out.append(f"{self.BOOK_AUTHOR}: — {tail}")
                    changed += 1
                    continue
            # СЛОВА АВТОРА В ЛЮБОМ МЕСТЕ СТРОКИ: разбираем её теми же правилами, что и
            # абзац книги, и выпускаем атрибуцию отдельными строками (Ярослав 13.11.26:
            # «нейросеть должна на этапе анализа создавать новые строки, если их найдёт»)
            parts = self._book_dialogue_parts(body)
            if len(parts) > 1 and any(k == "auth" for k, _ in parts):
                speaker = name
                if name == self.BOOK_AUTHOR:
                    for k, chunk in parts:
                        if k != "auth":
                            continue
                        who, _g = self._book_attribution_in(chunk)
                        if not (who and who.lower() not in ("он", "она", "они")
                                and who not in BOOK_STOP):
                            who = self._book_known_in(chunk)
                        if who:
                            speaker = who
                            break
                buf = []
                for kind, chunk in parts:
                    if kind == "auth":
                        if buf:
                            out.append(f"{speaker}: " + " — ".join(buf))
                            buf = []
                        out.append(f"{self.BOOK_AUTHOR}: {chunk}")
                    else:
                        buf.append(chunk)
                if buf:
                    out.append(f"{speaker}: " + " — ".join(buf))
                changed += 1
                continue
            head, tail = self._book_pop_attribution(body)
            if not tail:
                out.append(line)
                continue
            speaker = name
            if name == self.BOOK_AUTHOR:        # модель всё списала автору — берём имя из атрибуции
                who, _g = self._book_attribution_in(tail)
                if not (who and who.lower() not in ("он", "она", "они") and who not in BOOK_STOP):
                    who = self._book_known_in(tail)      # имя из уже размеченных персонажей
                if who:
                    speaker = who
            out.append(f"{speaker}: {head}".rstrip())
            out.append(f"{self.BOOK_AUTHOR}: {tail}")
            changed += 1
        if changed:
            print(f"📖 Слова автора отделены от реплик: {changed}")
        return "\n".join(out)

    def _book_llm_worker(self, src, llm_name, path):
        gpu_url = None
        try:
            n_ctx = self.model_ctx.get(llm_name, 4096)
            limit = self.model_limits.get(llm_name, FALLBACK_CHARS)
            gpu_url = self._llm_load_for_worker(llm_name, path, n_ctx)
            parts = self._book_llm_parts(src, limit)
            print(f"📖 Разметка нейросетью: {len(parts)} частей")
            out = []
            for i, part in enumerate(parts):
                if self.cancel_event.is_set():
                    raise Cancelled()
                self._safe_ui(lambda i=i, n=len(parts): self.set_progress(
                    int(i * 95 / max(1, n)), f"Разметка {i + 1}/{n}"))
                try:
                    got = self._book_llm_call(part, gpu_url)
                except Exception as e:
                    print(f"⚠️ Разметка части {i + 1}: {e}")
                    got = ""
                if not self._book_marked_ok(got, part):
                    print(f"⚠️ Часть {i + 1} не размечена — размечаю правилами")
                    got = self._book_render(self._book_split_rules(part)[0])
                else:
                    got = self._book_fix_llm_attribution(got)   # хвосты «— заметила Озма»
                out.append(got)
            self._book_llm_result = "\n".join(out)
            self._safe_ui(lambda: self._book_llm_done(None))
        except Cancelled:
            self._safe_ui(lambda: self._book_llm_done("cancel"))
        except Exception as e:
            msg = str(e)
            self._safe_ui(lambda: self._book_llm_done(msg))
        finally:
            if gpu_url:
                try:
                    self._stop_gpu_server()
                except Exception:
                    pass

    def _book_llm_done(self, err):
        try:
            self.progress_bar.stop()
        except Exception:
            pass
        if err == "cancel":
            self.update_status(_tr("⏹ Разметка отменена"))
            return
        if err:
            self.update_status(_tr("❌ Разметка нейросетью не удалась"))
            if UI_LANG == "en":
                msg = f"The model could not mark up the text:\n{err}"
            else:
                msg = f"Нейросеть не смогла разметить текст:\n{err}"
            messagebox.showerror(_tr("Книга по голосам"), msg)
            return
        res = getattr(self, "_book_llm_result", "") or ""
        lines = self._book_parse_text(res)
        if not lines:
            messagebox.showinfo(_tr("Книга по голосам"), _tr("Нейросеть вернула пустой результат."))
            return
        self.book_source = getattr(self, "_book_llm_src", self.book_source)
        self._book_set_items(lines)
        self.set_progress(100, "Готово")
        if UI_LANG == "en":
            self.update_status(f"✅ AI markup done: {len(lines)} fragments")
        else:
            self.update_status(f"✅ Разметка нейросетью готова: {len(lines)} фрагментов")

    # ---------- анализ текста БЕЗ потери разметки ----------

    BOOK_KEEP_RULE = (
        "\n\nСОХРАНИ РАЗМЕТКУ: каждая строка ответа начинается с «Имя: » — ровно как в "
        "исходнике. Не меняй имена персонажей и не сливай строки: сколько строк пришло — "
        "столько и верни, в том же порядке. Меняется только сам текст реплики.")

    def _book_emotion_names(self):
        """Эмоции, которые реально есть у голосов книги (для авто-маркеров)."""
        out = []
        for voice in dict.fromkeys(v for v in self.book_cast.values() if v):
            try:
                for _stem, (label, _p, _t) in self._emotion_samples(voice).items():
                    if label not in out:
                        out.append(label)
            except Exception:
                continue
        return out

    def _book_true_names(self, text):
        """Имена, которые текст реально подтверждает: встречаются НЕ первым словом фразы
        («сказал Нанди», «к Нанди») либо идут с обращением («дядя Нанди»).

        Нужно как фильтр ответа нейросети: «Надо», «Кого», «Куда» стоят только в
        начале реплик, поэтому именами считаться не должны (14.11.26).
        """
        out = set()
        for sent in re.split(r"(?<=[.!?…])\s+|\n+", text or ""):
            words = re.findall(r"[А-ЯЁ][а-яё\-]{1,20}", sent)
            for w in words[1:]:                 # первое слово — начало фразы
                if w not in BOOK_STOP:
                    out.add(w)
        for m in BOOK_TITLE_NAME_RE.finditer(text or ""):
            out.add(f"{m.group(1).lower().capitalize()} {m.group(2)}")
            out.add(m.group(2))
        return out

    def _book_marker_emotion(self, text):
        """Эмоция из маркера (слово в скобках) по справочнику — даже если образца нет."""
        try:
            by_stem = {self._emo_stem(lbl): lbl for lbl in EMOTION_TAB}
        except Exception:
            return ""
        for m in re.finditer(r"\(([^()]{1,40})\)", text or ""):
            word = (re.split(r"[\s,;:]+", m.group(1).strip()) or [""])[0]
            if word and self._emo_stem(word) in by_stem:
                return by_stem[self._emo_stem(word)]
        return ""

    def _book_batches(self, limit):
        """Фрагменты, сгруппированные в пакеты по лимиту модели."""
        budget = max(800, int(limit * 0.55))
        out, cur, size = [], [], 0
        for it in self.book_items:
            add = len(it.get("text") or "") + len(it.get("speaker") or "") + 3
            if cur and size + add > budget:
                out.append(cur)
                cur, size = [], 0
            cur.append(it)
            size += add
        if cur:
            out.append(cur)
        return out

    def _book_index_of(self, batch):
        """Индекс первого фрагмента пакета в общем списке (по тождеству объектов)."""
        if not batch or not self.book_items:
            return None
        first = batch[0]
        for i, it in enumerate(self.book_items):
            if it is first:
                return i
        return None

    def _book_text_without_name(self, txt, keep=""):
        """Убрать из фразы продублированное имя говорящего.

        В «Книге по голосам» имя персонажа живёт в своём столбце, а в тексте
        реплики его быть не должно. При разметке эмоций модель иногда снова
        пишет «Иван: фраза» или «(радость) Иван: фраза» — снимаем префикс,
        сам текст реплики не меняем (Ярослав 18.11.26: в 1.9 такого не было)."""
        t = (txt or "").lstrip()
        known = set(getattr(self, "book_cast", {}) or {})
        if keep:
            known.add(keep)
        for _ in range(2):
            m = re.match(r"^\(([^()]{1,40})\)\s+", t)
            lead = f"({m.group(1)}) " if m else ""
            rest = t[m.end():] if m else t
            mn = re.match(r"^([А-ЯЁ][а-яё\-]{1,20}(?:\s+[А-ЯЁ][а-яё\-]{1,20})?)\s*:\s*", rest)
            if mn and (mn.group(1) in known or mn.group(1) == keep
                       or mn.group(1) in ("Имя", "Персонаж", "Герой", "Реплика", "Голос")):
                t = lead + rest[mn.end():]
                continue
            break
        return t.strip()

    def _book_apply_analysis(self, batch, out):
        """Влить ответ модели в пакет фрагментов, не теряя имена персонажей."""
        raw_lines = [l.strip() for l in (out or "").split("\n") if l.strip()]
        new = [(s, t) for s, t in self._book_parse_text(out or "") if (t or "").strip()]
        if not new:
            print("⚠️ Пустой ответ модели — пакет не тронут")
            return False
        if len(new) == len(batch):
            for it, (_spk, txt) in zip(batch, new):
                # имя остаётся НАШИМ — разметка не слетает; если модель продублировала
                # говорящего внутри фразы («(радость) Иван: …»), снимаем префикс
                it["text"] = self._book_text_without_name(txt, it.get("speaker") or "")
            return True
        # число строк изменилось (сокращение, объединение) — верим только реальной разметке:
        # строки БЕЗ «Имя:» мы сами подписываем «Автор», это не считается разметкой модели
        named = sum(1 for l in raw_lines
                    if ":" in l and self._book_name_like(l.split(":", 1)[0]))
        start = self._book_index_of(batch)
        if start is not None and named >= 0.6 * len(raw_lines):
            print(f"⚠️ Пакет: {len(batch)} фрагм. → {len(new)} строк, беру имена модели")
            repl = []
            for spk, txt in new:
                if not (spk in self.book_cast or self._book_name_like(spk)):
                    spk = batch[0].get("speaker") or self.BOOK_AUTHOR
                repl.append({"speaker": spk,
                             "text": self._book_text_without_name(txt, spk)})
            self.book_items[start:start + len(batch)] = repl
            return True
        print(f"⚠️ Пакет не применён: модель не сохранила разметку "
              f"({len(batch)} фрагм. → {len(new)} строк, с именем {named})")
        return False

    def _book_analyze_start(self, llm_name):
        actual = self.llm_display.get(llm_name, llm_name)
        path = self.llm_models.get(actual)
        if not path or not os.path.exists(path):
            messagebox.showwarning(_tr("Внимание"),
                                   f"Файл модели не найден: {path}")
            return
        if not self.book_items:
            return
        self.cancel_event.clear()
        self._last_pct = -1
        self.is_processing = True
        try:
            self.btn_process.configure(state="disabled", text=_tr("Обработка…"))
        except Exception:
            pass
        self.progress_bar.stop()
        self.progress_bar.set(0)
        self.update_status(_tr("⏳ Анализ книги по фрагментам…"))
        self.save_settings()
        self._analysis_thread = threading.Thread(target=self._book_analyze_worker,
                                                 args=(llm_name, path), daemon=True)
        self._analysis_thread.start()

    def _book_analyze_worker(self, llm_name, path):
        gpu_url = None
        applied = failed = 0
        try:
            n_ctx = self.model_ctx.get(llm_name, 4096)
            limit = self.model_limits.get(llm_name, FALLBACK_CHARS)
            gpu_url = self._llm_load_for_worker(llm_name, path, n_ctx)
            instr = self.instruction_entry.get("1.0", "end-1c").strip()
            self._verbatim_mode = (self.preset_menu.get() == self.NO_PROCESS)
            emo_names = self._book_emotion_names() if self.emo_auto_var.get() else []
            if emo_names:
                instr = instr + "\n\n" + emotion_marker_rule(emo_names)
                print(f"🎭 Авто-эмоции по книге: {len(emo_names)}")
            # как в 1.11, но флаг всё же выставляем: иначе правило стиля запрещает
            # скобки и модель не ставит ни одного маркера
            self._emo_markers_on = bool(emo_names)
            ratio = self._preset_ratio(self.preset_menu.get())
            batches = self._book_batches(limit)
            total = len(batches)
            print(f"📖 Анализ книги: {len(self.book_items)} фрагм. → {total} пакетов")
            for k, batch in enumerate(batches):
                if self.cancel_event.is_set():
                    raise Cancelled()
                self._safe_ui(lambda k=k, n=total: self.set_progress(
                    int(k * 95 / max(1, n)) + 3, f"Фрагменты {k + 1}/{n}"))
                text = self._book_render([(it.get("speaker"), it.get("text")) for it in batch])
                instr_i = instr + self.BOOK_KEEP_RULE
                if k == 0:
                    _flog("книга: эмоций в промпте "
                          f"{len(emo_names)}" + (f" ({', '.join(emo_names[:10])})" if emo_names else "")
                          + " | промпт: " + instr_i.replace("\n", " ")[:420])
                if ratio:
                    tgt = max(60, int(len(text) * ratio))
                    instr_i += (f"\n\nОГРАНИЧЕНИЕ ОБЪЁМА: от {int(tgt * 0.8)} до {tgt} знаков.")
                try:
                    out = self.summarize_text(text, instr_i, server_url=gpu_url,
                                              expected_chars=int(len(text) * (ratio or 1.0)))
                except Exception as e:
                    print(f"⚠️ Пакет {k + 1}: {e}")
                    failed += len(batch)
                    continue
                if self._book_apply_analysis(batch, out):
                    applied += len(batch)
                else:
                    failed += len(batch)
            self._book_analyze_summary = (applied, failed, len(self.book_items))
            self._safe_ui(lambda: self._book_analyze_done(None))
        except Cancelled:
            self._safe_ui(lambda: self._book_analyze_done("cancel"))
        except Exception as e:
            msg = str(e)
            self._safe_ui(lambda: self._book_analyze_done(msg))
        finally:
            if gpu_url:
                try:
                    self._stop_gpu_server()
                    print("🧹 Видеопамять освобождена после анализа книги")
                except Exception:
                    pass

    def _book_analyze_done(self, err):
        try:
            self.is_processing = False
            self.btn_process.configure(state="normal", text=_tr("Запустить анализ"))
            self.progress_bar.stop()
        except Exception:
            pass
        if err == "cancel":
            self.update_status(_tr("⏹ Анализ отменён"))
        elif err:
            self.update_status("❌ Ошибка анализа")
            messagebox.showerror(_tr("Анализ"), err)
        else:
            self.set_progress(100, "Готово")
            applied, failed, _n = getattr(self, "_book_analyze_summary", (0, 0, 0))
            if UI_LANG == "en":
                self.update_status(f"✅ Analysis done: {applied} fragments"
                                   + (f", {failed} kept as is" if failed else ""))
            else:
                self.update_status(f"✅ Анализ завершён: фрагментов {applied}"
                                   + (f", без изменений {failed}" if failed else ""))
        self._book_render_view()
        self._book_refresh_panel(self._book_names())
        self._emo_markers_on = False      # правило стиля — только на время разметки
        if not err and self.auto_play_var.get() and not self.cancel_event.is_set():
            self.after(300, self.play_result)

    def _restore_source(self):
        if self._last_source:
            self._set_box_text(self._last_source, generated=False)
            self.update_status("↩ Возвращён исходный текст")
            if getattr(self, "book_mode", False) and self.book_items:
                self.book_source = self._last_source
                self.after(60, lambda: self._book_apply_split(fresh=True, src=self._last_source))

    def _paste_widget(self, widget, event=None):
        text = self._clip_text()
        if text:
            self._insert_replacing_selection(widget, text)
        return "break"

    @staticmethod
    def _insert_replacing_selection(widget, text):
        """Вставка в поле: если что-то выделено — заменить выделенное, а не дописать в конец."""
        inner = getattr(widget, "_textbox", None) or getattr(widget, "_entry", None) or widget
        start = None
        try:
            start = inner.index("sel.first")
        except Exception:
            start = None
        if start is not None:
            try:
                inner.delete("sel.first", "sel.last")
                inner.insert(start, text)
                try:
                    inner.mark_set("insert", f"{start}+{len(text)}c")
                    inner.see("insert")
                except Exception:
                    pass
                return
            except Exception:
                pass
        try:
            widget.insert("insert", text)
        except Exception:
            try:
                widget.insert("end", text)
            except Exception:
                pass

    def _insert_result(self, text):
        if self._placeholder_active:
            self._hide_placeholder()
        self._insert_replacing_selection(self.result_box, self._break_long_lines(text))
        self._refresh_chapters_count()   # «по главам»: показать число глав (13.11.26)
        self._result_is_generated = False
        self.box_is_source = bool(self.result_box.get("1.0", "end-1c").strip())
        self._update_char_count()

    def _paste_result(self, event=None):
        text = self._clip_text()
        if text:
            self._insert_result(text)
        return "break"

    def _url_select_all(self, event):
        try:
            self.url_entry._entry.after(0, lambda: self.url_entry._entry.select_range(0, "end"))
        except Exception:
            pass

    def create_section_header(self, parent, text, row):
        ctk.CTkLabel(parent, text=text, font=FONT_SUBHEADER, text_color=COLOR_HEAD, anchor="w").grid(row=row, column=0,
                                                                                                     padx=20,
                                                                                                     pady=(15, 5),
                                                                                                     sticky="w")
        ctk.CTkFrame(parent, height=2, fg_color=COLOR_BORDER).grid(row=row + 1, column=0, padx=20, pady=(0, 8),
                                                                   sticky="ew")

    def create_modern_combo(self, parent, label_text, row, command=None, width=None):
        ctk.CTkLabel(parent, text=label_text, font=FONT_NORMAL, text_color=COLOR_TEXT_MAIN, anchor="w").grid(row=row,
                                                                                                             column=0,
                                                                                                             padx=20,
                                                                                                             pady=(5,
                                                                                                                   5),
                                                                                                             sticky="w")
        kwargs = {"values": [], "state": "readonly", "font": FONT_NORMAL, "command": command}
        if width:
            kwargs["width"] = width
        combo = ctk.CTkComboBox(parent, **kwargs)
        combo.grid(row=row + 1, column=0, padx=20, pady=5, sticky="ew")
        combo.configure(fg_color=COLOR_CARD2, dropdown_fg_color=COLOR_CARD2,
                        button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                        dropdown_hover_color=COLOR_SELECT,
                        border_width=1, border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN)
        self._attach_combo_hover(combo)
        return combo

    # ================= КОНТЕКСТ =================

    def _probe_model(self, disp):
        if not disp:
            return
        if disp in self.model_meta:
            self.refresh_model_info()
            return
        actual = self.llm_display.get(disp, disp)
        path = self.llm_models.get(actual)
        if not path:
            return

        def work():
            ctx, kv, kvfix = None, 131072, 0
            md = _gguf_raw_meta(path)           # заголовок GGUF: читаем без ggml
            arch = md.get("general.architecture")
            if arch:
                try:
                    ctx = int(md[arch + ".context_length"])
                except Exception:
                    ctx = None
                kv, kvfix = _gguf_kv_est(md)    # точная формула по размерности KV
            if not ctx or ctx <= 0:
                try:                            # запасной путь — llama_cpp
                    m = Llama(model_path=path, vocab_only=True, verbose=False)
                    try:
                        ctx = int(m.n_ctx_train())
                    except Exception:
                        ctx = None
                    if not ctx or ctx <= 0:
                        for key in list(m.metadata or {}):
                            if str(key).endswith("context_length"):
                                try:
                                    ctx = int(m.metadata[key])
                                except Exception:
                                    continue
                                break
                except Exception as e:
                    print(f"⚠️ Не удалось прочитать метаданные: {e}")
            if not ctx or ctx <= 0:
                ctx = 4096
            try:
                fsize = os.path.getsize(path)
            except Exception:
                fsize = 0

            self.model_meta[disp] = {"ctx": ctx, "kv": kv, "kvfix": kvfix,
                                     "file_size": fsize}
            print(f"📐 {disp}: родной контекст {ctx} токенов")
            self.after(0, self.refresh_model_info)

        threading.Thread(target=work, daemon=True).start()

    def refresh_model_info(self):
        disp = self.llm_combo.get()
        meta = self.model_meta.get(disp)
        if not meta:
            self.llm_limit_label.configure(text="…", text_color=COLOR_TEXT_SEC)
            return

        native = min(meta["ctx"], 262144)  # ограничение слайдера
        self.ctx_slider.configure(from_=MIN_CTX, to=native, number_of_steps=native - MIN_CTX)

        chosen = self.ctx_choices.get(self._actual_llm())
        # значение из поля может быть БОЛЬШЕ родного контекста — не обрезаем его;
        # ползунок физически упирается в свой максимум (CTkSlider.set клипует сам)
        used = int(chosen) if chosen else native
        used = max(MIN_CTX, used)
        self.ctx_slider.set(min(used, native))

        try:
            if self.ctx_entry.focus_get() != self.ctx_entry._entry:
                self.ctx_entry.delete(0, "end")
                self.ctx_entry.insert(0, f"{used:,}".replace(",", " "))
        except Exception:
            self.ctx_entry.delete(0, "end")
            self.ctx_entry.insert(0, f"{used:,}".replace(",", " "))

        chars = max(2000, int((used - 800) * 1.8))
        # «Чанки» (17.11.26, формула Ярослава: «делим на 2 чанка — поддерживаемый
        # контекст увеличивается в 2 раза»). В модель грузится ОДНА часть за раз,
        # поэтому лимит на часть остаётся прежним (chars = model_limits), а общий
        # объём текста, который можно разобрать, растёт пропорционально частям.
        try:
            chunks_on, chunks_n = self._chunks_settings()
        except Exception:
            chunks_on, chunks_n = False, 1
        parts = max(1, int(chunks_n)) if chunks_on else 1
        if chunks_on and self._chapters_setting():
            try:
                k = self._chapters_count_now()
                if k:
                    parts = max(1, int(k))
            except Exception:
                pass
        chars_total = chars * parts
        self.model_ctx[disp] = used
        self.model_limits[disp] = chars

        weights = meta["file_size"]
        kvn = meta["kv"] * used + meta.get("kvfix", 0)   # KV-кэш выбранного контекста
        gib = lambda b: b / (1024 ** 3)
        free_v, vram = None, None
        if self.llm_gpu_var.get():
            # режим «видеокарта»: веса и KV-кэш живут в видеопамяти (весы могут
            # оставаться частично в отображённом файле), в ОЗУ — служебная часть
            vram = weights + kvn + int(0.30 * 2**30)
            ram = int(0.75 * 2**30) + weights * 0.55 + kvn * 0.25
            if parts > 1:
                txt = _tr(f"{used:,} ток. ×{parts} · ≈{chars_total:,} зн. · VRAM ≈ {gib(vram):.1f} · ОЗУ ≈ {gib(ram):.1f} ГБ")
            else:
                txt = _tr(f"{used:,} ток. (≈{chars:,} зн.) · VRAM ≈ {gib(vram):.1f} · ОЗУ ≈ {gib(ram):.1f} ГБ")
            gu, gt = self._gpu_mem_probe()
            if gu is not None and gt:
                free_v = gt - gu
        else:
            # режим «процессор»: всё — и веса, и кэш — лежит в системной ОЗУ
            ram = weights * 1.05 + kvn + int(0.35 * 2**30)
            if parts > 1:
                txt = _tr(f"{used:,} ток. ×{parts} · ≈{chars_total:,} зн. · ОЗУ ≈ {gib(ram):.1f} ГБ")
            else:
                txt = _tr(f"{used:,} ток. (≈{chars:,} зн.) · ОЗУ ≈ {gib(ram):.1f} ГБ")

        rt, ra = self._sys_mem_info()
        known = bool(ra) or free_v is not None
        ok = True
        if ra:
            ok = ok and ram <= ra
        if free_v is not None:
            ok = ok and (vram or 0) <= free_v
        color = (COLOR_GREEN if ok else COLOR_RED) if known else COLOR_TEXT_SEC
        self.llm_limit_label.configure(text=txt.replace(",", " "), text_color=color)
        self._update_ram_label()

    def _on_ctx_slider(self, value):
        disp = self.llm_combo.get()
        if disp not in self.model_meta:
            return
        used = int(round(value))
        self.ctx_choices[self._actual_llm()] = str(used)
        self.refresh_model_info()
        self.save_settings()

    def _apply_ctx_exact(self):
        disp = self.llm_combo.get()
        meta = self.model_meta.get(disp)
        if not meta:
            return
        try:
            v = int(re.sub(r"\s+", "", self.ctx_entry.get()))
        except Exception:
            return
        # сверху не ограничиваем: можно ввести любое число больше родного контекста
        v = max(MIN_CTX, v)
        self.ctx_choices[self._actual_llm()] = str(v)
        self.refresh_model_info()
        self.save_settings()
        self.update_status(f"Контекст: {v:,} токенов".replace(",", " "))

    def _on_rate_slider(self, value):
        self.speech_rate = round(value, 1)
        self.rate_label.configure(text=f"×{self.speech_rate:.1f}")
        self.save_settings()

    def set_progress(self, pct, label):
        pct = int(max(0, min(100, pct)))
        if self._last_pct != pct:
            self._last_pct = pct
            self.update_status(f"{_tr(label)} {pct}%")
        try:
            self.progress_bar.stop()          # выключаем «бегущую» анимацию
            self.progress_bar.set(pct / 100)  # показываем реальную долю
        except Exception:
            pass

    # ================= ВСТАВКА =================

    def _url_paste(self, event=None):
        self.paste_url()
        return "break"

    def paste_url(self):
        text = self._clip_text().strip()
        if text:
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, text)
            self.update_status("✅ Ссылка вставлена")
        else:
            self.update_status("Буфер обмена пуст")

    def paste_own_text(self):
        text = self._clip_text().strip()
        if not text:
            messagebox.showinfo("Буфер обмена", "Буфер пуст. Скопируйте текст для озвучки.")
            return
        self._put_source_text(text, "текст из буфера")

    def _put_source_text(self, text, name):
        self._last_source = text
        self._set_box_text(text, generated=False)
        self.update_status(f"✅ Вставлено: {name[:40]}. Анализ пойдёт по этому тексту.")
        # режим «Книга по голосам»: вставленную книгу сразу размечаем по персонажам.
        # ВАЖНО: источник разметки — именно этот текст (иначе после «Вся книга целиком»
        # выбор одной главы размечал бы старую книгу из book_source).
        if getattr(self, "book_mode", False):
            self._book_switch_key(getattr(self, "_pending_key", "") or name)
            self.book_source = text
            if (text or "").strip():
                # размечаем ЛЮБОЙ непустой текст: короткая глава раньше не размечалась
                # (был порог 200 знаков), и в списке оставались фрагменты прежней книги
                if len(text) <= 20000:
                    self._book_apply_split(fresh=True, src=text)
                else:
                    self.after(10, lambda: self._book_apply_split(fresh=True, src=text))

    # ============= ФАЙЛЫ PDF/DOC/MD/FB2/EPUB/RTF/HTML =============

    def insert_file(self):
        path = filedialog.askopenfilename(
            title="Выберите файл (pdf, docx, epub, fb2, rtf, html, txt, md)",
            filetypes=[("Документы", "*.pdf *.docx *.doc *.txt *.md *.fb2 *.epub *.rtf *.html *.htm"), ("All files", "*.*")])
        if not path:
            return
        self.insert_path(path)

    def insert_path(self, path):
        """Загрузить документ в поле текста: кнопка «Файл» и перетаскивание."""
        ext = os.path.splitext(path)[1].lower()
        src_name = None
        # ключ книги для памяти голосов: имя файла, у fb2/epub — название книги
        self._pending_key = os.path.basename(path)
        try:
            if ext == ".pdf":
                if not PYPDF_AVAILABLE:
                    raise Exception("Установите: pip install pypdf")
                reader = PdfReader(path)
                text = "\n".join(p.extract_text() or "" for p in reader.pages)
                articles = self._segment_articles(text)
                if len(articles) > 2:
                    PdfArticlesDialog(self, articles, self._pick_article)
                    return
            elif ext == ".docx":
                if not DOCX_AVAILABLE:
                    raise Exception("Установите: pip install python-docx")
                text = "\n".join(p.text for p in Document(path).paragraphs)
            elif ext == ".doc":
                raise Exception("Старый формат .doc не поддерживается.\nСохраните документ как .docx.")
            elif ext == ".md":
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = self._clean_markdown(f.read())
            elif ext in (".fb2", ".epub"):
                chapters, book_title = (self._parse_fb2 if ext == ".fb2" else self._parse_epub)(path)
                if not chapters:
                    raise Exception("В файле EPUB не найдено текста глав." if ext == ".epub" else "В файле FB2 не найдено текста глав.")
                self._pending_key = book_title or os.path.basename(path)
                if len(chapters) > 2:
                    self._book_dialog(chapters, book_title, path)
                    return
                text = "\n\n".join(c["text"] for c in chapters).strip()
                src_name = book_title or os.path.basename(path)
            elif ext == ".rtf":
                text = self._rtf_to_text(path)
            elif ext in (".html", ".htm"):
                text = self._html_to_text(path)
            else:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()

            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            if len(text) < 100:
                raise Exception("В файле не найден текст (возможно, скан без текстового слоя).")
            self._put_source_text(text, src_name or os.path.basename(path))
        except Exception as e:
            messagebox.showerror("Файл", str(e))

    def _pick_article(self, article):
        self._put_source_text(article["text"], article["title"])

    # ---------------- ПЕРЕТАСКИВАНИЕ ФАЙЛОВ В ПОЛЕ ТЕКСТА ----------------

    def _dnd_attach(self, widget):
        """Разрешает бросить файл в виджет — он откроется как документ."""
        if not _DND_OK:
            return
        try:
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self._on_file_drop)
        except Exception:
            pass

    def _on_file_drop(self, event):
        """Бросили файл(ы) в поле источника — грузим первый поддерживаемый."""
        try:
            paths = self.tk.splitlist(event.data)
        except Exception:
            paths = [str(getattr(event, "data", "") or "").strip()]
        for p in paths:
            p = p.strip()
            if p and os.path.isfile(p):
                self.insert_path(p)
                return

    # ---------------- видео: YouTube / Rutube / VK ----------------
    _YT_HOSTS = ("youtube.com", "youtu.be", "m.youtube.com", "www.youtube.com",
                 "music.youtube.com", "youtube-nocookie.com")

    def _video_kind(self, url):
        """Видеоссылка? -> (платформа, id/ссылка), иначе None."""
        try:
            from urllib.parse import urlparse, parse_qs
            p = urlparse(url if "://" in url else "https://" + url)
            host = (p.netloc or "").lower()
            if any(host == h or host.endswith("." + h) for h in self._YT_HOSTS):
                vid = (parse_qs(p.query).get("v") or [None])[0]
                if not vid:
                    m = re.match(r"^/(?:shorts|live|embed|v)/([A-Za-z0-9_-]{6,20})", p.path)
                    if m: vid = m.group(1)
                if not vid and "youtu.be" in host:
                    vid = p.path.strip("/").split("/")[0]
                if vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                    return ("youtube", vid)
            elif "rutube" in host:
                m = re.search(r"/(?:video|embed|play)/([a-f0-9]{32})", p.path)
                if m: return ("rutube", m.group(1))
            elif any(s in host for s in ("vk.com", "vkvideo.ru", "vk.ru")):
                if re.search(r"/(video-?\d+_\d+|clip-?\d+_\d+)", p.path):
                    return ("vk", url)
        except Exception:
            pass
        return None

    def _ask_choice(self, title, subtitle, labels):
        """Модальный выбор одной строки из списка; None — отмена."""
        box = ctk.CTkToplevel(self)
        box.title(title); box.geometry("480x430"); box.transient(self); box.grab_set()
        _center_on_parent(box)
        self.after(0, lambda: _apply_lang(box))
        _apply_dialog_icon(box)
        box.configure(fg_color=COLOR_BG)
        body = ctk.CTkFrame(box, fg_color=COLOR_PANEL, corner_radius=R_PANEL,
                            border_width=1, border_color=COLOR_BORDER)
        body.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(body, text=title, font=(FONT_FAMILY, 16, "bold"),
                     text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=18, pady=(16, 2))
        ctk.CTkLabel(body, text=subtitle, font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                     anchor="w").pack(fill="x", padx=18, pady=(0, 10))
        scroll = ctk.CTkScrollableFrame(body, fg_color=COLOR_CARD, corner_radius=4,
                                        border_width=1, border_color=COLOR_BORDER,
                                        scrollbar_button_color=COLOR_BORDER)
        scroll.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        result = {"i": None}
        for i, lab in enumerate(labels):
            ctk.CTkButton(scroll, text=lab[:110], anchor="w", height=34, corner_radius=3,
                          fg_color="transparent", hover_color=COLOR_ACCENT_SOFT,
                          text_color=COLOR_TEXT_MAIN, font=FONT_SMALL,
                          command=lambda i=i: (result.update(i=i), box.destroy())).pack(fill="x", pady=2)
        ctk.CTkButton(body, text="Отмена", height=30, width=120, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_SEC, font=FONT_SMALL,
                      command=box.destroy).pack(pady=(0, 12))
        self.wait_window(box)
        return result["i"]

    def _fetch_video_transcript(self, kind, ident):
        """Текст субтитров видео -> (text, title). Отмена выбора -> _SubCancelled."""
        if kind == "youtube":
            return self._youtube_transcript(ident)
        if kind == "rutube":
            return self._rutube_transcript(ident)
        return self._ytdlp_transcript(ident, "ВК")

    def _youtube_title(self, vid):
        try:
            r = requests.get("https://www.youtube.com/oembed",
                             params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"},
                             timeout=10)
            if r.ok: return (r.json().get("title") or "").strip()
        except Exception:
            pass
        return ""

    def _youtube_transcript(self, vid):
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
        except ImportError:
            raise Exception("Не найден модуль youtube-transcript-api. "
                            "Установите: pip install youtube-transcript-api")
        try:
            tracks = list(YouTubeTranscriptApi().list(vid))
        except Exception:
            raise Exception("YouTube не отдал субтитры: у видео их нет, оно приватное "
                            "или с возрастным ограничением.")
        if not tracks:
            raise Exception("У этого видео на YouTube нет субтитров.")
        uniq = {}
        for t in sorted(tracks, key=lambda t: bool(t.is_generated)):  # авторские вперёд
            uniq.setdefault(t.language_code or "?", t)
        cand = sorted(uniq.values(),
                      key=lambda t: (0 if (t.language_code or "").split("-")[0] == "ru" else 1))
        if len(cand) == 1:
            tr = cand[0]
        else:
            labels = [f"{t.language or t.language_code}" +
                      (" — автосубтитры" if t.is_generated else " — авторские") for t in cand]
            i = self._ask_choice("Субтитры — выберите язык",
                                 f"У видео {len(cand)} дорожек субтитров", labels)
            if i is None:
                raise _SubCancelled()
            tr = cand[i]
        got = tr.fetch()
        text = self._vtt_to_text("\n".join((s.text or "").strip() for s in got))
        return text, (self._youtube_title(vid) or f"YouTube {vid}")

    def _rutube_transcript(self, vid):
        try:
            r = requests.get(f"https://rutube.ru/api/play/options/{vid}/",
                             params={"no_404": "true"},
                             headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        except Exception:
            raise Exception("Rutube: сервис недоступен.")
        if not r.ok:
            raise Exception("Rutube: видео не найдено или недоступно.")
        j = r.json()
        # Rutube отдаёт субтитры в поле captions (список {code, file, format}), а не subtitles
        raw = j.get("subtitles") or j.get("captions") or {}
        items = []
        if isinstance(raw, dict):
            items = [(str(c), u) for c, u in raw.items() if isinstance(u, str) and u]
        elif isinstance(raw, list):
            items = [(str(x.get("code") or x.get("language_code") or ""),
                      x.get("file") or x.get("url") or "")
                     for x in raw if isinstance(x, dict)]
            items = [(c, u) for c, u in items if u]
        if not items:
            raise Exception("На Rutube у этого видео нет субтитров — Rutube почти не отдаёт субтитры. "
                            "Попробуйте ссылку на этот же ролик с YouTube.")
        cand = sorted(items, key=lambda it: (0 if it[0].split("-")[0] == "ru" else 1))
        if len(cand) == 1:
            code, u = cand[0]
        else:
            i = self._ask_choice("Субтитры — выберите язык",
                                 f"У видео {len(cand)} дорожки субтитров", [c for c, _ in cand])
            if i is None:
                raise _SubCancelled()
            code, u = cand[i]
        rr = requests.get(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                                 "AppleWebKit/537.36 (KHTML, like Gecko) "
                                                 "Chrome/131.0.0.0 Safari/537.36"}, timeout=20)
        txt = rr.content.decode("utf-8", "replace")
        return self._vtt_to_text(txt), (j.get("title") or f"Rutube {vid[:8]}")

    def _ytdlp_transcript(self, url, platform="ВК"):
        try:
            import yt_dlp
        except ImportError:
            raise Exception(f"Для {platform} нужен модуль yt-dlp. Установите: pip install yt-dlp")
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True,
                                   "socket_timeout": 25, "noplaylist": True}) as ydl:
                info = ydl.extract_info(url, download=False)
        except Exception:
            raise Exception(f"{platform}: не удалось получить данные видео — ссылка неверная, "
                            "ролик приватный или сервис недоступен.")
        if info.get("_type") == "playlist":
            info = (info.get("entries") or [{}])[0] or {}
        pool = info.get("subtitles") or info.get("automatic_captions") or {}

        def pick_fmt(fmts):
            for ext in ("vtt", "srv3", "srv1", "ttml"):
                for f in fmts:
                    if f.get("ext") == ext or f.get("format_id") == ext:
                        return f.get("url")
            return (fmts[0].get("url") if fmts else None)

        items = []
        for code, fmts in pool.items():
            if code in ("live_chat", "json3"): continue
            u = pick_fmt(fmts or [])
            if u: items.append((str(code), u))
        if not items:
            raise Exception(f"На {platform} у этого видео нет доступных субтитров. "
                            "Попробуйте ссылку на этот же ролик с YouTube.")
        cand = sorted(items, key=lambda it: (0 if it[0].split("-")[0] == "ru" else 1))[:12]
        if len(cand) == 1:
            code, u = cand[0]
        else:
            i = self._ask_choice("Субтитры — выберите язык",
                                 f"У видео {len(cand)} дорожек субтитров", [c for c, _ in cand])
            if i is None:
                raise _SubCancelled()
            code, u = cand[i]
        try:
            # VK-CDN (okcdn) отдаёт 400 на короткий User-Agent — нужен полноценный браузерный
            hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                   "Referer": "https://vkvideo.ru/"}
            rr = requests.get(u, headers=hdr, timeout=30)
            txt = rr.content.decode("utf-8", "replace")  # VK не пишет charset в content-type
        except Exception:
            raise Exception(f"{platform}: не удалось скачать файл субтитров.")
        return self._vtt_to_text(txt), (info.get("title") or platform)

    def _vtt_to_text(self, raw):
        """WebVTT / SRV3 / список реплик -> чистый текст с дедупликацией бегущих строк."""
        raw = (raw or "").replace("\r\n", "\n").replace("\r", "\n")
        if re.search(r"<(?:transcript|tt|webvtt)[ >]", raw[:500], re.I):
            raw = re.sub(r"<[^>]+>", "\n", raw)
        out, prev = [], None
        for ln in raw.split("\n"):
            ln = re.sub(r"<[^>]+>", "", ln).strip()
            if not ln or "-->" in ln or re.fullmatch(r"\d+", ln): continue
            if ln == "WEBVTT" or ln.split(" ")[0] in ("Kind:", "Language:", "NOTE", "STYLE", "region") \
                    or ln.startswith(("/*", "}", "region ")):
                continue
            if prev is not None:
                if ln == prev: continue
                if ln.startswith(prev):
                    tail = ln[len(prev):].strip()
                    if tail:
                        out.append(tail); prev = ln
                    continue
            out.append(ln); prev = ln
        return re.sub(r"\s{2,}", " ", " ".join(out)).strip()

    def _clean_markdown(self, text):
        """Markdown в обычный текст для озвучки: разметка убрана, текст (и код) остались."""
        text = re.sub(r"^\s*(?:```|~~~)[^\n]*$", "", text, flags=re.M)          # строки-ограничители код-блоков
        text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)               # картинки -> подпись
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)                # ссылки -> текст ссылки
        text = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", text)              # ссылки по сноскам
        text = re.sub(r"^[ \t]{0,3}#{1,6}[ \t]+", "", text, flags=re.M)        # заголовки
        text = re.sub(r"^[ \t]*(?:[-*_][ \t]*){3,}[ \t]*$", "", text, flags=re.M)  # разделители ---
        text = re.sub(r"^[ \t]*\|?[ \t:|-]*-{2,}[ \t:|-]*\|?[ \t]*$", "", text, flags=re.M)  # строка |---|---|
        text = re.sub(r"^[ \t]*\|(.*)\|[ \t]*$",
                      lambda m: "  ".join(c.strip() for c in m.group(1).split("|") if c.strip()),
                      text, flags=re.M)                                          # таблица -> строки слов
        text = re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.M)                 # цитаты
        text = re.sub(r"^([ \t]*)[-*+][ \t]+", r"\1", text, flags=re.M)       # маркеры списков
        text = re.sub(r"^([ \t]*)\d{1,3}[.)][ \t]+", r"\1", text, flags=re.M)  # нумерованные списки
        text = re.sub(r"`([^`\n]+)`", r"\1", text)                             # инлайн-код
        text = re.sub(r"<(https?://[^>\s]+)>", r"\1", text)                    # авто-ссылки <url>
        text = re.sub(r"\*\*\*(.+?)\*\*\*", r"\1", text)
        text = re.sub(r"___(.+?)___", r"\1", text)
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
        text = re.sub(r"__(.+?)__", r"\1", text)
        text = re.sub(r"~~(.+?)~~", r"\1", text)
        text = re.sub(r"(?<!\w)\*(?=\S)(.+?)(?<=\S)\*(?!\w)", r"\1", text)
        text = re.sub(r"(?<!\w)_(?=\S)(.+?)(?<=\S)_(?!\w)", r"\1", text)
        return text

    def _parse_fb2(self, path):
        """FB2 -> (главы [{"title","text"}], заголовок книги). Только <body>: без аннотаций, эпиграфов и сносок."""
        try:
            with open(path, "rb") as f:
                raw = f.read()
            # защитный разбор: обычный FB2 не содержит DTD/сущностей — их присутствие признак вредоносного XML (XXE, billion laughs)
            head = raw[:4096] + raw[-4096:] if len(raw) > 8192 else raw
            if re.search(rb"(?i)<!(DOCTYPE|ENTITY)", head) or re.search(rb"(?i)<!ENTITY", raw):
                raise Exception("Файл FB2 повреждён: ошибка разбора XML.")
            root = ET.fromstring(raw)
        except ET.ParseError:
            raise Exception("Файл FB2 повреждён: ошибка разбора XML.")

        def loc(el):
            return el.tag.split("}")[-1].lower()

        def flat(el):
            return re.sub(r"\s+", " ", "".join(el.itertext())).strip()

        book_title = ""
        for el in root:
            if loc(el) != "description":
                continue
            for ti in el:                                  # description -> title-info -> book-title
                if loc(ti) != "title-info":
                    continue
                for t in ti:
                    if loc(t) == "book-title":
                        book_title = flat(t)

        def own_text(sec, skip_title=False, fold_sections=True):
            parts = []
            for el in sec:
                tag = loc(el)
                if tag == "section":
                    if not fold_sections:                  # для body: разделы считаются главами отдельно
                        continue
                                                           # подраздел -> его заголовок + текст внутрь главы
                    t = next((x for x in el if loc(x) == "title"), None)
                    sub = flat(t) if t is not None else ""
                    sub_txt = own_text(el, skip_title=True)
                    if sub_txt:
                        parts.append((sub + "\n\n" + sub_txt) if sub else sub_txt)
                    continue
                if tag == "epigraph" or (skip_title and tag == "title"):
                    continue
                if tag == "empty-line":
                    parts.append("")
                    continue
                t = flat(el)
                if t:
                    parts.append(t)
            return "\n".join(parts).strip()

        def sec_title(sec):
            t = next((x for x in sec if loc(x) == "title"), None)
            return flat(t) if t is not None else ""

        def collect(sec, parent=""):
            """Секция-лист = глава; промежуточная (книга/часть) разворачивается в главы.

            У многих fb2 вся книга лежит в ОДНОЙ внешней <section>, а главы —
            вложенные в неё: раньше такая книга считалась одной главой, и выбор
            глав не предлагался (фикс 14.11.26, книга «Лоскутушка из Страны Оз»)."""
            title = sec_title(sec)
            subs = [s for s in sec if loc(s) == "section"]
            if subs:
                out = []
                own = own_text(sec, skip_title=True, fold_sections=False).strip()
                if len(own) >= 50:                 # текст прямо в части — как отдельная глава
                    tt = title or parent
                    out.append({"title": tt, "text": (tt + "\n\n" + own) if tt else own})
                for s in subs:
                    out.extend(collect(s, title or parent))
                return out
            txt = own_text(sec, skip_title=True).strip()
            if len(txt) < 50:
                return []
            tt = title or parent
            return [{"title": tt, "text": (tt + "\n\n" + txt) if tt else txt}]

        chapters = []
        for body in [el for el in root if loc(el) == "body"]:
            secs = [s for s in body if loc(s) == "section"]
            has_secs = bool(secs)
            # преамбула level-body (автор, реклама библиотеки) берётся только если разделов нет вовсе
            intro = "" if has_secs else own_text(body, fold_sections=False)
            if len(intro) >= 100:
                chapters.append({"title": "", "text": intro})
            for sec in secs:
                chapters.extend(collect(sec))
        for i, c in enumerate(chapters, 1):
            if not c["title"]:
                c["title"] = f"Глава {i}"
        return chapters, book_title


    def _chapter_marked(self, c):
        """Глава со служебной меткой заголовка «[[Заголовок]]»: по ней чанки
        режутся по главам, когда включена галочка «по главам» (10.11.26).
        Метка встаёт ВМЕСТО строки заголовка в тексте главы: парсеры FB2/EPUB
        кладут название и в начало главы, поэтому метка рядом с ним давала бы
        название дважды — и на экране, и в озвучке (просьба Ярослава 10.11.26).
        В анализ и озвучку метка не уходит — её снимает _unmark_chapters."""
        t = re.sub(r"[\[\]]", "", (c.get("title") or "")).strip()[:120]
        body = (c.get("text") or "").strip()
        if not t:
            return body

        def norm(s):
            return re.sub(r"[\s\.:;,!?—–\-]+", " ", s or "").strip().lower()

        lines = body.split("\n")
        i = 0
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i < len(lines) and norm(lines[i]) == norm(t):        # заголовок строкой
            rest = "\n".join(lines[i + 1:]).strip()
            return f"[[{t}]]\n\n{rest}" if rest else f"[[{t}]]"
        if norm(body).startswith(norm(t)):                      # заголовок встроен в текст
            return f"[[{t}]]\n\n{body[len(t):].strip()}"
        return f"[[{t}]]\n\n{body}"

    def _book_dialog(self, chapters, book_title, path):
        """Диалог выбора глав для книг (FB2/EPUB): вся книга целиком или одна глава."""
        base = book_title or os.path.basename(path)
        whole = "\n\n".join(self._chapter_marked(c) for c in chapters).strip()
        items = [{"title": "📖 Вся книга целиком", "text": whole, "name": base}]
        for i, c in enumerate(chapters, 1):
            t = c["title"]
            lab = t if re.match(r"^(\d+[.)\s]|глав[аы]\b)", t, re.I) else f"{i}. {t}"
            items.append({"title": lab, "text": c["text"], "name": f"{base} — {t}"})
        PdfArticlesDialog(self, items, lambda a: self._put_source_text(a["text"], a["name"]),
                          win_title="Главы книги",
                          count_text=f"Найдено глав: {len(chapters)}")

    def _parse_epub(self, path):
        """EPUB -> (главы [{"title","text"}], заголовок книги); главы в порядке spine, навигация пропущена."""
        from urllib.parse import unquote
        try:
            z = zipfile.ZipFile(path)
        except Exception:
            raise Exception("Файл EPUB повреждён: не читается ZIP-контейнер.")
        try:
            cont = z.read("META-INF/container.xml").decode("utf-8", "ignore")
        except KeyError:
            raise Exception("Файл EPUB повреждён: не найден контейнер.")
        m = re.search(r'full-path="([^"]+)"', cont)
        if not m:
            raise Exception("Файл EPUB повреждён: не найден контейнер.")
        opf_name = unquote(m.group(1)).lstrip("/")
        opf_dir = opf_name.rsplit("/", 1)[0] if "/" in opf_name else ""
        try:
            opf_bytes = z.read(opf_name)
            if re.search(rb"(?i)<!(DOCTYPE|ENTITY)", opf_bytes):   # как в FB2: чистый OPF без DTD/сущностей
                raise Exception("Файл EPUB повреждён: ошибка разбора OPF.")
            opf = ET.fromstring(opf_bytes)
        except ET.ParseError:
            raise Exception("Файл EPUB повреждён: ошибка разбора OPF.")

        def loc(el):
            return el.tag.split("}")[-1].lower()

        book_title = ""
        manifest, spine = {}, []
        for el in opf.iter():
            tag = loc(el)
            if tag == "title":
                if not book_title:
                    book_title = (el.text or "").strip()
            elif tag == "item":
                manifest[el.get("id")] = (el.get("href") or "", (el.get("properties") or ""))
            elif tag == "itemref":
                spine.append(el.get("idref") or "")

        chapters = []
        for rid in spine:
            href, props = manifest.get(rid, ("", ""))
            href = unquote(href)
            if "nav" in props.split() or not href.lower().rsplit(".", 1)[-1] in ("xhtml", "html", "htm"):
                continue
            full = (opf_dir + "/" + href.split("#")[0]) if opf_dir else href.split("#")[0]
            segs = []
            for p in full.split("/"):                       # нормализация ./ и ../ внутри архива
                if p == "..":
                    if segs:
                        segs.pop()
                elif p not in (".", ""):
                    segs.append(p)
            try:
                raw = z.read("/".join(segs))
            except KeyError:
                continue
            soup = BeautifulSoup(raw, "html.parser")
            for bad in soup(["script", "style", "head"]):
                bad.decompose()
            h = soup.find(re.compile(r"^h[1-3]$"))
            title = re.sub(r"\s+", " ", h.get_text()).strip() if h else ""
            txt = soup.get_text("\n")
            txt = re.sub(r"[ \t]+", " ", txt)
            txt = re.sub(r"\n\s*\n+", "\n\n", txt).strip()
            if len(txt) < 100:
                continue
            chapters.append({"title": title, "text": (title + "\n\n" + txt) if title else txt})
        for i, c in enumerate(chapters, 1):
            if not c["title"]:
                c["title"] = f"Глава {i}"
        return chapters, book_title

    def _rtf_to_text(self, path):
        r"""RTF -> текст: группы-приёмники {\*…}, управляемые слова/символы убраны, \'hh и \uN раскодированы."""
        with open(path, "rb") as f:
            s = f.read()
        prev = None
        while prev != s:                                   # {\* …} и известные служебные группы: шрифты, стили,
            prev = s                                       # колонтитулы, списки, картинки — всё мимо текста
            s = re.sub(rb"\{\\\*[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", b"", s)
            s = re.sub(rb"\{\\(?:fonttbl|stylesheet|info|colortbl|filetbl|listtable|listtemplate\w*|list\w*"
                       rb"|pict|shppict|nonshppict|xmlsect\w*|themedata|colorschememapping|latentstyles|datastore"
                       rb"|header\d*|footer\d*|bkmk\w+|generator|template|mmask)\b[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", b"", s)
        s = re.sub(rb"\\par[d]?\s?", b"\n", s)
        s = re.sub(rb"\\(line|nestcell|nestrow|row|cell)\d?\s?", b"\n", s)
        s = re.sub(rb"\\tab\s?", b"\t", s)
        s = re.sub(rb"\\'([0-9a-fA-F]{2})", lambda mo: bytes([int(mo.group(1), 16)]), s)

        def _u(mo):                                        # \uNNNN — юникод; байт-фолбэк после него съедается общим правилом ниже
            v = int(mo.group(1))
            if v < 0:
                v += 65536
            try:
                b = chr(v).encode("cp1251", "ignore")
            except Exception:
                b = b""
            return b or b"?"
        s = re.sub(rb"\\u(-?\d+)\s?", _u, s)
        s = re.sub(rb"\\[a-zA-Z]{1,32}\s?", b"", s)
        s = re.sub(rb"\\.", b"", s)
        s = s.replace(b"{", b"").replace(b"}", b"")
        t = s.decode("cp1251", "ignore")
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n\n", t)
        return t.strip()

    def _html_to_text(self, path):
        """HTML/HTM -> текст: скрипты/стили/теги убраны, сущности раскодированы, кодировка из meta."""
        with open(path, "rb") as f:
            raw = f.read()
        enc = "utf-8"
        m = re.search(rb'charset\s*=\s*["\']?\s*([A-Za-z0-9_-]+)', raw[:3000])
        if m:
            cand = m.group(1).decode("ascii", "ignore")
            try:
                "".encode(cand)
                enc = cand
            except LookupError:
                pass
        soup = BeautifulSoup(raw.decode(enc, "ignore"), "html.parser")
        for bad in soup(["script", "style"]):
            bad.decompose()
        t = soup.get_text("\n")
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n\n", t)
        return t.strip()

    def _segment_articles(self, full):
        full = re.sub(r"\n{3,}", "\n\n", full)
        articles = [{"title": "📖 Весь журнал целиком", "text": full}]
        matches = list(
            re.finditer(r"(?:^|\n)[^\n]{0,60}?(УДК\s*\d[\d.:]*|DOI:?\s*10\.\d{4,}/\S+)", full, re.IGNORECASE))
        if len(matches) > 2:
            starts = [m.start() for m in matches]
            for i, s in enumerate(starts):
                e = starts[i + 1] if i + 1 < len(starts) else len(full)
                block = full[s:e].strip()
                if len(block) < 300:
                    continue
                articles.append({"title": f"{len(articles)}. {self._extract_title(block)}", "text": block})
        elif len(matches) == 1:
            articles.append({"title": f"2. {self._extract_title(full[matches[0].start():])}",
                             "text": full[matches[0].start():]})
        return articles

    def _extract_title(self, block):
        lines = [l.strip() for l in block.split("\n")[:8] if l.strip()]
        for l in lines:
            if re.match(r"(УДК|DOI|©|ISSN|http)", l, re.I):
                continue
            if re.search(r"@[a-z0-9.-]+\.(ru|com|org|net)", l, re.I):
                continue
            if len(l) < 8 or len(l) > 120 or l.isdigit():
                continue
            return l
        return "Статья без названия"

    # ================= НОРМАЛИЗАЦИЯ =================

    def _num_match_to_ru(self, m):
        s = m.group(0).replace(',', '.')
        try:
            if '.' in s:
                return num2words(float(s), lang='ru')
            return num2words(int(s), lang='ru')
        except Exception:
            return s

    def normalize_for_tts(self, text: str) -> str:
        for en, ru in EN_RU_GLOSSARY:
            text = re.sub(rf"\b{re.escape(en)}\b", ru, text)
        if NUM2WORDS_AVAILABLE:
            text = re.sub(
                r"(?<![A-Za-zА-Яа-яЁё_])(\d+(?:[.,]\d+)?)\s*%",
                lambda m: self._num_match_to_ru(m) + " процентов", text)
            text = re.sub(
                r"(?<![A-Za-zА-Яа-яЁё_0-9])(\d+(?:[.,]\d+)?)(?![A-Za-zА-Яа-яЁё_0-9])",
                self._num_match_to_ru, text)
        return text

    # ================= ГОЛОСА-ОБРАЗЦЫ =================

    # --- слоты голосов: имя задаёт пользователь, количество не ограничено ---

    def _voice_items(self):
        """[(id, info)] в порядке номеров слотов."""
        def key(item):
            try:
                return (0, int(item[0]))
            except Exception:
                return (1, str(item[0]))
        return sorted(self.custom_voices.items(), key=key)

    def _find_voice(self, name):
        """(id, info) по названию голоса или (None, None)."""
        if not name:
            return None, None
        for vid, info in self._voice_items():
            if isinstance(info, dict) and (info.get("name") or "") == name:
                return vid, info
        return None, None

    def _voice_engine(self, info):
        """К какому движку принадлежит голос (своя метка engine, иначе — по следам в данных)."""
        if not isinstance(info, dict):
            return "Vox"
        e = info.get("engine")
        if e in ("Vox", "Qwen"):
            return e
        if info.get("instruct"):
            return "Qwen"                       # дизайн-голос — это Qwen
        return "Vox"

    def voice_values(self, engine=None):
        """Названия слотов для списка «Озвучка». Указал engine — только голоса этого
        движка плюс пустые слоты (пустой заполнится тем движком, что запишет)."""
        out = []
        for _vid, i in self._voice_items():
            if not isinstance(i, dict) or not i.get("name"):
                continue
            if engine and i.get("path") and self._voice_engine(i) != engine:
                continue
            out.append(i.get("name"))
        return out

    def _next_voice_id(self):
        used = set()
        for vid, _ in self._voice_items():
            try:
                used.add(int(vid))
            except Exception:
                pass
        return str(max(used) + 1 if used else 1)

    def _first_empty_voice(self):
        for vid, info in self._voice_items():
            if isinstance(info, dict) and not (info.get("path") and os.path.exists(info.get("path") or "")):
                return vid, info
        return None, None

    def _ensure_empty_slot(self):
        """Всегда держим один незаполненный слот — в него запишется следующий голос."""
        vid, info = self._first_empty_voice()
        if info is not None:
            return vid, info
        vid = self._next_voice_id()
        info = {"name": f"Свой {vid}", "path": "", "text": ""}
        self.custom_voices[vid] = info
        return vid, info

    # --- эмоции образцов: маркер (эмоция) переключает образец голоса на ОДНО предложение ---

    @staticmethod
    def _emo_stem(word):
        """Основа названия эмоции — то же правило, что у справочника EMOTION_TAB."""
        return _emo_key(word)

    def _emotion_samples(self, speaker):
        """{основа: (название, путь, текст)} — образцы эмоций выбранного голоса."""
        out = {}
        _, info = self._find_voice(speaker)
        if isinstance(info, dict):
            for label, smp in (info.get("samples") or {}).items():
                path = (smp or {}).get("path") if isinstance(smp, dict) else ""
                if path and os.path.exists(path):
                    out[self._emo_stem(label)] = (
                        label, path, smp.get("text") or info.get("text") or self.REF_TEXT)
        return out

    def _drop_foreign_emotion_markers(self, text, speaker):
        """Убрать из текста скобки эмоций, образца которых у ЭТОГО голоса нет.

        В книге набор эмоций общий (объединение по касту), но говорит каждый своим
        голосом: если у голоса нет образца эмоции, скобку нельзя оставлять —
        Vox прочитает её словом (15.11.26). Скобки, которые вообще не являются
        названием эмоции («(2015)», «(улыбаясь)»), не трогаем."""
        if not text or "(" not in text:
            return text
        try:
            mine = set((self._emotion_samples(speaker) or {}).keys())
        except Exception:
            return text

        def repl(m):
            word = (re.split(r"[\s,;:]+", m.group(1).strip()) or [""])[0]
            stem = self._emo_stem(word) if word else ""
            if stem and stem in _EMOTION_KEYS and stem not in mine:
                return ""
            return m.group(0)

        out = re.sub(r"\(([^()]{1,40})\)", repl, text)
        if out == text:
            return text
        return re.sub(r"[ \t]{2,}", " ", out)

    def _split_emotion_segments(self, text, speaker):
        """[(эмоция|None, кусок текста)] — маркер (эмоция) окрашивает ТОЛЬКО своё
        предложение; со следующего предложения снова нейтральный голос."""
        text = self._drop_foreign_emotion_markers(text, speaker)
        emos = self._emotion_samples(speaker)
        if not emos:
            return [(None, text)]
        parts, pos, cur = [], 0, None
        for m in re.finditer(r"\(([^()]{1,40})\)", text):
            word = (re.split(r"[\s,;:]+", m.group(1).strip()) or [""])[0]
            hit = emos.get(self._emo_stem(word)) if word else None
            if not hit:
                continue                     # не наша эмоция — скобки остаются в тексте
            frag = text[pos:m.start()]
            if frag.strip():
                parts.append((cur, frag))
            cur, pos = hit[0], m.end()
        rest = text[pos:]
        if rest.strip():
            parts.append((cur, rest))
        if not parts:
            return [(None, text)]
        # эмоция живёт только до конца предложения
        out = []
        for emo, frag in parts:
            if not emo:
                out.append((None, frag))
                continue
            sentences = [s for s in re.split(r"(?<=[.!?…])[ \t]+", frag) if s.strip()]
            if sentences:
                out.append((emo, sentences[0]))
                out.extend((None, s) for s in sentences[1:])
        return out or [(None, text)]

    def _gain_of_emo(self, speaker, label, arr):
        """🔊 Ползунок громкости эмоции (окно эмоций): фраза, синтезированная с
        образцом этой эмоции, звучит тише/громнее. 1 шаг = 10% (11.11.26)."""
        try:
            _vid, info = self._find_voice(speaker)
            g = int((((info or {}).get("samples") or {}).get(label) or {}).get("gain") or 0)
        except Exception:
            g = 0
        if not g:
            return arr
        return VoiceRecorderDialog._apply_gain(arr, g)

    # ---------- выравнивание громкости озвучки (LUFS, просьба Ярослава 14.11.26) ----------

    LOUDNESS_TARGET = -18.0       # целевой уровень озвучки книги, LUFS
    LOUDNESS_MAX_SHIFT = 18.0     # предел автосдвига, дБ
    LOUDNESS_PEAK_DBFS = -1.5     # защита от клиппинга на выходе
    QUIET_EMOTIONS = ("шёпотом", "шепотом", "печальный", "тоскливый", "усталый", "грустный")

    def _lufs_of(self, arr, sr):
        """Интегральная громкость фрагмента в LUFS (EBU R128, pyloudnorm)."""
        try:
            import pyloudnorm as pyln
            x = np.asarray(arr, dtype=np.float64) / 32768.0
            if x.size < int(sr * 0.12):
                return None
            val = float(pyln.Meter(sr).integrated_loudness(x))
            return val if np.isfinite(val) else None
        except Exception as e:
            print(f"⚠️ Замер громкости: {e}")
            return None

    def _is_quiet_emotion(self, emo):
        return bool(emo) and str(emo).strip().lower() in self.QUIET_EMOTIONS

    def _voice_gain(self, name):
        """Громкость ВСЕГО голоса: паспорт голоса, иначе таблица voice_gains."""
        try:
            _vid, info = self._find_voice(name)
            if isinstance(info, dict) and info.get("gain") is not None:
                return max(-5, min(5, int(info.get("gain") or 0)))
        except Exception:
            pass
        # через __dict__: у «фальшивого self» в тестах getattr уходит в tkinter
        table = (getattr(self, "__dict__", {}) or {}).get("voice_gains") or {}
        try:
            return max(-5, min(5, int(table.get(name) or 0)))
        except Exception:
            return 0

    def _current_voice_gain(self):
        """Громкость ТЕКУЩЕГО голоса (ползунок в окне образца), шаги −5…+5."""
        try:
            name = (getattr(self, "_synth_voice_key", "") or self.tts_combo.get()
                    or getattr(self, "current_tts_name", ""))
            return self._voice_gain(name)
        except Exception:
            return 0

    def _book_gain_of(self, spk, emo, arr, char=None):
        """Ручная громкость реплики: громкость голоса (паспорт/voice_gains) +
        уровень ПЕРСОНАЖА (book_gain) + поправка эмоции — шаги −5…+5, 1 шаг = 10%.

        `spk` — имя ГОЛОСА (так приходят реплики книги), `char` — имя персонажа:
        ползунок в панели книги живёт по персонажу. Накладывается ПОВЕРХ
        выравнивания LUFS и не пишется в кэш — ползунки слышны сразу (15.11.26)."""
        steps = 0
        try:
            _vid, info = self._find_voice(spk)
            info = info or {}
        except Exception:
            info = {}
        # громкость ВСЕГО голоса (ползунок в окне образца) — база для всех реплик
        steps += self._voice_gain(spk)
        table = getattr(self, "book_gain", {}) or {}
        key = (char or spk or "").strip()
        steps += int(table.get(key) or 0)
        if emo:
            samples = info.get("samples") or {}
            smp = samples.get(emo)
            if not isinstance(smp, dict):
                # метка эмоции из справочника могла не совпасть с ключом образца —
                # ищем по основе («радостно»/«радостный» = одно)
                stem = self._emo_stem(emo)
                for lbl, s in samples.items():
                    if self._emo_stem(lbl) == stem:
                        smp = s
                        break
            if isinstance(smp, dict):
                steps += int(smp.get("gain") or 0)
        if not steps:
            return arr
        return VoiceRecorderDialog._apply_gain(arr, max(-5, min(5, steps)))

    @staticmethod
    def _gain_formula(parts, limit=5):
        """Итог громкости реплики строкой: «итог: персонаж -2 + эмоция -3 = -5».

        parts — [(название, шаги)]: голос/персонаж/эмоция. Сумма клампится в
        ±limit — при упоре в предел добавляется пометка (шаг дальше не тише)."""
        items = []
        for name, val in (parts or []):
            try:
                v = int(val)
            except (TypeError, ValueError):
                continue
            if v:
                items.append((str(name), v))
        if not items:
            return f"{_tr('итог')}: 0"
        raw = sum(v for _, v in items)
        total = max(-limit, min(limit, raw))
        body = " + ".join(f"{n} {v:+d}" for n, v in items)
        text = f"{_tr('итог')}: {body} = " + ("0" if total == 0 else f"{total:+d}")
        if total != raw:
            text += f" ({_tr('предел')})"
        return text

    def _book_char(self, idx):
        """Имя персонажа фрагмента (громкость персонажа — по нему)."""
        try:
            return (self.book_items[idx].get("speaker") or self.BOOK_AUTHOR)
        except Exception:
            return self.BOOK_AUTHOR

    def _book_apply_gains(self, segs, meta, frags):
        """Наложить ручные громкости на чанки ПОСЛЕ выравнивания LUFS.

        Раньше громкость применялась до выравнивания — и выравнивание «съедало»
        её целиком (все голоса приводились к одному LUFS)."""
        for i, m in enumerate(meta or []):
            if i >= len(segs) or segs[i] is None:
                continue
            try:
                spk, emo = (m[0], m[1] if len(m) > 1 else None)
            except Exception:
                continue
            fi = frags[i] if frags and i < len(frags) else None
            char = self._book_char(fi) if fi is not None else None
            out = self._book_gain_of(spk, emo, segs[i], char)
            if out is not segs[i]:
                out = self._book_limit_peak(out)      # «громче» не должно клиппить
            segs[i] = out

    def _book_apply_marks(self, idx, arr, man=None):
        """Звук фрагмента из кэша + ручные громкости: кэш хранит звук БЕЗ них,
        а разметка кусков (метки) лежит в манифесте — ползунки работают мгновенно.

        man — уже прочитанный манифест (сборка книги читает его один раз на все
        фрагменты, а не по разу на каждый)."""
        if man is None:
            man = self._book_cache_manifest()
        marks = (man.get(str(idx)) or {}).get("marks") or []
        char = self._book_char(idx)
        if not marks:
            # старый кэш: эмоции уже вписаны в звук, а громкость персонажа
            # никогда не применялась — накладываем только её
            try:
                steps = int((getattr(self, "book_gain", {}) or {}).get(char) or 0)
            except Exception:
                steps = 0
            return VoiceRecorderDialog._apply_gain(arr, max(-5, min(5, steps))) if steps else arr
        out, pos = [], 0
        total = len(arr)
        for mark in marks:
            try:
                n = int(mark[0])
                spk = mark[1] or ""
                emo = (mark[2] or None) if len(mark) > 2 else None
            except Exception:
                continue
            if n <= 0:
                continue
            part = arr[pos:pos + n]
            pos += n
            if part.size:
                out.append(self._book_gain_of(spk, emo, part, char))
        if pos < total:
            out.append(arr[pos:])
        return np.concatenate(out) if out else arr

    @staticmethod
    def _book_marks_scaled(marks, old_len, new_len):
        """Метки кусков под изменившуюся длину звука (ресемпл)."""
        try:
            if not marks or not old_len or not new_len or old_len == new_len:
                return marks
            k = float(new_len) / float(old_len)
            return [[int(round(int(m[0]) * k)), m[1], m[2] if len(m) > 2 else None]
                    for m in marks]
        except Exception:
            return marks

    def _book_level_segments(self, segs, meta, sr):
        """Выровнять громкость реплик по персонажам к LOUDNESS_TARGET (LUFS).

        Сдвиг ОДИН на голос и одинаков для всех его реплик — поэтому шёпот
        остаётся тише, а крик громче (относительная динамика сохраняется).
        Запускается только когда в озвучке ≥2 голоса или ≥2 эмоции."""
        try:
            if not segs or len(segs) != len(meta) or not sr:
                return
            voices = {m[0] for m in meta if m[0] and not str(m[0]).startswith("__")}
            emos = {m[1] for m in meta if len(m) > 1 and m[1]}
            if len(voices) < 2 and len(emos) < 2:
                return
            from collections import defaultdict
            by_spk = defaultdict(list)
            for i, m in enumerate(meta):
                if m[0] and not str(m[0]).startswith("__"):
                    by_spk[m[0]].append(i)
            for spk, idxs in by_spk.items():
                buf = np.concatenate([np.asarray(segs[i], dtype=np.int16) for i in idxs])
                lv = self._lufs_of(buf, sr)
                if lv is None:
                    continue
                if len(idxs) == 1 and self._is_quiet_emotion(meta[idxs[0]][1]):
                    print(f"🔊 «{spk}»: единственная реплика помечена тихой — не выравниваю")
                    continue
                shift = max(-self.LOUDNESS_MAX_SHIFT,
                            min(self.LOUDNESS_MAX_SHIFT, self.LOUDNESS_TARGET - lv))
                if abs(shift) < 0.3:
                    continue
                k = 10 ** (shift / 20.0)
                for i in idxs:
                    segs[i] = np.clip(np.asarray(segs[i], dtype=np.float32) * k,
                                      -32768.0, 32767.0).astype(np.int16)
                print(f"🔊 «{spk}»: {lv:.1f} LUFS → {self.LOUDNESS_TARGET:.0f} "
                      f"(сдвиг {shift:+.1f} дБ)")
        except Exception as e:
            print(f"⚠️ Выравнивание громкости: {e}")

    def _book_limit_peak(self, arr):
        """Защита от клиппинга: пик не выше LOUDNESS_PEAK_DBFS."""
        try:
            a = np.asarray(arr, dtype=np.float32)
            peak = float(np.max(np.abs(a))) if a.size else 0.0
            if peak <= 0:
                return arr
            limit = 32767.0 * (10 ** (self.LOUDNESS_PEAK_DBFS / 20.0))
            if peak > limit:
                a = a * (limit / peak)
                print(f"🔊 Лимитер: пик {20 * np.log10(peak / 32767):+.1f} → "
                      f"{self.LOUDNESS_PEAK_DBFS} dBFS")
            return np.clip(a, -32768.0, 32767.0).astype(np.int16)
        except Exception as e:
            print(f"⚠️ Лимитер: {e}")
            return arr

    def get_ref(self, speaker, emotion=None):
        vid, info = self._find_voice(speaker)
        if info is None:
            raise Exception(f"Голос «{speaker}» не найден. Нажмите «🎙 Образец голоса».")
        text = info.get("text") or self.REF_TEXT
        if emotion:
            smp = (info.get("samples") or {}).get(emotion) or {}
            if isinstance(smp, dict) and smp.get("path") and os.path.exists(smp.get("path") or ""):
                return smp["path"], smp.get("text") or text
        path = info.get("path") or ""
        if path and os.path.exists(path):
            return path, text
        for smp in (info.get("samples") or {}).values():   # нейтрального нет — любой образец
            if isinstance(smp, dict) and smp.get("path") and os.path.exists(smp.get("path") or ""):
                return smp["path"], smp.get("text") or self.REF_TEXT
        raise Exception(f"Слот «{speaker}» пуст — запишите образец голоса.")

    # ================= VOXCPM2 (GPU) =================

    PY_EMBED_URL = ("https://www.python.org/ftp/python/3.12.10/"
                    "python-3.12.10-embed-amd64.zip")
    GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"

    def _vox_paths(self):
        root = os.path.join(self.BASE_DIR, "vox")
        return root, os.path.join(root, "py"), os.path.join(root, "site")

    def _vox_syspath(self):
        """Подключить папку дополнения Vox (torch + voxcpm) к интерпретатору."""
        _, _, site_dir = self._vox_paths()
        if not os.path.isdir(site_dir):
            return False
        # ❗ В site может лежать НЕДОКАЧАННЫЙ transformers (оборванный pip, антивирус).
        # Он стоит первым в sys.path и перекрывает рабочий встроенный — VoxCPM2 падает
        # с «No module named 'transformers.models.llama'» (случай 11.12.26). Убираем
        # битый пакет в сторону, чтобы движок подхватил встроенную версию.
        if (os.path.isdir(os.path.join(site_dir, "transformers"))
                and not self._site_transformers_ok(site_dir)):
            self._quarantine_site_transformers(site_dir, "нет models/llama")
        if site_dir not in sys.path:
            sys.path.insert(0, site_dir)
        for sub in ("torch/lib", "torchvision"):
            dll_dir = os.path.join(site_dir, *sub.split("/"))
            if os.path.isdir(dll_dir):
                try:
                    os.add_dll_directory(dll_dir)
                except Exception:
                    pass
        nvidia_root = os.path.join(site_dir, "nvidia")     # cuDNN/cuBLAS из pip-пакетов
        if os.path.isdir(nvidia_root):
            for mod in os.listdir(nvidia_root):
                bin_dir = os.path.join(nvidia_root, mod, "bin")
                if os.path.isdir(bin_dir):
                    try:
                        os.add_dll_directory(bin_dir)
                    except Exception:
                        pass
        return os.path.isdir(os.path.join(site_dir, "voxcpm"))

    # ---- целостность среды движков (2.3) -------------------------------------
    # Порог свободного места перед установкой: site ≈5 ГБ + колесо torch 2,4 ГБ
    # + распаковка. Без проверки установка обрывалась на середине и оставляла
    # недокачанный transformers — ровно та ошибка VoxCPM2, что поймали 11.12.26.
    VOX_NEED_FREE_GB = 10.0

    @staticmethod
    def _free_gb(path):
        """Свободно на диске с путём path, ГБ (None — узнать не удалось)."""
        try:
            probe = path
            while probe and not os.path.isdir(probe):
                parent = os.path.dirname(probe)
                if parent == probe:
                    break
                probe = parent
            return shutil.disk_usage(probe or ".").free / 2 ** 30
        except Exception:
            return None

    def _site_transformers_ok(self, site_dir):
        """Целый ли transformers в папке дополнения: обязателен подпакет models/llama."""
        return os.path.isdir(os.path.join(site_dir, "transformers", "models", "llama"))

    def _quarantine_site_transformers(self, site_dir, why=""):
        """Убрать битый transformers (и его dist-info) из site.
        Не удаляем, а переименовываем: откат — одним движением."""
        stamp = time.strftime("%Y%m%d%H%M%S")
        moved = []
        tdir = os.path.join(site_dir, "transformers")
        if os.path.isdir(tdir):
            try:
                os.replace(tdir, tdir + ".broken-" + stamp)
                moved.append("transformers.broken-" + stamp)
            except Exception as e:
                _flog(f"site: не удалось убрать битый transformers: {e}")
        for di in glob.glob(os.path.join(site_dir, "transformers-*.dist-info")):
            try:
                os.replace(di, di + ".broken-" + stamp)
                moved.append(os.path.basename(di) + ".broken-" + stamp)
            except Exception:
                pass
        if moved:
            _flog(f"site: битый transformers убран ({why or 'проверка'}): {', '.join(moved)}")
        return bool(moved)

    def _reinstall_site_transformers(self, py_exe, site_dir, on_line=None):
        """Поставить transformers в site заново — единый пин с Qwen (4.57.3)."""
        self._quarantine_site_transformers(site_dir, "переустановка")
        ok, out = self._run_py(
            [py_exe, "-m", "pip", "install", "--no-warn-script-location",
             "--progress-bar", "off", "--upgrade", "--no-deps",
             "--target", site_dir, "transformers==4.57.3"], on_line)
        return ok, out[-600:]

    @staticmethod
    def _clean_partial_site(site_dir):
        """Убрать следы оборванной установки, сохранив готовый torch (2,4 ГБ).
        После «Отмены» pip оставлял полуразобранные пакеты, и повторная установка
        их не перезаписывала — среда навсегда оставалась битой."""
        keep = ("torch", "torchaudio", "torchvision", "nvidia", "triton")
        try:
            for name in os.listdir(site_dir):
                low = name.lower()
                if any(low == k or low.startswith(k + "-") for k in keep):
                    continue
                p = os.path.join(site_dir, name)
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    try:
                        os.remove(p)
                    except Exception:
                        pass
        except Exception as e:
            _flog(f"site: чистка неполной установки: {e}")

    @staticmethod
    def _ensure_py_runtime_dlls(py_dir):
        """Страховка для переносимого Python: рядом с python.exe кладём CRT-DLL.
        Сам embed их несёт, но сторонние wheel в site могут их искать."""
        candidates = []
        if getattr(sys, "frozen", False):
            candidates.append(os.path.join(os.path.dirname(sys.executable), "_internal"))
        candidates += [os.path.dirname(sys.executable),
                       os.path.join(os.path.dirname(sys.executable), "DLLs")]
        for dll in ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"):
            dst = os.path.join(py_dir, dll)
            if os.path.isfile(dst):
                continue
            for src_dir in candidates:
                src = os.path.join(src_dir, dll)
                if os.path.isfile(src):
                    try:
                        shutil.copy2(src, dst)
                    except Exception:
                        pass
                    break

    def _run_py(self, args, on_line=None, env=None):
        """Запустить переносимый питон и вернуть (ok, хвост вывода)."""
        try:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace",
                                  creationflags=flags, env=env) as proc:
                self._vox_proc = proc
                tail = []
                for line in proc.stdout:
                    if getattr(self, "_vox_cancelled", False):
                        try:
                            proc.kill()
                        except Exception:
                            pass
                        return False, "Отменено"
                    line = line.rstrip()
                    if not line:
                        continue
                    tail.append(line)
                    if len(tail) > 40:
                        tail.pop(0)
                    if on_line:
                        on_line(line)
                code = proc.wait()
            return code == 0, "\n".join(tail)
        except Exception as e:
            return False, f"{type(e).__name__}: {e}"

    def _torch_state(self, site_dir):
        """Что уже лежит в папке дополнения: none / cpu / cuda / mixed."""
        infos = [os.path.basename(p)
                 for p in glob.glob(os.path.join(site_dir, "torch-*.dist-info"))]
        if not infos:
            return "none"
        if len(infos) > 1:
            return "mixed"
        return "cuda" if "cu" in infos[0] else "cpu"

    def _vox_install_work(self, progress, on_line=None):
        """Поставить Vox: переносимый Python + pip + voxcpm в %BASE%/vox. (ok, текст)."""
        import zipfile
        root, py_dir, site_dir = self._vox_paths()
        os.makedirs(root, exist_ok=True)

        # Свободное место: без проверки установка обрывалась и оставляла
        # недокачанный transformers (корень ошибки VoxCPM2 на другом ПК).
        free = self._free_gb(root)
        if free is not None and free < self.VOX_NEED_FREE_GB:
            return False, (f"Мало свободного места: {free:.1f} ГБ. "
                           f"Для дополнения Vox нужно около {self.VOX_NEED_FREE_GB:.0f} ГБ. "
                           f"Освободите место и повторите установку.")

        # Маркер оборванной установки: «Отмена» и аварийное закрытие оставляют
        # полуразобранные пакеты. При следующем запуске среду чистим и ставим заново,
        # готовый torch (2,4 ГБ) сохраняем.
        marker = os.path.join(root, "install.incomplete")
        if os.path.isfile(marker):
            progress("Чищу незавершённую установку…", 0.08)
            on_line and on_line("Найдена незавершённая установка — чищу пакеты (torch сохраняю)")
            self._clean_partial_site(site_dir)
        try:
            with open(marker, "w", encoding="utf-8") as f:
                f.write("vox")
        except Exception:
            pass

        py_exe = os.path.join(py_dir, "python.exe")
        has_nvidia = bool(shutil.which("nvidia-smi"))

        if not os.path.isfile(py_exe):
            progress("Python…", 0.02)
            zip_path = os.path.join(root, "python-embed.zip")
            self._fetch_file(self.PY_EMBED_URL, zip_path,
                             lambda d, t: progress("Python…", 0.02 + 0.06 * (d / t if t else 0)))
            with zipfile.ZipFile(zip_path) as z:
                z.extractall(py_dir)
            os.remove(zip_path)
            for name in os.listdir(py_dir):          # в embed-сборке site выключен
                if name.endswith("._pth"):
                    p = os.path.join(py_dir, name)
                    with open(p, encoding="utf-8") as f:
                        txt = f.read()
                    with open(p, "w", encoding="utf-8") as f:
                        f.write(txt.replace("#import site", "import site"))
        if os.path.isfile(py_exe):
            self._ensure_py_runtime_dlls(py_dir)

        # pip install --target не удаляет старые файлы: если в папке оказались две сборки
        # torch (или CPU-сборка на машине с видеокартой) — импорт падает прямо в процессе,
        # приложение вылетает. Такое окружение пересобираем с нуля.
        state = self._torch_state(site_dir)
        if state == "mixed" or (state == "cpu" and has_nvidia):
            progress("Чищу старую сборку torch…", 0.10)
            shutil.rmtree(site_dir, ignore_errors=True)
            os.makedirs(site_dir, exist_ok=True)
            state = "none"

        if not os.path.isdir(os.path.join(site_dir, "voxcpm")) or state == "none":
            def pip_step(extra, lo, hi, title, env=None):
                """Шаг pip: строки вида «Progress 12 of 100» превращаем в проценты."""
                def line_cb(line):
                    m = re.search(r"Progress (\d+) of (\d+)", line)
                    if m:
                        cur, tot = int(m.group(1)), max(1, int(m.group(2)))
                        frac = min(1.0, cur / tot)
                        progress(f"{title} — {int(frac * 100)}%", lo + (hi - lo) * frac)
                    elif on_line:
                        on_line(line)
                return self._run_py([py_exe, "-m", "pip", "install", "--no-warn-script-location",
                                     "--progress-bar", "raw", "--target", site_dir] + extra, line_cb,
                                    env=env)

            progress("pip…", 0.12)
            get_pip = os.path.join(root, "get-pip.py")
            if not os.path.isfile(get_pip):
                self._fetch_file(self.GET_PIP_URL, get_pip)
            ok, out = self._run_py([py_exe, get_pip, "--no-warn-script-location"], on_line)
            if not ok:
                return False, "pip не установился:\n" + out
            if self._vox_cancelled:
                return False, "Отменено"

            # voxcpm на PyPI — sdist: сборка идёт бэкендом в самом интерпретаторе,
            # поэтому setuptools ставим в питон, а не в папку --target
            progress("setuptools…", 0.14)
            ok, out = self._run_py([py_exe, "-m", "pip", "install", "--no-warn-script-location",
                                    "--progress-bar", "off", "--upgrade",
                                    "setuptools", "wheel", "setuptools_scm"], on_line)
            if not ok:
                return False, "setuptools/wheel:\n" + out
            if self._vox_cancelled:
                return False, "Отменено"

            # torch для видеокарты качаем сами: pip при выводе в лог не рисует проценты,
            # и 2,4 ГБ выглядят как зависание
            whl_path = None
            if has_nvidia:
                whl_dir = os.path.join(root, "whl")
                os.makedirs(whl_dir, exist_ok=True)
                whl_path = os.path.join(whl_dir, TORCH_CU_WHL_NAME)
                need = 2_400_000_000
                if not (os.path.isfile(whl_path) and os.path.getsize(whl_path) >= need):
                    t_torch = time.time()

                    def torch_prog(done, total):
                        pct = (100.0 * done / total) if total else 0.0
                        el = max(0.3, time.time() - t_torch)
                        speed = done / el / 1048576            # МБ/с
                        left = (total - done) / max(speed, 0.01)
                        eta = (f"{int(left) // 60} мин" if left >= 60 else f"{int(left)} с")
                        progress(f"torch для видеокарты: {done // 1_048_576} / "
                                 f"{total // 1_048_576} МБ · {pct:.0f}% · "
                                 f"{speed:.1f} МБ/с · ~{eta}",
                                 0.16 + 0.34 * (done / total if total else 0))

                    self._fetch_file(TORCH_CU_WHL_URL, whl_path, torch_prog)
                if self._vox_cancelled:
                    return False, "Отменено"

            # одна команда на всё: pip поставит torch из колеса и подберёт остальные
            # пакеты под него, поэтому второй сборки torch в папке не появится
            args = ["--no-build-isolation", "--upgrade"]
            if whl_path:
                args += [whl_path, "torchaudio==2.5.1",
                         "--extra-index-url", "https://download.pytorch.org/whl/cu121"]
            args += [VOXCPM_PIP_SPEC, "transformers==4.57.3"]   # единый пин с Qwen: 4.49 и 4.57 в одной папке перетирали друг друга
            ok, out = pip_step(args, 0.50, 0.94, "torch + VoxCPM",
                               env={**os.environ, "SETUPTOOLS_SCM_PRETEND_VERSION": VOXCPM_SCM_VERSION})
            if self._vox_cancelled:
                return False, "Отменено"
            if ok and whl_path:
                try:
                    os.remove(whl_path)               # колесо больше не нужно
                except Exception:
                    pass
            if not ok:
                return False, "pip install VoxCPM (GitHub):\n" + out
            if not os.path.isdir(os.path.join(site_dir, "voxcpm")):
                return False, "voxcpm не появился в папке дополнения"

        progress("Проверка…", 0.96)
        # Проверяем не только импорт voxcpm, но и ЦЕЛОСТНОСТЬ transformers:
        # без models/llama движок падал уже при первом синтезе (окно «Ошибка VoxCPM2»).
        code = ("import sys; sys.path.insert(0, r'%s'); import torch, transformers, voxcpm; "
                "import transformers.models.llama as _llama; "
                "print('VOXOK', voxcpm.__file__, torch.__version__, transformers.__version__, "
                "torch.cuda.is_available())" % site_dir)
        ok, out = self._run_py([py_exe, "-c", code], on_line)
        if not (ok and "VOXOK" in out):
            # transformers недокачан/побит (обрыв pip, антивирус) — чиним точечно,
            # не перекачивая 2,4 ГБ torch. Один пин с Qwen: 4.57.3.
            progress("Чиню transformers…", 0.97)
            on_line and on_line("transformers неполный — переустанавливаю 4.57.3")
            self._reinstall_site_transformers(py_exe, site_dir, on_line)
            ok, out = self._run_py([py_exe, "-c", code], on_line)
        try:
            if ok and "VOXOK" in out:
                os.remove(marker)          # установка дошла до конца
        except Exception:
            pass
        _flog(f"vox install: {out[-400:]}")
        return (ok and "VOXOK" in out), out[-600:]

    def _vox_installed(self):
        """Дополнение Vox на месте и ЦЕЛО?
        Отсутствие transformers в site — норма: движок берёт встроенный из exe.
        А вот каталог transformers БЕЗ models/llama — это недокачанная установка:
        убираем его в сторону, чтобы не перекрывал встроенный."""
        root, _, site_dir = self._vox_paths()
        if os.path.isfile(os.path.join(root, "install.incomplete")):
            return False
        if not os.path.isdir(os.path.join(site_dir, "voxcpm")):
            return False
        tdir = os.path.join(site_dir, "transformers")
        if os.path.isdir(tdir) and not self._site_transformers_ok(site_dir):
            self._quarantine_site_transformers(site_dir, "проверка установки")
        return True

    def _offer_vox(self):
        """«Поставить Vox?» — открываем окно первичной установки с галочкой Vox."""
        self.vox_offer_done = True
        self.save_settings()
        _flog("предлагаю дополнение Vox через окно установки")
        if self.engine_menu.get().startswith("Vox"):
            self._vox_wanted = True
        self._first_run_setup("vox")

    def _install_vox(self):
        """Установка дополнения Vox с прогрессом и логом pip."""
        old = getattr(self, "_vox_dialog", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Дополнение Vox"))
        dlg.geometry("560x330")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._vox_dialog = dlg

        body = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(body, text=_tr("Устанавливается дополнение Vox"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(16, 2))
        ctk.CTkLabel(body, font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left",
                     wraplength=470,
                     text=_tr("Python, torch и VoxCPM ставятся в папку приложения. "
                              "Первый раз это занимает 5–15 минут (для Vox достаточно 8 ГБ видеопамяти).")
                     ).pack(padx=16, anchor="w")
        bar = ctk.CTkProgressBar(body, height=10, corner_radius=6, progress_color="#c6763a",
                                 fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=16, pady=(14, 6))
        stage = ctk.CTkLabel(body, text="", font=FONT_SMALL, text_color=COLOR_TEXT_MAIN, anchor="w")
        stage.pack(fill="x", padx=16)
        log_lbl = ctk.CTkLabel(body, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                               anchor="w", justify="left", wraplength=500)
        log_lbl.pack(fill="x", padx=16, pady=(2, 2))
        timer = ctk.CTkLabel(body, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w")
        timer.pack(fill="x", padx=16, pady=(0, 6))

        self._vox_cancelled = False
        self._vox_proc = None
        self._vox_t0 = time.time()

        def cancel():
            self._vox_cancelled = True
            proc = getattr(self, "_vox_proc", None)
            try:
                if proc is not None and proc.poll() is None:
                    proc.kill()
            except Exception:
                pass
            try:
                dlg.destroy()
            except Exception:
                pass

        cancel_btn = ctk.CTkButton(body, text=_tr("Отмена"), width=110, height=28,
                                   corner_radius=3, font=FONT_SMALL,
                                   fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                                   text_color=COLOR_TEXT_MAIN, command=cancel)
        cancel_btn.pack(pady=(0, 12))

        def tick():
            try:
                if dlg.winfo_exists():
                    secs = int(time.time() - self._vox_t0)
                    timer.configure(text=_tr("Прошло") + f" {secs // 60}:{secs % 60:02d}")
                    dlg.after(1000, tick)
            except Exception:
                pass

        dlg.after(1000, tick)

        def progress(text, value):
            self._ui(stage.configure, text=text)
            if value is not None:
                self._ui(bar.set, max(0.0, min(value, 1.0)))

        def on_line(line):
            self._ui(log_lbl.configure, text=line[:160])

        def work():
            try:
                ok, detail = self._vox_install_work(progress, on_line)
            except Exception as e:
                ok, detail = False, f"{type(e).__name__}: {e}"
            if ok:
                self.after(0, self._vox_ready)
            else:
                self._ui(progress, _tr("Не получилось"), None)
                self._ui(log_lbl.configure, text=detail[-400:])
                self._ui(cancel_btn.configure, text=_tr("Закрыть"), command=dlg.destroy)
                self.after(800, self._first_run_chain)   # могла остаться модель анализа

        threading.Thread(target=work, daemon=True).start()

    def _vox_ready(self):
        self.vox_installed = True
        self._vox_syspath()
        self.save_settings()
        try:
            if getattr(self, "_vox_dialog", None) is not None:
                self._vox_dialog.destroy()
        except Exception:
            pass
        self.update_status(f"✅ {_tr('Vox установлен')}")
        try:
            self.btn_vox_install.pack_forget()      # кнопка установки больше не нужна
        except Exception:
            pass
        if getattr(self, "_vox_wanted", False):
            self._vox_wanted = False
            try:
                self.engine_menu.set("Vox")
                self.on_engine_change("Vox")
            except Exception:
                pass
        self.after(600, self._first_run_chain)    # могла остаться модель анализа

    def _vox_local_weights(self):
        """Готовые веса VoxCPM2: свой models_vox или уже скачанный кэш huggingface."""
        local = os.path.join(self.BASE_DIR, "models_vox")
        if os.path.isdir(local) and os.listdir(local):
            return local
        hub = os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub")
        snaps = os.path.join(hub, "models--openbmb--VoxCPM2", "snapshots")
        if os.path.isdir(snaps):
            for snap in sorted(os.listdir(snaps), reverse=True):
                path = os.path.join(snaps, snap)
                if os.path.isfile(os.path.join(path, "config.json")):
                    return path
        return None

    def _vox_extra_weights(self, kind):
        """Веса дополнительного варианта Vox (tiny/voxen): локальная папка или кэш HF.
        Готовым считаем только набор с config.json И файлом весов — иначе недокачанная
        папка (в ней бывает служебный .cache) выглядела бы установленной.
        У базовой VoxCPM-0.5B веса лежат в pytorch_model.bin (+ audiovae.pth), поэтому
        принимаем оба формата."""
        info = self.VOX_EXTRA_VARIANTS.get(kind)
        if not info:
            return None
        _weights = ("model.safetensors", "pytorch_model.bin")

        def _ok(path):
            return (os.path.isfile(os.path.join(path, "config.json"))
                    and any(os.path.isfile(os.path.join(path, w)) for w in _weights))

        local = os.path.join(self.BASE_DIR, info["local"])
        if _ok(local):
            return local
        hub = os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub")
        snaps = os.path.join(hub, info["cache"], "snapshots")
        if os.path.isdir(snaps):
            for snap in sorted(os.listdir(snaps), reverse=True):
                path = os.path.join(snaps, snap)
                if _ok(path):
                    return path
        return None

    VOX_MIN_FREE_GB = 6.0   # 4,7 ГБ весов VoxCPM2 + резерв на диффузию и активации
    VOX_EXTRA_VARIANTS = VOX_EXTRA_VARIANTS   # русские сборки Vox (справочник выше)

    def _ask_low_vram(self, free_gb, total_gb, need_gb=None):
        """Спросить из любого потока: грузить Vox при почти занятой видеопамяти?
        False — пользователь отказался (баг «загружается и не может загрузиться», 06.11.26)."""
        def ask():
            return messagebox.askyesno(
                _tr("Видеопамять занята"),
                _tr("Видеопамять почти вся занята другой программой.")
                + f"\n{_tr('Свободно')} {free_gb:.1f} ГБ, {_tr('нужно')} ≈{(need_gb or self.VOX_MIN_FREE_GB):.0f} ГБ.\n\n"
                + _tr("Если загрузить сейчас, видеокарта начнёт делить память между программами: "
                      "загрузка и озвучка будут очень долгими, а чужое приложение будет тормозить.")
                + "\n\n"
                + _tr("Закрой то, что держит видеокарту (LM Studio, ComfyUI, серверы моделей), "
                      "или выбери движок Piper.")
                + "\n\n" + _tr("Всё равно попробовать загрузить?"))
        if threading.current_thread() is threading.main_thread():
            return ask()
        res, ev = {}, threading.Event()

        def go():
            try:
                res["v"] = ask()
            except Exception:
                res["v"] = False
            ev.set()
        try:
            self.after(0, go)
        except Exception:
            return False
        ev.wait(900)
        return bool(res.get("v"))

    def _vox_ssl_patch(self):
        """Антивирус/прокси подменяет сертификат — huggingface_hub без этого падает
        на проверке ревизии модели ещё до загрузки весов."""
        if not getattr(self, "_ssl_patched", False):
            try:
                import requests.adapters as _ra
                _orig_send = _ra.HTTPAdapter.send

                def _send(self, request, **kw):
                    kw["verify"] = False
                    return _orig_send(self, request, **kw)

                _ra.HTTPAdapter.send = _send
                self._ssl_patched = True
            except Exception:
                pass

    def load_vox(self, show_errors=False):
        # Быстрый выход: классик уже загружен или turbo-сервер поднят.
        if self.vox_model is not None or getattr(self, "vox_turbo", None) is not None:
            return True
        # ОДНА загрузка за раз: пока движок грузится фоном (переключение движка),
        # «Озвучить» не запускает вторую копию — ждёт окончания и переиспользует результат.
        with self._vox_load_lock:
            if self.vox_model is not None or getattr(self, "vox_turbo", None) is not None:
                return True
            return self._load_vox_unlocked(show_errors)

    def _load_vox_unlocked(self, show_errors=False):
        if self.vox_model is not None:
            return True
        if self._vox_variant_effective() == "turbo":
            if self._load_vox_turbo(show_errors=show_errors):
                return True
            if not self._vox_installed():
                if show_errors:
                    self.after(0, lambda: messagebox.showerror(
                        "Vox Turbo", _tr("Vox Turbo не удалось загрузить — проверь видеопамять и видеокарту")))
                return False
            print("⚠️ Vox Turbo не поднялся — включаю Vox Classic")
        self._unload_tts_models(keep="Vox")   # Qwen/Piper — из памяти: две модели не держим
        self._vox_syspath()
        self._vox_ssl_patch()
        _veff = self._vox_variant_effective()
        if _veff in self.VOX_EXTRA_VARIANTS:
            local_weights = self._vox_extra_weights(_veff)
        else:
            local_weights = self._vox_local_weights()
        if local_weights:
            os.environ["HF_HUB_OFFLINE"] = "1"      # веса на месте — сеть не нужна
        try:
            try:
                from voxcpm import VoxCPM
            except ImportError:
                try:
                    from voxcpm import VoxCPM2 as VoxCPM
                except ImportError:
                    raise Exception(_tr(
                        "Дополнение Vox не установлено.\n\n"
                        "Переключите «Озвучка» на Vox — приложение предложит скачать "
                        "пакет (переносимый Python + torch + VoxCPM, ≈1,5–2,5 ГБ). "
                        "До этого работает Piper с голосами Ирина и Руслан."))

            import torch
            # без консоли sys.stdout/stderr могут быть None — защищаем (иначе torch.compile
            # падает на .isatty(), а voxcpm ещё и печатает предупреждения в stderr)
            try:
                _s = __import__("sys")
                if _s.stdout is None:
                    _s.stdout = open(os.devnull, "w", encoding="utf-8")
                if _s.stderr is None:
                    _s.stderr = open(os.devnull, "w", encoding="utf-8")
            except Exception:
                pass
            cuda_ok = torch.cuda.is_available()
            print(f"🔎 torch {torch.__version__} · CUDA доступна: {cuda_ok}")
            _flog(f"vox: загрузка начата · CUDA={cuda_ok}")

            # VRAM-гейт: при занятой карте torch молча «льёт» веса в ОЗУ через WDDM —
            # загрузка ~1 мин и синтез в разы медленнее. Спросим честно (06.11.26).
            if cuda_ok:
                _u, _t = self._gpu_mem_probe()
                if _u is not None and _t:
                    _free = (_t - _u) / 2 ** 30
                    _flog(f"vox: свободно VRAM {_free:.1f}/{_t / 2 ** 30:.1f} GiB")
                    if _free < self.VOX_MIN_FREE_GB:
                        if not self._ask_low_vram(_free, _t / 2 ** 30):
                            _flog("vox: пользователь отказался грузить (мало VRAM)")
                            self.after(0, lambda: self.update_status(
                                "⏸ " + _tr("Vox не загружен: мало видеопамяти")))
                            return False
                        self.after(0, lambda: self.update_status(
                            "⏳ " + _tr("Загрузка VoxCPM2 (веса ~5 ГБ)...")))

            names = [local_weights] if local_weights else []
            if _veff in self.VOX_EXTRA_VARIANTS:
                names += [self.VOX_EXTRA_VARIANTS[_veff]["repo"]]
            else:
                names += VOX_CANDIDATES

            # optimize=False обязателен: voxcpm делает torch.compile при живом triton
            # (появился с nano), а компиляция падает в средах без консоли (dynamo isatty).
            # Шумодав zipenhancer тянется с modelscope.cn: если сети нет — не ждём
            # таймауты, сразу пробуем вариант без него (фолбэк-кандидаты).
            _net_ok = True
            try:
                import socket
                socket.create_connection(("modelscope.cn", 443), timeout=2.5).close()
            except Exception:
                _net_ok = False
            _kw_den = [   # с шумодавом (канон): fp16 → дефолт
                {"torch_dtype": torch.float16, "optimize": False},
                {"dtype": torch.float16, "optimize": False},
                {"optimize": False},
            ]
            _kw_noden = [  # без шумодава — когда modelscope недоступен
                {"torch_dtype": torch.float16, "optimize": False, "load_denoiser": False},
                {"dtype": torch.float16, "optimize": False, "load_denoiser": False},
                {"optimize": False, "load_denoiser": False},
            ]
            kw_list = (_kw_den + _kw_noden) if _net_ok else (_kw_noden + _kw_den)
            _flog(f"vox: modelscope доступен: {_net_ok}")
            last_err = None
            for name in names:
                for dev in (["cuda", "auto"] if cuda_ok else ["auto"]):
                    for kw in kw_list:
                        try:
                            self.after(0, lambda n=name, d=dev: self.update_status(f"⏳ Загрузка VoxCPM2 ({d})..."))
                            _flog(f"vox: from_pretrained dev={dev} kwargs={list(kw) or ['default']}")
                            t0 = time.time()
                            self.vox_model = VoxCPM.from_pretrained(name, device=dev, **kw)
                            if kw.get("load_denoiser", True) is False:
                                _flog("vox: загружен БЕЗ шумодава (modelscope недоступен)")
                                print("⚠️ VoxCPM2: шумодав недоступен — загружаюсь без него")
                            self.vox_name = name
                            self._print_vox_device()
                            _flog(f"vox: загружен за {time.time() - t0:.0f} с")
                            print(
                                f"🎙 VoxCPM2 загружен: {name} · device={dev} · dtype={list(kw.keys()) or 'bf16 (default)'}")
                            return True
                        except TypeError:
                            continue  # неизвестный kwarg → пробуем следующий
                        except Exception as e:
                            last_err = e
                            _msg = str(e).lower()
                            if "modelscope" in _msg or "e1001" in _msg or "zipenhancer" in _msg:
                                # сеть к modelscope отвалилась — дальше сразу без шумодава
                                kw_list = _kw_noden + _kw_den
                            _flog(f"vox: [{name}, {dev}, {sorted(kw)}] {type(e).__name__}: {e}")
                            print(f"⚠️ VoxCPM2 [{name}, {dev}]: {e}")
                            continue  # перебираем и фолбэки, не сдаёмся с первого раза
            _err_txt = str(last_err or "")
            if "out of memory" in _err_txt.lower():
                raise Exception(_tr(
                    "Не удалось загрузить VoxCPM2: видеокарту держит другое приложение "
                    "(CUDA out of memory). Освободи видеопамять и попробуй снова."))
            raise Exception(f"Не удалось загрузить VoxCPM2: {last_err}")
        except Exception as e:
            print(f"❌ Ошибка загрузки VoxCPM2: {e}")
            if show_errors:
                err = str(e)
                if "transformers.models.llama" in err:
                    # Битый transformers мог не убраться (файл занят) — показываем
                    # человеческий текст вместо сырого сообщения transformers.
                    err = _tr("Окружение озвучки повреждено: в папке дополнения неполный "
                              "transformers.\n\nПерезапустите FAIR — встроенная версия "
                              "подхватится автоматически. Если ошибка повторится, "
                              "переустановите дополнение Vox.")
                self.after(0, lambda: messagebox.showerror("Ошибка VoxCPM2", err))
            return False

    def _print_vox_device(self):
        try:
            m = self.vox_model
            dev = None
            # пробуем разные способы узнать устройство
            if hasattr(m, 'device'):
                dev = m.device
            elif hasattr(m, 'model') and hasattr(m.model, 'device'):
                dev = m.model.device
            elif hasattr(m, 'model') and hasattr(m.model, 'parameters'):
                try:
                    dev = next(m.model.parameters()).device
                except Exception:
                    pass
            else:
                try:
                    dev = next(m.parameters()).device
                except Exception:
                    pass

            # если всё равно None — проверяем, есть ли CUDA в логах загрузки
            if dev is None:
                try:
                    import torch
                    if torch.cuda.is_available():
                        dev = "cuda (из torch.cuda.is_available)"
                except Exception:
                    pass

            print(f"🎙 VoxCPM2 устройство: {dev}")
        except Exception as e:
            print(f"⚠️ Не удалось определить устройство VoxCPM2: {e}")

    # ================= VOX TURBO: быстрый вариант движка Vox =================
    # Тот же чекпоинт VoxCPM2, что у классического Vox, но inference через nano-vllm
    # (CUDA-графы + кэш эталона в движке): примерно на 50% быстрее при том же качестве.
    NANO_PKG_DIRS = ("nanovllm_voxcpm", "flash_attn")
    NANO_MIN_FREE_GB = 7.0

    def _nano_installed(self):
        """Ставится ли быстрый движок (nano-vllm-voxcpm + flash_attn) в GPU-среде?
        В dev-запуске из .venv пакеты видны прямо в sys.path — это тоже «установлено»."""
        for p in sys.path:
            try:
                if p.endswith("site-packages") and all(
                        os.path.isdir(os.path.join(p, d)) for d in self.NANO_PKG_DIRS):
                    return True
            except Exception:
                pass
        _, _, site = self._vox_paths()
        return all(os.path.isdir(os.path.join(site, d)) for d in self.NANO_PKG_DIRS)

    def _nano_syspath(self):
        _, _, site = self._vox_paths()
        if os.path.isdir(site) and site not in sys.path:
            sys.path.insert(0, site)

    def _nano_pip_install(self, on_line=None):
        """Установка быстрого движка Vox: nano-vllm-voxcpm и triton-windows — pip в overlay
        среды Vox; flash_attn — готовым wheel cp312/cu121/torch2.5.1 (на Windows не собирается)."""
        _root, py_dir, site = self._vox_paths()
        python = os.path.join(py_dir, "python.exe")
        if not os.path.isfile(python):
            return False, _tr("GPU-среда не установлена — сначала нужен движок Vox")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        cmds = [[python, "-m", "pip", "install", "--no-deps", "--no-warn-script-location",
                 "--target", site] + list(NANO_PKG_PINS),
                [python, "-m", "pip", "install", "--no-warn-script-location",
                 "--target", site, FLASH_ATTN_WIN_URL]]
        for cmd in cmds:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400,
                               encoding="utf-8", errors="replace", creationflags=flags)
            if r.returncode != 0:
                return False, ((r.stdout or "") + (r.stderr or ""))[-500:]
            if on_line:
                on_line("pip ok")
        return True, "ok"

    def _vox_var_name(self):
        # хвост для подписи кнопки: у обычного Vox хвост не пишем (в UI он — «Vox»)
        v = self._vox_variant_effective()
        if v == "turbo":
            return " · Vox Turbo"
        info = self.VOX_EXTRA_VARIANTS.get(v)
        return info["short"] if info else ""

    def _vox_variant_effective(self):
        """Реально работающий вариант: если быстрый движок не установлен — обычный."""
        v = getattr(self, "vox_variant", "turbo")
        if v == "turbo" and not self._nano_installed():
            return "classic"
        return v

    def _vox_var_installed(self, kind):
        if kind == "turbo":
            return self._nano_installed()
        if kind in self.VOX_EXTRA_VARIANTS:
            return self._vox_extra_weights(kind) is not None
        return self._vox_installed()

    def _turbo_shutdown(self):
        """Гасим nano-движок: он держит до 95% VRAM — при выгрузке отдаём память."""
        srv = getattr(self, "vox_turbo", None)
        if srv is None:
            return
        self.vox_turbo = None
        self._turbo_prompt_cache = {}
        self._turbo_ref_cache = {}
        try:
            with self._turbo_loop_lock:
                srv.stop()   # закрывает event loop движка и гасит его рабочие GPU-процессы
        except Exception:
            pass

    def _load_vox_turbo(self, show_errors=False):
        """Запуск быстрого движка. Веса те же, что у классического Vox: models_vox или
        кэш huggingface — ничего не перекачивается. Нано по умолчанию резервирует до 95%
        VRAM: ограничиваем пул, чтобы осталось место модели анализа."""
        if getattr(self, "vox_turbo", None) is not None:
            return True
        self._unload_tts_models(keep="Vox")
        self._nano_syspath()
        try:
            from nanovllm_voxcpm import VoxCPM as TurboVox
        except Exception as e:
            print(f"❌ Vox Turbo: пакет не импортируется: {e}")
            return False
        local_weights = self._vox_local_weights()
        if not local_weights:
            self._vox_ssl_patch()
            self.after(0, lambda: self.update_status("⏳ Загрузка весов VoxCPM2 (~5 ГБ)..."))
            try:
                from huggingface_hub import snapshot_download
                local_weights = snapshot_download("openbmb/VoxCPM2")
            except Exception as e:
                if show_errors:
                    self.after(0, lambda e=e: messagebox.showerror("Vox Turbo", f"{_tr('Модель не скачана')}: {e}"))
                return False
        util = 0.55
        try:
            _u, _t = self._gpu_mem_probe()
            if _u is not None and _t:
                _free = (_t - _u) / 2 ** 30
                _tot = _t / 2 ** 30
                _flog(f"vox turbo: свободно видеопамяти {_free:.1f}/{_tot:.1f} ГиБ")
                if _free < self.NANO_MIN_FREE_GB:
                    if not self._ask_low_vram(_free, _tot, self.NANO_MIN_FREE_GB):
                        _flog("vox turbo: пользователь отказался грузить (мало видеопамяти)")
                        self.after(0, lambda: self.update_status("⏸ " + _tr("Vox не загружен: мало видеопамяти")))
                        return False
        except Exception:
            pass
        t0 = time.time()
        last_err = None
        for kw in ({}, {"enforce_eager": True}):   # CUDA-графы едят ~2.5 ГБ — не вышло, то без них
            try:
                self.after(0, lambda: self.update_status("⏳ Загрузка Vox Turbo (GPU)..."))
                _flog(f"vox turbo: запуск движка util={util:.2f} kwargs={list(kw) or ['обычно']}")
                srv = TurboVox.from_pretrained(local_weights, inference_timesteps=10,
                                               gpu_memory_utilization=util, **kw)
                info = {}
                try:
                    info = srv.get_model_info() or {}
                except Exception:
                    pass
                self.vox_turbo = srv
                self._turbo_sr = int(info.get("output_sample_rate") or info.get("sample_rate") or 48000)
                self._turbo_prompt_cache = {}
                self._turbo_ref_cache = {}
                self.vox_name = local_weights
                _flog(f"vox turbo: поднят за {time.time() - t0:.0f} c · sr={self._turbo_sr}")
                print(f"⚡ Vox Turbo поднят за {time.time() - t0:.0f} c · веса {local_weights} · резерв видеопамяти {util:.0%}")
                return True
            except Exception as e:
                last_err = e
                _flog(f"vox turbo: {type(e).__name__}: {e}")
                print(f"⚠️ Vox Turbo: {e}")
        print(f"❌ Vox Turbo не поднялся: {last_err}")
        if show_errors:
            self.after(0, lambda e=last_err: messagebox.showerror(
                "Vox Turbo", _tr("Vox Turbo не удалось загрузить") + f": {e}\n\n" +
                _tr("Vox Turbo нужен NVIDIA GPU с 12+ ГБ видеопамяти.")))
        return False

    def _turbo_prompt(self, ref_path, ref_text):
        """Эталон голоса загружается в движок один раз и кэшируется по prompt_id —
        второй ускоритель после CUDA-графов: эталон не переобрабатывается."""
        cache = getattr(self, "_turbo_prompt_cache", None)
        if cache is None:
            cache = self._turbo_prompt_cache = {}
        key = (os.path.abspath(ref_path or ""), ref_text or "")
        if key in cache:
            return cache[key]
        if len(cache) > 12:
            cache.clear()
        with self._turbo_loop_lock:
            with open(ref_path, "rb") as fh:
                pid = self.vox_turbo.add_prompt(fh.read(), "wav", ref_text or "")
        cache[key] = pid
        return pid

    def _turbo_ref_latents(self, ref_path):
        """Эталон голоса без расшифровки (клонирование «как есть»): кодирование в латенты
        кэшируется по файлу — эталон не переобрабатывается на каждой фразе."""
        cache = getattr(self, "_turbo_ref_cache", None)
        if cache is None:
            cache = self._turbo_ref_cache = {}
        key = os.path.abspath(ref_path)
        if len(cache) > 12:
            cache.clear()
        if key not in cache:
            with self._turbo_loop_lock:
                with open(key, "rb") as fh:
                    cache[key] = self.vox_turbo.encode_latents(fh.read(), "wav")
        return cache[key]

    def _vox_generate_turbo(self, text, ref_path, ref_text):
        """Синтез на быстром движке. Частота вывода — из model info движка (у VoxCPM2 — 48 кГц)."""
        srv = self.vox_turbo
        if srv is None:
            raise RuntimeError(_tr("Движок Vox не загружен"))
        pid = None
        ref_lat = None
        has_ref = bool(ref_path and os.path.exists(ref_path))
        if has_ref:
            try:
                if ref_text:
                    pid = self._turbo_prompt(ref_path, ref_text)
                else:
                    ref_lat = self._turbo_ref_latents(ref_path)
            except Exception as e:
                print(f"⚠️ Vox Turbo: эталон не загружен в движок ({e}) — говорю базовым голосом")
                pid = ref_lat = None
        chunks = []
        with self._turbo_loop_lock:
            for w in srv.generate(target_text=text, prompt_id=pid,
                                  ref_audio_latents=ref_lat):
                if w is not None:
                    chunks.append(w)
        if not chunks:
            raise RuntimeError(_tr("Vox Turbo вернул пустой фрагмент"))
        import numpy as _np
        sr = int(getattr(self, "_turbo_sr", 0) or 48000)
        return _np.concatenate([_np.asarray(c).reshape(-1) for c in chunks]), sr

    def _vox_set_variant(self, kind):
        """Переключение варианта движка Vox (вкладка «⚙ Vox settings»): текущий вариант
        выгружается из видеопамяти, новый грузится по требованию при синтезе."""
        if kind == "turbo" and not self._nano_installed():
            kind = "classic"
        self.vox_variant = kind
        self.save_settings()
        self._turbo_shutdown()
        if self.vox_model is not None:
            self.vox_model = None
            self.vox_name = None
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
        try:
            self.btn_vox_cfg.configure(text=_tr("⚙ Настройки Vox" + self._vox_var_name()))
        except Exception:
            pass
        if self.current_engine == "Vox":
            threading.Thread(target=self.load_vox_threaded, daemon=True).start()

    def _vox_pick_variant(self, kind, dlg=None):
        self._vox_set_variant(kind)
        try:
            if dlg is not None:
                dlg.destroy()
        except Exception:
            pass

    def _open_models_page(self, kind=None):
        """Открыть панель «Модели для озвучки» (шаг 2 мастера) с отмеченным вариантом
        Vox — так веса качаются там, где живут все модели (просьба Ярослава 17.11.26)."""
        try:
            self._first_run_setup(settings_mode=True)
        except Exception as e:
            print(f"⚠️ панель моделей: {e}")
            return
        var = {"tiny": getattr(self, "_setup_vox_tiny", None),
               "voxen": getattr(self, "_setup_vox_en", None)}.get(kind)
        try:
            if var is not None:
                var.set(True)
        except Exception:
            pass
        try:
            self._setup_goto(1)
        except Exception:
            pass

    def _vox_install_variant(self, kind, parent=None):
        """Установка недостающего варианта движка прямо из вкладки настроек Vox.
        Обычный вариант ставится готовым диалогом «Дополнение Vox» (среда + torch + voxcpm)."""
        if kind == "classic":
            if not self._vox_installed():
                self._install_vox()
            return
        if kind in self.VOX_EXTRA_VARIANTS:
            # веса качаются на панели «Модели для озвучки» (17.11.26)
            try:
                if parent is not None:
                    parent.destroy()
            except Exception:
                pass
            self._open_models_page(kind)
            return
        if self._nano_installed():
            return
        if not self._vox_installed():
            messagebox.showwarning(
                "Vox Turbo", _tr("GPU-среда не установлена — сначала нужен движок Vox."),
                parent=parent or self)
            return
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Установка Vox Turbo"))
        dlg.geometry("560x210")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        ctk.CTkLabel(dlg, text=_tr("Устанавливается быстрый движок"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(16, 2))
        ctk.CTkLabel(dlg, text=_tr("⚠ Для Turbo нужно 12 ГБ видеопамяти (Vox хватает 8 ГБ)"),
                     font=FONT_TINY, text_color=COLOR_RED).pack(pady=(0, 2))
        stage = ctk.CTkLabel(dlg, text=_tr("Ставлю nano-vllm-voxcpm, triton и flash_attn (≈300 МБ)..."),
                             font=FONT_TINY, text_color=COLOR_TEXT_SEC, justify="left",
                             wraplength=500, anchor="w")
        stage.pack(fill="x", padx=16)
        log_lbl = ctk.CTkLabel(dlg, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                               anchor="w", justify="left", wraplength=500)
        log_lbl.pack(fill="x", padx=16, pady=(6, 6))

        def set_stage(m):
            self.after(0, lambda m=m: log_lbl.configure(text=str(m)[-160:]))

        def work():
            ok, detail = self._nano_pip_install(set_stage)
            if ok:
                self.after(0, lambda: stage.configure(text=_tr("Vox Turbo установлен ✅")))
                self.after(0, lambda: self._vox_pick_variant("turbo", None))
                self.after(2500, lambda: dlg.winfo_exists() and dlg.destroy())
            else:
                self.after(0, lambda d=detail: stage.configure(text=_tr("Не вышло: ") + str(d)[-200:]))
        threading.Thread(target=work, daemon=True).start()

    def _hf_download_progress(self, repo, dest, title, set_info, set_bar):
        """Скачать веса HF в папку приложения — ПОФАЙЛОВО и с докачкой.

        Почему не `snapshot_download` (17-18.11.26): на этой сети он то висел
        («1817 МБ готово» и тишина), то падал на симлинках (WinError 1314), то
        выдавал «установлено», не скачав файл. Качаем сами через `_fetch_file`:
        каждый файл докачивается с места обрыва (`<файл>.part`), прогресс —
        по общему объёму всех файлов репозитория."""
        os.makedirs(dest, exist_ok=True)
        # мусор от прежних snapshot_download (огромный .cache с недокачанными
        # блобами) — он же и сбивал с толку счётчик размера
        _junk = os.path.join(dest, ".cache")
        if os.path.isdir(_junk):
            shutil.rmtree(_junk, ignore_errors=True)
        from huggingface_hub import HfApi
        files = []
        try:
            mi = HfApi().model_info(repo, files_metadata=True)
            for s in mi.siblings:
                name = getattr(s, "rfilename", "") or ""
                if not name or name.startswith("."):
                    continue
                files.append((name, int(getattr(s, "size", 0) or 0)))
        except Exception as e:
            _flog(f"hf {repo}: список файлов не получен — {e}")
            raise RuntimeError(f"список файлов не получен: {e}")
        if not files:
            raise RuntimeError("в репозитории нет файлов")
        total = sum(sz for _, sz in files) or 1
        _flog(f"hf {repo}: файлов {len(files)}, всего {total / 1e6:.0f} МБ → {dest}")
        done_base = 0
        for name, size in files:
            path = os.path.join(dest, *name.split("/"))
            folder = os.path.dirname(path)
            if folder:
                os.makedirs(folder, exist_ok=True)
            have = os.path.getsize(path) if os.path.isfile(path) else 0
            if size and have == size:
                done_base += size
                self._ui(set_info, f"{done_base / 1e6:.0f} / {total / 1e6:.0f} МБ")
                self._ui(set_bar, min(0.99, done_base / total))
                continue
            url = f"https://huggingface.co/{repo}/resolve/main/{name}"

            def on_bytes(done, _file_total, _base=done_base, _size=size):
                got = _base + (_size if _size else done)
                if _size:
                    got = _base + min(done, _size)
                self._ui(set_info, f"{got / 1e6:.0f} / {total / 1e6:.0f} МБ")
                self._ui(set_bar, min(0.99, got / total))

            if not self._fetch_file(url, path, on_bytes):
                raise RuntimeError(f"не скачался файл {name}")
            done_base += size or (os.path.getsize(path) if os.path.isfile(path) else 0)
            _flog(f"hf {repo}: {name} готов ({done_base / 1e6:.0f} / {total / 1e6:.0f} МБ)")
        self._ui(set_info, f"{total / 1e6:.0f} / {total / 1e6:.0f} МБ")
        self._ui(set_bar, 1.0)
        _flog(f"hf {repo}: всё скачано")
    def _vox_settings_dialog(self):
        """Вкладка настроек Vox — как «Настройки Qwen», но про выбор варианта движка:
        быстрый Turbo или обычный Classic. Веса и голоса у них общие."""
        old = getattr(self, "_vox_cfg_dlg", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass
        dlg = ctk.CTkToplevel(self)
        self._vox_cfg_dlg = dlg
        dlg.title(_tr("Настройки Vox"))
        dlg.geometry("600x430")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        try:
            dlg.iconbitmap(self._asset_path("app.ico"))   # фирменный значок в шапке
        except Exception:
            pass
        dlg.configure(fg_color=COLOR_BG)   # фон окна в палитре приложения
        try:
            dlg.attributes("-topmost", True)
            dlg.after(500, lambda: dlg.attributes("-topmost", False))
        except Exception:
            pass
        ctk.CTkLabel(dlg, font=FONT_SMALL, text_color=COLOR_TEXT_MAIN, anchor="w",
                     justify="left", wraplength=560,
                     text=_tr("Варианты движка Vox — общая среда, веса и голоса. Turbo быстрее на ~50%; Vox Tiny — русская сборка; обычный — универсальный.")
                     ).pack(fill="x", padx=14, pady=(12, 4))
        cur = self._vox_variant_effective()
        for kind, title, desc in (
                ("turbo", "🚀 Vox Turbo", _tr("быстрее на ~50% · нужно 12 ГБ видеопамяти")),
                ("classic", "🎧 Vox", _tr("обычный вариант — достаточно 8 ГБ видеопамяти")),
                ("tiny", self.VOX_EXTRA_VARIANTS["tiny"]["title"],
                 _tr(self.VOX_EXTRA_VARIANTS["tiny"]["hint"])),
                ("voxen", self.VOX_EXTRA_VARIANTS["voxen"]["title"],
                 _tr(self.VOX_EXTRA_VARIANTS["voxen"]["hint"]))):
            fr = ctk.CTkFrame(dlg, fg_color="transparent")
            fr.pack(fill="x", padx=14, pady=4)
            _inst = self._vox_var_installed(kind)
            ctk.CTkLabel(fr, font=FONT_SMALL,
                         text_color=COLOR_TEXT_MAIN if kind == cur else COLOR_TEXT_SEC,
                         anchor="w",
                         text=title + ("   " + _tr("(работает)") if (kind == cur and _inst) else "")
                         ).pack(side="left")
            if not _inst:
                ctk.CTkButton(fr, text=_tr("Установить"), height=26, corner_radius=3,
                              font=FONT_TINY, fg_color="#c6763a", hover_color="#a95f2c",
                              text_color="#14100c",
                              command=lambda k=kind: self._vox_install_variant(k, dlg)
                              ).pack(side="right")
            elif kind != cur:
                ctk.CTkButton(fr, text=_tr("Переключить на него"), height=26, corner_radius=3,
                              font=FONT_TINY, fg_color=COLOR_BRAND,
                              hover_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT,
                              command=lambda k=kind: self._vox_pick_variant(k, dlg)
                              ).pack(side="right")
            ctk.CTkLabel(fr, font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w",
                         justify="left", wraplength=430, text=desc).pack(side="left", padx=(12, 0))
        ctk.CTkLabel(dlg, font=FONT_TINY, text_color=COLOR_RED, anchor="w", justify="left",
                     wraplength=560,
                     text=_tr("⚠ Vox — от 8 ГБ · Vox Tiny и Vox EN/中文 — лёгкие (4 ГБ) · Vox Turbo — от 12 ГБ")
                     ).pack(fill="x", padx=14, pady=(10, 0))
        ctk.CTkLabel(dlg, font=FONT_TINY, text_color=COLOR_TEXT_SEC, anchor="w", justify="left",
                     wraplength=560,
                     text=_tr("Первая фраза Turbo ~15–25 с (прогрев графического ядра), дальше — быстро")
                     ).pack(fill="x", padx=14, pady=(2, 8))

    def _vox_sr(self):
        m = self.vox_model
        if m is None:
            return int(getattr(self, "_turbo_sr", 0) or 48000)
        for attr in ("sample_rate", "target_sample_rate", "sampling_rate", "sr"):
            v = getattr(m, attr, None)
            if isinstance(v, int) and v > 0:
                return v
        return 24000

    def _vox_speed_factor(self):
        """Множитель скорости чтения: Turbo сам говорит в естественном темпе;
        Tiny и Vox EN/中文 (16 кГц) приводятся к эталонным 24 кГц FAIR; классика — исторический «×2»."""
        v = self._vox_variant_effective()
        if v == "turbo":
            return 1.0
        if v == "tiny":
            return VOX_TINY_SPEED
        info = self.VOX_EXTRA_VARIANTS.get(v) or {}
        if info.get("sr"):
            return float(info["sr"]) / 24000.0
        return VOX_BASE_SPEED

    def _vox_generate(self, text, ref_path, ref_text, fast=False, actual_rate=1.0,
                      cfg=None, steps=None):
        """cfg — насколько строго Vox следует тексту/описанию (cfg_value движка),
        steps — число шагов диффузии. Нужны для дизайна голоса: с ними тембр
        послушнее описанию. Turbo получает свои параметры при загрузке — там не трогаем."""
        if self.vox_model is None:
            if getattr(self, "vox_turbo", None) is None:
                raise RuntimeError(_tr("Движок Vox не загружен"))
            return self._vox_generate_turbo(text, ref_path, ref_text)
        m = self.vox_model
        t0 = time.time()

        # один раз выясняем, какие параметры реально работает
        if not hasattr(self, "_vox_step_key"):
            self._vox_step_key = None
            test_text = "тест"
            test_ref, test_rt = ref_path, ref_text
            for cand in ("num_inference_steps", "inference_steps", "diffusion_steps",
                         "num_steps", "steps", "n_steps", "max_steps",
                         "timesteps", "num_timesteps", "max_new_tokens"):
                try:
                    m.generate(text=test_text, prompt_wav_path=test_ref, prompt_text=test_rt,
                               **{cand: 4})
                    self._vox_step_key = cand
                    print(f"🎯 Найден параметр шагов: {cand}")
                    break
                except TypeError:
                    continue
                except Exception as e:
                    # TypeError — не тот аргумент; другие ошибки — попробовали, но что-то упало внутри
                    err = str(e).lower()
                    if "unexpected" in err or "argument" in err or "keyword" in err:
                        continue
                    # если ошибка внутренняя — значит, параметр принят, но значение не подошло
                    self._vox_step_key = cand
                    print(f"🎯 Параметр шагов (предположительно): {cand}")
                    break
            if self._vox_step_key is None:
                print("⚠️ Параметр шагов не найден — быстрый режим будет как обычный")

        # базовые комбинации аргументов
        base_variants = [
            dict(prompt_wav_path=ref_path, prompt_text=ref_text),
            dict(prompt_wav=ref_path, prompt_text=ref_text),
            dict(ref_wav_path=ref_path, ref_text=ref_text),
            dict(reference_wav=ref_path, reference_text=ref_text),
            dict(prompt_wav_path=ref_path),
            dict(),
        ]
        if self._vox_variant_effective() == "tiny":
            # ALEKAS 0.5B: рекомендован родной обученный голос — без референса
            base_variants = [dict(prompt_wav_path=None)] + base_variants

        # для быстрого режима: сначала пробуем мало шагов, потом обычные
        extras_list = []
        if fast and self._vox_step_key:
            extras_list += [{self._vox_step_key: 20}, {self._vox_step_key: 30}]
        extras_list.append({})  # обычный режим — всегда в конце

        # дизайн голоса: насколько строго модель держится описания (cfg_value) и
        # сколько шагов диффузии. Если движок такие параметры не принимает — откат.
        tuning = {}
        if cfg is not None:
            tuning["cfg_value"] = float(cfg)
        if steps is not None:
            tuning["inference_timesteps"] = int(steps)

        last = None
        for i, bv in enumerate(base_variants):
            for extra in extras_list:
                try:
                    try:
                        out = m.generate(text=text, **bv, **extra, **tuning)
                    except TypeError:
                        out = m.generate(text=text, **bv, **extra)
                    tag = f" ⚡ {self._vox_step_key}={list(extra.values())[0]}" if extra else ""
                    tune_tag = f" cfg={tuning.get('cfg_value', '—')} шагов={tuning.get('inference_timesteps', '—')}" if tuning else ""
                    print(f"⏱ VoxCPM2: фраза {len(text)} симв. за {time.time() - t0:.1f} сек · "
                          f"ускорение ×{actual_rate:.2f}{tag}{tune_tag} (вариант {i + 1})")
                    return out
                except TypeError as e:
                    last = e
                    continue
                except Exception as e:
                    last = e
                    continue
        raise Exception(f"VoxCPM2 generate не сработал: {last}")

    def _vox_synth_chunk(self, ch_clean, ref_wav, ref_text, fast, actual_rate, depth=0):
        """Синтез фразы. Если Vox выдал подозрительно короткое аудио — фраза делится
        пополам и синтезируется по частям (на коротких фразах модель не глотает хвост)."""
        if (self._vox_variant_effective() == "voxen"
                and not getattr(self, "_voxen_lang_noted", False)
                and re.search(r"[А-Яа-яЁё]", ch_clean or "")):
            self._voxen_lang_noted = True
            try:
                self.after(0, lambda: self.update_status(
                    "⚠ Vox EN/中文: только английский и китайский — русский текст читается с акцентом"))
            except Exception:
                pass
        out = self._vox_generate(ch_clean, ref_wav, ref_text, fast=fast, actual_rate=actual_rate)
        arr, sr = self._vox_to_int16(out)
        need = int(sr * max(0.3, len(ch_clean) * 0.035))
        if len(arr) >= need or depth >= 2 or len(ch_clean) < 60:
            if len(arr) < need:
                print(f"⚠️ Фраза {len(ch_clean)} зн. → {len(arr) / sr:.1f} с (мало, но дробим предел)")
            return arr, sr

        mid = len(ch_clean) // 2
        cut = ch_clean.rfind(" ", 0, mid + 40)
        if cut < 30:
            cut = ch_clean.rfind(",", 0, mid + 40)
        if cut < 30:
            cut = mid
        left, right = ch_clean[:cut].strip(), ch_clean[cut:].strip()
        if not left or not right:
            return arr, sr
        if left[-1] not in ".!?…:;":
            left += "."
        print(f"✂️ Фраза {len(ch_clean)} зн. оборвалась ({len(arr) / sr:.1f} с) — делю на "
              f"{len(left)} + {len(right)} зн.")
        a1, sr = self._vox_synth_chunk(left, ref_wav, ref_text, fast, actual_rate, depth + 1)
        a2, _ = self._vox_synth_chunk(right, ref_wav, ref_text, fast, actual_rate, depth + 1)
        gap = np.zeros(int(sr * 0.12), dtype=np.int16)
        return np.concatenate([a1, gap, a2]), sr

    def _vox_to_int16(self, out):
        if isinstance(out, (str, os.PathLike)) and os.path.exists(str(out)):
            with wave.open(str(out)) as w:
                sr = w.getframerate()
                ch = w.getnchannels()
                raw = w.readframes(w.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16)
            if ch > 1:
                arr = arr.reshape(-1, ch).mean(axis=1).astype(np.int16)
            return arr, sr
        if isinstance(out, (bytes, bytearray)):
            with wave.open(io.BytesIO(bytes(out))) as w:
                sr = w.getframerate()
                ch = w.getnchannels()
                raw = w.readframes(w.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16)
            if ch > 1:
                arr = arr.reshape(-1, ch).mean(axis=1).astype(np.int16)
            return arr, sr
        if hasattr(out, "detach"):
            out = out.detach().cpu().numpy()
        if isinstance(out, (list, tuple)):
            out = out[0]
            if hasattr(out, "detach"):
                out = out.detach().cpu().numpy()
        arr = np.asarray(out, dtype=np.float32).reshape(-1)
        if arr.max() <= 1.5:
            arr = np.clip(arr * 32767.0, -32768, 32767)
        return arr.astype(np.int16), self._vox_sr()

    def _resample_int16(self, arr, rate):
        if rate == 1.0 or len(arr) == 0:
            return arr
        n_new = max(1, int(len(arr) / rate))
        x_old = np.linspace(0, 1, len(arr))
        x_new = np.linspace(0, 1, n_new)
        return np.interp(x_new, x_old, arr).astype(np.int16)

    def _stretch_int16(self, arr, rate):
        """Ускорение через resample (тон меняется, но скорость работает)."""
        if abs(rate - 1.0) < 0.01 or len(arr) == 0:
            return arr
        # простой ресемпл: ускорение = меньше сэмплов
        n_new = max(1, int(len(arr) / rate))
        x_old = np.linspace(0, 1, len(arr))
        x_new = np.linspace(0, 1, n_new)
        result = np.interp(x_new, x_old, arr.astype(np.float32))
        print(f"🎚 Ускорение: {len(arr)} сэмплов → {len(result)} (×{rate:.2f})")
        return result.astype(np.int16)

    @staticmethod
    def _join_chunks(segs, sr, gap_ms=70, fade_ms=25):
        """Склеить фразы: короткая пауза + кроссфейд, чтобы стык не щёлкал и тембр не прыгал."""
        segs = [np.asarray(x, dtype=np.int16) for x in segs if len(x)]
        if not segs:
            return np.zeros(0, dtype=np.int16)
        gap = np.zeros(int(sr * gap_ms / 1000), dtype=np.int16)
        fade = max(1, int(sr * fade_ms / 1000))
        out = segs[0]
        for nxt in segs[1:]:
            n = min(fade, len(out) // 3, len(nxt) // 3)
            if n > 4:
                w = np.linspace(0.0, 1.0, n, dtype=np.float32)
                mixed = (out[-n:].astype(np.float32) * (1 - w) +
                         nxt[:n].astype(np.float32) * w).astype(np.int16)
                out = np.concatenate([out[:-n], mixed, gap, nxt[n:]])
            else:
                out = np.concatenate([out, gap, nxt])
        return out

    def _close_stream(self):
        s = self._sd_stream
        if s is not None:
            try:
                s.stop();
                s.close()
            except Exception:
                pass
            self._sd_stream = None

    # ================= PIPER =================

    # ================= QWEN3-TTS (GPU) =================

    def _qwen_combo_values(self):
        """Список голосов: встроенные тембры CustomVoice + слоты образцов."""
        return [QWEN_SPEAKERS[s][0] for s in QWEN_SPEAKERS] + self.voice_values("Qwen")

    def _show_qwen_tools(self, show):
        if show:
            # список голосов Qwen обязан быть на экране: он и якорь для ряда кнопок
            # (в режиме Vox он спрятан — раньше падение на before=скрытого ряда
            #  обрывало переключение движка, и на Qwen оставались голоса Vox, 11.11.26)
            if not self._tts_voice_row.winfo_manager():
                self._tts_voice_row.pack(fill="x", padx=12, pady=(0, 7), before=self.rate_row)
            self.qwen_row.pack(fill="x", padx=12, pady=(0, 6), before=self._tts_voice_row)
            try:   # у лёгкого 0.6B дизайна нет — кнопка затемнена, клик предложит сменить движок
                if "design" in self._qwen_repos():
                    self.btn_qwen_design.configure(fg_color=COLOR_FILL_SOFT,
                                                   hover_color=COLOR_BORDER,
                                                   text_color=COLOR_TEXT_MAIN)
                else:
                    self.btn_qwen_design.configure(fg_color=COLOR_CARD,
                                                   hover_color=COLOR_CARD,
                                                   text_color=COLOR_TEXT_SEC)
            except Exception:
                pass
            # «🎙 Образец голоса» — сразу после кнопок «Дизайн голоса»/«Настройки Qwen»
            self._show_custom_voice(True)
            # строка инструкции характера — под списком голосов, только для чтения
            self.qwen_instruct_row.pack(fill="x", padx=12, pady=(0, 6), before=self.rate_row)
            self._sync_qwen_instruct()
        else:
            self.qwen_row.pack_forget()
            self.qwen_instruct_row.pack_forget()

    def _vox_grid_items(self):
        """[(vid, info)] голосов Vox по номерам слотов; последним — пустой слот «+»."""
        items = []
        for vid, info in self._voice_items():
            if not isinstance(info, dict) or not info.get("name"):
                continue
            if not (info.get("path") and os.path.exists(info.get("path") or "")):
                continue                      # пустые слоты — одним чипом «+» в конце
            if self._voice_engine(info) != "Vox":
                continue
            items.append((vid, info))

        def num(item):
            try:
                return (0, int(item[0]))
            except Exception:
                return (1, str(item[0]))
        items.sort(key=num)
        for vid, info in self._voice_items():  # пустой слот всегда один (_ensure_empty_slot)
            if isinstance(info, dict) and not (info.get("path")
                                               and os.path.exists(info.get("path") or "")):
                items.append((vid, info))
                break
        return items

    def _open_vox_voice_palette(self):
        """Вылетающая палитра голосов Vox: чипы с ИМЕНАМИ голосов, ряд набивается
        по ширине палитры, дальше строится следующий (без прокрутки).
        Номера Ярослав забраковал: «вместо названий — цифры какие-то» (11.11.26)."""
        if getattr(self, "current_engine", "") != "Vox":
            return                             # палитра — только для движка Vox
        # повторный клик по полю при открытой палитре закрывает её (FocusOut
        # успевает сработать раньше команды — переоткрытие подавляем на 0.25 с)
        if time.time() - getattr(self, "_vox_palette_closed_at", 0) < 0.25:
            return
        old = getattr(self, "_vox_palette", None)
        if old is not None and old.winfo_exists():
            old.destroy()
        pal = ctk.CTkToplevel(self)
        self._vox_palette = pal
        pal.title("")
        pal.transient(self)                    # без отдельной кнопки в панели задач
        pal.overrideredirect(True)             # без рамки — просто «вылетевший» список
        pal.configure(fg_color=COLOR_CARD)
        try:
            pal.attributes("-topmost", True)
        except Exception:
            pass
        fr = ctk.CTkFrame(pal, fg_color=COLOR_CARD, corner_radius=6,
                          border_width=1, border_color=COLOR_BORDER)
        fr.pack(fill="both", expand=True, padx=1, pady=1)
        g = ctk.CTkFrame(fr, fg_color="transparent")
        g.pack(fill="x", padx=5, pady=5)
        cur = self.tts_combo.get()
        target_w = 620                         # ширина палитры: имена не режем
        cur_row = ctk.CTkFrame(g, fg_color="transparent")
        cur_row.pack(fill="x")
        used = 0
        for vid, info in self._vox_grid_items():
            name = info.get("name") or ""
            empty = not (info.get("path") and os.path.exists(info.get("path") or ""))
            label = "+" if empty else name
            w_est = 30 + int(6.8 * len(label))  # прикидка ширины чипа под 10pt
            if used and used + w_est > target_w:   # ряд заполнен — строим следующий
                cur_row = ctk.CTkFrame(g, fg_color="transparent")
                cur_row.pack(fill="x")
                used = 0
            sel = (name == cur)
            b = ctk.CTkButton(
                cur_row, text=label, width=w_est - 10, height=22, corner_radius=3,
                font=FONT_TINY,
                fg_color=COLOR_BRAND if sel else (COLOR_CARD if empty else COLOR_CARD2),
                hover_color=COLOR_BRAND_HOVER if sel else COLOR_SELECT,
                text_color=COLOR_ON_ACCENT if sel else (COLOR_TEXT_SEC if empty else COLOR_TEXT_MAIN),
                border_width=1 if empty else 0, border_color=COLOR_BORDER,
                command=lambda name=name: self._vox_palette_pick(name))
            b.pack(side="left", padx=2, pady=2)
            used += w_est
        pal.bind("<Escape>", lambda e: self._close_vox_palette())
        opened = time.time()

        def on_focus_out(_e):
            # фокус ушёл ВНУТРЬ палитры (клик по чипу: CTk на <Button-1> переводит
            # фокус на кликнутый виджет) — это не уход, палитру не закрываем
            try:
                w = self.focus_get()
                if w is not None and w.winfo_toplevel() is pal:
                    return
            except Exception:
                pass
            # гонка фокуса при клике сразу после открытия тоже не должна закрывать
            if time.time() - opened > 0.45:
                self._close_vox_palette()
        pal.bind("<FocusOut>", on_focus_out)
        # позиция — сразу под полем голоса; у краёв экрана палитра подвинется
        pal.update_idletasks()
        try:
            bx, by = self.vox_voice_btn.winfo_rootx(), self.vox_voice_btn.winfo_rooty()
            bh = self.vox_voice_btn.winfo_height()
            pw, ph = pal.winfo_reqwidth(), pal.winfo_reqheight()
            sw, sh = pal.winfo_screenwidth(), pal.winfo_screenheight()
            x = max(8, min(bx, sw - pw - 8))
            y = by + bh + 2
            if y + ph > sh - 8:
                y = max(8, by - ph - 2)
            pal.geometry(f"+{x}+{y}")
            pal.deiconify()
            pal.lift()
        except Exception:
            pass

        def reassert():
            try:
                if pal.winfo_exists():
                    pal.lift()
                    pal.focus_force()
            except Exception:
                pass
        try:
            pal.focus_force()
        except Exception:
            pass
        pal.after(220, reassert)

    def _close_vox_palette(self):
        pal = getattr(self, "_vox_palette", None)
        if pal is not None:
            try:
                if pal.winfo_exists():
                    pal.destroy()
            except Exception:
                pass
            self._vox_palette = None
            self._vox_palette_closed_at = time.time()   # гасит переоткрытие от того же клика

    def _vox_palette_pick(self, name):
        """Клик по чипу в палитре = выбор голоса; палитра закрывается."""
        self._close_vox_palette()
        self._pick_voice(name)

    def _pick_voice(self, name):
        """Выбор голоса: тот же путь, что у выпадающего списка."""
        if self.current_engine != "Vox":
            return                             # палитра живёт только на Vox
        self.tts_combo.set(name)
        self.on_tts_change(name)
        if self.current_engine == "Vox":
            self._sync_vox_voice_field(name)

    def _sync_vox_voice_field(self, name=None):
        """Поле голоса в карточке: имя на кнопке + строка «имя — описание» (как у Qwen)."""
        try:
            if getattr(self, "current_engine", "") == "Vox":
                btn = getattr(self, "vox_voice_btn", None)
                if btn is not None:
                    btn.configure(text=f"▾ {name or self.tts_combo.get() or ''}".rstrip())
        except Exception:
            pass
        e = getattr(self, "vox_voice_desc", None)
        if e is None:
            return
        txt = ""
        try:
            if getattr(self, "current_engine", "") == "Vox":
                name = name or self.current_tts_name or self.tts_combo.get()
                _vid, info = self._find_voice(name)
                if isinstance(info, dict):
                    if not (info.get("path") and os.path.exists(info.get("path") or "")):
                        txt = _tr("пустой слот — нажми «+», чтобы записать или смоделировать голос")
                    else:
                        d = str(info.get("desc") or info.get("instruct") or "").strip()
                        # у голосов, сохранённых до 11.11.26, в подписи осталась короткая
                        # русская метка чипа — показываем полное английское описание, по
                        # которому голос сгенерирован (просьба Ярослава)
                        d = dict(VOX_DESIGN_PRESETS).get(d) or d
                        # имя тут не нужно — оно и так видно на поле голоса
                        txt = d or _tr("клон по образцу записи")
        except Exception:
            txt = ""
        try:
            e.configure(state="normal")
            e.delete(0, "end")
            if txt:
                e.insert(0, txt[:200])
            e.configure(state="readonly")
        except Exception:
            pass

    def _show_vox_tools(self, show):
        """Строка настроек Vox — как «Настройки Qwen», но для переключения варианта движка.
        ✨ Дизайн голоса (10.11.26) — рядом с настройками, по образцу Qwen-ряда.
        Голоса Vox (11.11.26) — сеткой чипов-номеров вместо дропдауна: без прокрутки,
        15 в ряду, дальше следующий ряд; под сеткой описание, как у Qwen."""
        if show:
            # якорь — ползунок скорости: он всегда на экране, а список голосов в
            # режиме Vox скрыт (падение на before=скрытого виджета обрывало
            # переключение движков — Ярослав, 11.11.26)
            self.vox_row.pack(fill="x", padx=12, pady=(0, 6), before=self.rate_row)
            self.btn_vox_design.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 3))
            self.btn_vox_cfg.grid(row=1, column=0, columnspan=2, sticky="ew")
            try:
                self.btn_vox_cfg.configure(text=_tr("⚙ Настройки Vox" + self._vox_var_name()))
            except Exception:
                pass
            # дропдаун прячем, вместо него — поле с вылетающей палитрой
            self._tts_voice_row.pack_forget()
            # «🎙 Образец голоса» — наверх, сразу после кнопок Дизайна (просьба Ярослава)
            self._show_custom_voice(True)
            self.vox_field_row.pack(fill="x", padx=12, pady=(0, 7), before=self.rate_row)
            self._sync_vox_voice_field()
        else:
            self.vox_row.pack_forget()
            self.vox_field_row.pack_forget()
            self._close_vox_palette()
            # вернуть дропдаун остальным движкам, если он был скрыт
            if not self._tts_voice_row.winfo_manager():
                self._tts_voice_row.pack(fill="x", padx=12, pady=(0, 7), before=self.rate_row)

    def _sync_qwen_instruct(self):
        """Поле инструкции в карточке — read-only зеркало паспорта текущего голоса."""
        e = getattr(self, "qwen_instruct", None)
        if e is None:
            return
        txt = ""
        try:
            if getattr(self, "current_engine", "") == "Qwen":
                name = self.current_tts_name or self.tts_combo.get()
                if name in QWEN_BY_DISPLAY:
                    # встроенный тембр: его паспорт — пол и характер из справочника
                    _sid, gen, desc = QWEN_BY_DISPLAY[name]
                    txt = f"{gen}, {desc}"
                else:
                    _vid, info = self._find_voice(name)
                    if isinstance(info, dict):
                        # зеркало показывает то, что реально уйдёт в модель
                        txt = self._qwen_instruct_xlat(info.get("instruct") or "")
        except Exception:
            txt = ""
        try:
            e.configure(state="normal")
            e.delete(0, "end")
            if txt:
                e.insert(0, txt[:200])
            e.configure(state="readonly")
        except Exception:
            pass

    def _qwen_installed(self):
        if getattr(self, "_qwen_inst_ok", False):
            return True
        self._vox_syspath()       # пакет живёт в переносимой GPU-среде (vox/site)
        _sox_stub_if_needed()     # sox рвёт импорт qwen_tts в pythonw (WinError 50)
        try:
            import qwen_tts  # noqa: F401
            self._qwen_inst_ok = True
            return True
        except Exception as e:
            # импорт споткнулся (гонка потоков, временный сбой) — проверяем пакет
            # прямо на диске: если он стоит, НЕ показываем «не установлен»
            on_disk = False
            try:
                _, _, site_dir = self._vox_paths()
                cands = [os.path.join(site_dir, "qwen_tts")]
                cands += [os.path.join(p, "qwen_tts") for p in sys.path
                          if p.endswith("site-packages")]
                on_disk = any(os.path.isdir(c) for c in cands)
            except Exception:
                pass
            if not getattr(self, "_qwen_tb_logged", False):
                self._qwen_tb_logged = True   # один полный трейс — не спамить журнал
                import traceback as _tb
                _flog("qwen_tts импорт не прошёл | на диске=%s\n%s"
                      % (on_disk, _tb.format_exc()))
            return bool(on_disk)

    # что ставим в переносимую GPU-среду вместе с движком Qwen.
    # torch не трогаем НИКОГДА: pip иначе тянет свежий CPU-торч поверх рабочей
    # сборки 2.5.1+cu121 и ломает Vox (проверено на живом окружении)
    QWEN_PKG_PINS = ["qwen-tts==0.1.1", "transformers==4.57.3",
                     "tokenizers==0.22.2", "accelerate==1.12.0",
                     "huggingface-hub==0.36.2", "safetensors==0.8.0"]
    # каталоги этих пакетов в оверлее — их чистим перед установкой
    QWEN_PKG_DIRS = ["qwen_tts", "transformers", "tokenizers", "accelerate",
                     "huggingface_hub", "safetensors"]
    QWEN_PKG_EXTRA = ["librosa", "einops", "onnxruntime", "gradio",
                      "sox", "soxr", "pydub", "soundfile"]

    def _qwen_pip_install(self, on_line=None):
        """Поставить пакет qwen-tts в переносимую GPU-среду (vox/site). (ok, хвост)"""
        _, py_dir, site_dir = self._vox_paths()
        py_exe = os.path.join(py_dir, "python.exe")
        if not os.path.isfile(py_exe):
            return False, _tr("GPU-среда не установлена — сначала нужен движок Vox.")
        need = 20.0 if self.qwen_size != "0.6B" else 10.0
        free = self._free_gb(site_dir)
        if free is not None and free < need:
            return False, (f"Мало свободного места: {free:.1f} ГБ. "
                           f"Для Qwen {self.qwen_size} нужно около {need:.0f} ГБ.")
        # 0) pip --target НЕ перезаписывает готовые каталоги: старый пакет остался бы
        #    лежать рядом с новым dist-info и отравил бы среду. Свои пинованные
        #    пакеты уводим в бэкап (а не удаляем): при обрыве вернём на место —
        #    иначе отмена оставляла среду без transformers (случай 11.12.26).
        backups = []
        for nm in self.QWEN_PKG_DIRS:
            items = [os.path.join(site_dir, nm)]
            items += glob.glob(os.path.join(site_dir, nm + "-*.dist-info"))
            for d in items:
                if not os.path.exists(d):
                    continue
                bak = d + ".qwenbak"
                try:
                    if os.path.isdir(bak):
                        shutil.rmtree(bak, ignore_errors=True)
                    elif os.path.exists(bak):
                        os.remove(bak)
                    os.replace(d, bak)
                    backups.append((d, bak))
                except Exception:
                    pass

        def restore():
            for d, bak in backups:
                try:
                    if not os.path.exists(bak):
                        continue
                    if os.path.exists(d):
                        if os.path.isdir(d):
                            shutil.rmtree(d, ignore_errors=True)
                        else:
                            os.remove(d)
                    os.replace(bak, d)
                except Exception:
                    pass

        def drop_backups():
            for _d, bak in backups:
                try:
                    if os.path.isdir(bak):
                        shutil.rmtree(bak, ignore_errors=True)
                    elif os.path.exists(bak):
                        os.remove(bak)
                except Exception:
                    pass

        # 1) пинованные пакеты: --no-deps, чтобы pip не притащил свежий torch
        ok, out = self._run_py(
            [py_exe, "-m", "pip", "install", "--no-warn-script-location",
             "--progress-bar", "raw", "--upgrade", "--no-deps",
             "--target", site_dir] + self.QWEN_PKG_PINS,
            on_line)
        if not ok:
            restore()
            return False, "pip install qwen-tts:\n" + out
        # 2) вспомогательные библиотеки qwen-tts (torch не тянут): добираем недостающие
        ok2, out2 = self._run_py(
            [py_exe, "-m", "pip", "install", "--no-warn-script-location",
             "--progress-bar", "raw", "--target", site_dir] + self.QWEN_PKG_EXTRA,
            on_line)
        if not ok2:
            restore()
            return False, "pip install qwen-tts (доп. пакеты):\n" + out2
        # проверяем и целостность transformers: без models/llama Qwen тоже упадёт
        code = ("import sys; sys.path.insert(0, r'%s'); import qwen_tts, transformers; "
                "import transformers.models.llama as _llama; "
                "print('QWENOK', qwen_tts.__file__, transformers.__version__)" % site_dir)
        ok, out = self._run_py([py_exe, "-c", code], on_line)
        if ok and "QWENOK" in out:
            drop_backups()
            self._vox_syspath()   # чтобы импорт был виден и окну приложения
        else:
            restore()
        return (ok and "QWENOK" in out), out[-600:]

    def _qwen_check_import(self):
        if not self._qwen_installed():
            raise Exception(_tr("Пакет qwen-tts не установлен — движок Qwen недоступен."))

    def _qwen_dir(self):
        return os.path.join(self.BASE_DIR, "models_qwen")

    def _qwen_repos(self):
        """Репозитории чекпойнтов для текущего размера движка (0.6B — без дизайна)."""
        return QWEN_MODELS_06 if self.qwen_size == "0.6B" else QWEN_MODELS

    def _qwen_path(self, kind):
        return os.path.join(self._qwen_dir(), self._qwen_repos()[kind].split("/")[-1])

    def _qwen_ready(self, kind):
        if kind not in self._qwen_repos():
            return False
        d = self._qwen_path(kind)
        return bool(os.path.exists(os.path.join(d, ".qwen_ok"))
                    and os.path.exists(os.path.join(d, "config.json")))

    def _qwen_fetch(self, kinds, on_progress=None, cancel=None):
        """Скачать недостающие модели Qwen с Hugging Face в models_qwen (качка через .part)."""
        import json as _json
        kinds = [k for k in kinds if k in self._qwen_repos() and not self._qwen_ready(k)]
        if not kinds:
            return
        os.makedirs(self._qwen_dir(), exist_ok=True)
        for kind in kinds:
            repo = self._qwen_repos()[kind]
            d = self._qwen_path(kind)
            os.makedirs(d, exist_ok=True)
            try:
                r = _http_get(QWEN_HF_TREE.format(repo=repo), timeout=30)
                entries = _json.loads(r.text)
            except Exception as e:
                raise Exception(f"Не удалось получить список файлов модели Qwen: {e}")
            files = [(e["path"], int(e.get("size") or 0)) for e in entries
                     if e.get("type") in ("blob", "file")
                     and e["path"].lower().endswith(QWEN_EXT)]
            if not files:
                raise Exception("Qwen: сервер вернул пустой список файлов.")
            total = sum(sz for _n, sz in files) or 1
            prog = {"done": 0}
            for name, size in files:
                if cancel is not None and cancel.is_set():
                    raise Cancelled()
                dest = os.path.join(d, *name.split("/"))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                if os.path.exists(dest) and size and os.path.getsize(dest) == size:
                    prog["done"] += size
                    continue
                if on_progress:
                    on_progress(min(99.0, 100.0 * prog["done"] / total), name)
                print(f"⬇ Qwen {kind}: {name}")

                def _tick(n, _name=name):
                    prog["done"] += n
                    if on_progress:
                        on_progress(min(99.0, 100.0 * prog["done"] / total), _name)

                self._fetch_file(QWEN_HF_FILE.format(repo=repo, file=name), dest,
                                 on_bytes=_tick, cancel=cancel)
            with open(os.path.join(d, ".qwen_ok"), "w", encoding="utf-8") as f:
                f.write(repo)
            print(f"✅ Модель Qwen {kind} на месте")

    def _qwen_prepare(self):
        """Выбран движок Qwen: проверить модели, предложить докачать."""
        if not self._qwen_installed():
            return
        missing = [k for k in ("custom", "base", "design")
                   if k in self._qwen_repos() and not self._qwen_ready(k)]
        if not missing:
            self.update_status(_tr("Qwen3-TTS: модели на месте."))
            return
        self._first_run_setup(self.qwen_size)   # докачка через окно установки

    def _qwen_device_dtype(self):
        import torch
        want = str(self.qwen_cfg.get("device") or "auto")
        has_gpu = torch.cuda.is_available()
        if want == "cpu" or not has_gpu:
            return "cpu", torch.float32
        prec = str(self.qwen_cfg.get("precision") or "bf16")
        if prec == "fp32":
            return "cuda", torch.float32
        if prec == "fp16":
            return "cuda", torch.float16
        return "cuda", torch.bfloat16

    def _qwen_model(self, kind):
        if kind not in self._qwen_repos():
            raise Exception(_tr("Режим недоступен на лёгком движке Qwen 0.6B — "
                                "поставьте 1.7B в «Настройки Qwen»."))
        if not self._qwen_ready(kind):
            raise Exception(f"Модель Qwen {kind} не скачана.")
        cached = self._qwen_models.get(kind)
        if cached is not None:
            return cached
        # Не держим две голосовые модели: другие режимы Qwen, а также Vox/Piper — из памяти
        if any(k != kind for k in self._qwen_models):
            self._qwen_free()
        self._unload_tts_models(keep="Qwen")
        dev, dt = self._qwen_device_dtype()
        self._safe_ui(lambda: self.update_status("⏳ Загрузка Qwen3-TTS (веса ~5 ГБ)..."))
        try:
            _sox_stub_if_needed()
            from qwen_tts import Qwen3TTSModel
        except Exception:
            import traceback as _tb
            _flog("Qwen3TTSModel импорт не прошёл\n" + _tb.format_exc())
            raise
        path = self._qwen_path(kind)
        try:
            m = Qwen3TTSModel.from_pretrained(path, device_map=dev, torch_dtype=dt)
        except Exception as e:
            if dev != "cpu":
                print(f"⚠️ Qwen на GPU не поднялся ({e}) — пробую CPU")
                import torch as _t
                m = Qwen3TTSModel.from_pretrained(path, device_map="cpu", torch_dtype=_t.float32)
            else:
                raise
        self._qwen_models[kind] = m
        self._qwen_prompt_cache.clear()   # промпты старого экземпляра модели невалидны
        self._safe_ui(lambda k=kind: self.update_status(f"✅ Qwen3-TTS ({k}) готова ({dev})."))
        return m

    def _qwen_free(self):
        """Отпустить VRAM/CUDA-кэш: модели Qwen тяжёлые."""
        import gc
        self._qwen_models.clear()
        self._qwen_prompt_cache.clear()
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass

    def _unload_tts_models(self, keep=None):
        """Выгрузить голосовые модели из памяти, оставив только движок keep.
        Две TTS-модели одновременно не держим (просьба Ярослава, 07.11.26)."""
        freed = []
        if keep != "Vox" and self.vox_model is not None:
            self.vox_model = None
            self.vox_name = None
            freed.append("Vox")
        if keep != "Vox" and getattr(self, "vox_turbo", None) is not None:
            self._turbo_shutdown()
            freed.append("Vox Turbo")
        if keep != "Qwen" and getattr(self, "_qwen_models", None):
            self._qwen_free()
            freed.append("Qwen")
        if keep != "Piper" and self.tts_voice is not None:
            self.tts_voice = None
            self.current_tts_name = None
            freed.append("Piper")
        if freed:
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
            _flog("tts: выгружены из памяти %s (оставлен движок %s)"
                  % (", ".join(freed), keep or "—"))
        return freed

    def _qwen_prompt(self, model, vid, info):
        """Готовый промпт клона для голоса-образца (кэшируется: создаётся 1 раз на голос)."""
        path = (info or {}).get("path") or ""
        if not path or not os.path.exists(path):
            raise Exception("Образец голоса не найден — перезапишите его через «🎙 Образец голоса».")
        key = f"{vid}|{path}|{bool((info or {}).get('text'))}"
        cache = self._qwen_prompt_cache
        if key in cache:
            return cache[key]
        ref_text = ((info or {}).get("text") or "").strip()
        if ref_text:
            try:
                prompt = model.create_voice_clone_prompt(ref_audio=path, ref_text=ref_text)
            except Exception as e:
                print(f"⚠️ Промпт клона по образцу+тексту не принят ({e}) — режим x-vector")
                prompt = model.create_voice_clone_prompt(ref_audio=path, x_vector_only_mode=True)
        else:
            prompt = model.create_voice_clone_prompt(ref_audio=path, x_vector_only_mode=True)
        cache.clear()   # держим промпт только текущего голоса: чужой промпт портит тембр
        cache[key] = prompt
        return prompt

    def _qwen_to_int16(self, wavs):
        w = wavs[0] if isinstance(wavs, (list, tuple)) and wavs else wavs
        if hasattr(w, "detach"):
            w = w.detach().cpu().numpy()
        arr = np.asarray(w, dtype=np.float32).reshape(-1)
        if arr.size == 0:
            return arr.astype(np.int16)
        peak = float(np.abs(arr).max())
        if peak <= 1.5:
            gain = (32767.0 / max(peak, 1e-6)) if peak < 0.5 else 32767.0
            arr = np.clip(arr * gain, -32768, 32767)
        return arr.astype(np.int16)

    def _qwen_seed_saved(self):
        try:
            return max(0, min(2_000_000_000, int(self.qwen_seed_var.get() or 0)))
        except Exception:
            return 0

    def _qwen_new_run_seed(self):
        """Зерно на прогон: фиксированное из настроек или новое, чтобы дубли различались."""
        base = self._qwen_seed_saved()
        if base and bool(self.qwen_fixed_var.get()):
            self._qwen_run_seed = base
        else:
            self._qwen_runs += 1
            self._qwen_run_seed = (base + self._qwen_runs * 7919) % 2_000_000_000
        try:
            import torch
            torch.manual_seed(self._qwen_run_seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(self._qwen_run_seed)
        except Exception:
            pass
        print(f"🎲 Qwen seed: {self._qwen_run_seed}"
              + (" (фикс.)" if base and bool(self.qwen_fixed_var.get()) else ""))

    def _qwen_call(self, fn, **kw):
        """Вызов API пакета со срезанием kwargs, которых нет в этой версии пакета."""
        while True:
            try:
                return fn(**kw)
            except TypeError as e:
                msg = str(e)
                dropped = False
                for bad in ("instruct", "language", "voice_clone_prompt", "non_streaming_mode"):
                    if bad in msg and bad in kw:
                        kw.pop(bad)
                        dropped = True
                        print(f"⚠️ qwen-tts не принимает {bad} — пробую без него")
                        break
                if not dropped:
                    raise

    def _qwen_instruct_xlat(self, text):
        """Паспорт голоса -> английская инструкция для Qwen (плейбук, 11.11.26).

        Qwen проектирует тембр по текстовой инструкции, и надёжнее всего она
        работает по-английски: примеры `instruct` в документации английские,
        «support excels in Chinese and English». Русский для модели — язык РЕЧИ,
        его она берёт из текста, поэтому описание тембра держим английским, а
        русские формулировки, записанные в паспортах голосов раньше, переводим
        здесь. Порядок: целая подпись чипа -> целые фразы -> основы слов (ловят
        падежи) -> служебные слова в мусор. Чего в словаре нет, остаётся как
        есть: это видно в карточке голоса, додумывать перевод не будем.
        """
        t = str(text or "").strip()
        if not t or not re.search(r"[а-яё]", t, re.I):
            return t                                  # уже по-английски
        whole = dict(VOX_DESIGN_PRESETS).get(t)       # русская подпись чипа целиком
        if whole:
            return whole
        s = t.lower().replace("\u0451", "е")
        s = re.sub(r"\b(\d{1,3})\s*(?:лет|года|год)\b", r"\1 years old", s)
        for ph, en in QWEN_DESIGN_RU2EN:
            s = re.sub(r"\b%s\b" % re.escape(ph), en, s)
        for st, en in QWEN_DESIGN_RU2EN_STEMS:
            s = re.sub(r"\b%s\w*" % re.escape(st), en, s)

        def _stop(m):
            return "" if m.group(0) in QWEN_DESIGN_STOP else m.group(0)
        s = re.sub(r"\b[а-я]+\b", _stop, s)
        s = re.sub(r"[,;]\s*[,;]+", ",", s)
        s = re.sub(r"\s+", " ", s).strip(" ,;")
        seen, out = set(), []
        for part in s.split(","):      # «мужской голос, мужчина» — не дважды
            q = part.strip()
            if q and q not in seen:
                seen.add(q)
                out.append(q)
        return ", ".join(out) or t

    def _qwen_instruct_for(self, emo_label, user_instr, vpack=None):
        parts = []
        if emo_label:
            parts.append(EMOTION_TAB.get(emo_label, ("", ""))[0])
        info = (vpack or (None, None))[1] or {}
        own = self._qwen_instruct_xlat(info.get("instruct") or "")   # «паспорт» голоса из Дизайна
        if own:
            parts.append(own)
        if user_instr:
            parts.append(user_instr)
        s = ", ".join(p for p in parts if p).strip()
        return s or None

    def _split_emotion_segments_qwen(self, text):
        """[(метка эмоции|None, кусок)] — как у Vox, но эмоция подмешивается в instruct,
        а не в образец голоса: EMOTION_TAB даёт английскую инструкцию прямо из справочника."""
        if not EMOTION_TAB:
            return [(None, text)]
        by_stem = {self._emo_stem(label): label for label in EMOTION_TAB}
        parts, pos, cur = [], 0, None
        for m in re.finditer(r"\(([^()]{1,40})\)", text):
            word = (re.split(r"[\s,;:]+", m.group(1).strip()) or [""])[0]
            label = by_stem.get(self._emo_stem(word)) if word else None
            if not label:
                continue                     # не наша эмоция — скобки остаются в тексте
            frag = text[pos:m.start()]
            if frag.strip():
                parts.append((cur, frag))
            cur, pos = label, m.end()
        rest = text[pos:]
        if rest.strip():
            parts.append((cur, rest))
        if not parts:
            return [(None, text)]
        out = []
        for emo, frag in parts:
            if not emo:
                out.append((None, frag))
                continue
            sentences = [s for s in re.split(r"(?<=[.!?…])[ \t]+", frag) if s.strip()]
            if sentences:
                out.append((emo, sentences[0]))
                out.extend((None, s) for s in sentences[1:])
        return out or [(None, text)]

    def _qwen_voice_for(self, name):
        """(spk_id, vpack, kind) по имени голоса — для реплик «Книги по голосам»."""
        if name in QWEN_DISPLAY:
            if not self._qwen_ready("custom"):
                self._qwen_fetch(["custom"], cancel=self.cancel_event)
            return QWEN_BY_DISPLAY[name][0], None, "custom"
        _vid, _info = self._find_voice(name)
        if not _info or not (_info.get("path") and os.path.exists(_info.get("path") or "")):
            raise Exception(f"голос «{name}» пуст")
        if not self._qwen_ready("base"):
            self._qwen_fetch(["base"], cancel=self.cancel_event)
        return None, (_vid, _info), "base"

    def _qwen_synth_chunk(self, model, spk_id, vpack, ch_clean, emo_label, user_instr, lang):
        instruct = self._qwen_instruct_for(emo_label, user_instr, vpack)
        cfg = self.qwen_cfg
        common = dict(do_sample=True,
                      max_new_tokens=int(cfg["max_new_tokens"]),
                      top_p=float(cfg["top_p"]), top_k=int(cfg["top_k"]),
                      temperature=float(cfg["temperature"]),
                      repetition_penalty=float(cfg["repetition_penalty"]),
                      non_streaming_mode=True)
        if spk_id:   # встроенный тембр CustomVoice
            wavs, sr = self._qwen_call(model.generate_custom_voice, text=ch_clean,
                                       speaker=spk_id, language=lang, instruct=instruct,
                                       **common)
        else:        # клон по образцу (Base)
            vid, info = vpack
            prompt = self._qwen_prompt(model, str(vid), info or {})
            wavs, sr = self._qwen_call(model.generate_voice_clone, text=ch_clean,
                                       voice_clone_prompt=prompt, instruct=instruct,
                                       language=lang, **common)
        return self._qwen_to_int16(wavs), int(sr)

    def _qwen_size_menu(self, event):
        """ПКМ по «Дизайн голоса»: выбор движка Qwen — 4 ГБ или 6–8 ГБ."""
        menu = Menu(self, tearoff=0)
        _style_tk_menu(menu)
        cur = self.qwen_size
        menu.add_command(label=("\u2705 " if cur == "0.6B" else "    ") +
                         _tr("Движок 0.6B \u2014 клон по образцу, нужно 4 ГБ (≈5 ГБ)"),
                         command=lambda: self._qwen_switch_size("0.6B"))
        menu.add_command(label=("\u2705 " if cur == "1.7B" else "    ") +
                         _tr("Движок 1.7B \u2014 клон + дизайн голоса по промту, "
                             "нужно 6\u20138 ГБ (≈13,5 ГБ)"),
                         command=lambda: self._qwen_switch_size("1.7B"))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    def _qwen_switch_size(self, size):
        """Сменить размер движка Qwen; если модели не скачаны — сначала спросить."""
        if size == self.qwen_size:
            return
        self.qwen_size = size
        missing = [k for k in self._qwen_repos() if not self._qwen_ready(k)]
        if missing:
            self.qwen_size = "1.7B" if size == "0.6B" else "0.6B"
            self._qwen_size_dl_offer(size, missing)
            return
        self._qwen_apply_size(size)

    def _qwen_apply_size(self, size):
        """Применить размер движка и докачать недостающие модели в фоне."""
        self.qwen_size = size
        self.save_settings()
        if self.current_engine == "Qwen":
            self._show_qwen_tools(True)
        missing = [k for k in self._qwen_repos() if not self._qwen_ready(k)]
        if not missing:
            self._ui(self.update_status, f"\u2705 Qwen {size}")
            return

        def work():
            try:
                if not self._qwen_installed():
                    ok_pkg, out_pkg = self._qwen_pip_install()
                    if not ok_pkg:
                        self._ui(self.update_status,
                                 f"\u274c qwen-tts: {out_pkg[-140:]}")

                def qprog(p, name):
                    self._ui(self.update_status,
                             f"Qwen {size}: {p:.0f}% \u00b7 {name}")
                self._qwen_fetch(missing, on_progress=qprog)
                self._ui(self.update_status, f"\u2705 Qwen {size} \u2713")
                self._ui(self._refresh_voices)
            except Cancelled:
                self._ui(self.update_status, _tr("Qwen докачка отменена"))
            except Exception as e:
                self._ui(self.update_status, f"\u274c Qwen: {e}")

        threading.Thread(target=work, daemon=True).start()

    def _qwen_size_dl_offer(self, size, missing):
        """Движок {size} не скачан — окно первичной установки с нужной галочкой."""
        self._first_run_setup(size)

    def _qwen_design_size_offer(self):
        """Дизайн голоса требует движок 1.7B: показать требования и VRAM пользователя."""
        gname, gvram = self._gpu_summary()
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Дизайн голоса"))
        dlg.geometry("540x230")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        ctk.CTkLabel(dlg, text=_tr("Дизайн голоса доступен у движка Qwen 1.7B"),
                     font=FONT_SUBHEADER, text_color=COLOR_HEAD).pack(pady=(12, 4))
        ctk.CTkLabel(dlg, text=_tr("Нужно 6\u20138 ГБ видеопамяти"),
                     font=(FONT_FAMILY, 13, "bold"),
                     text_color=COLOR_TEXT_MAIN).pack()
        if gname:
            ok = gvram >= 5.5
            ctk.CTkLabel(dlg, text=f"\U0001f5a5 {gname} \u2014 {gvram:.1f} "
                                   + _tr("ГБ видеопамяти"),
                         font=FONT_SMALL,
                         text_color=COLOR_GOLD if ok else COLOR_RED).pack(pady=(8, 1))
            if not ok:
                ctk.CTkLabel(dlg, text=_tr("Вашей видеопамяти может не хватить"),
                             font=FONT_TINY, text_color=COLOR_RED).pack()
        else:
            ctk.CTkLabel(dlg, text=_tr("\U0001f5a5 Видеокарта не найдена \u2014 "
                                       "дизайн голоса не сможет работать"),
                         font=FONT_SMALL, text_color=COLOR_RED).pack(pady=(8, 1))
        row = ctk.CTkFrame(dlg, fg_color="transparent")
        row.pack(pady=(12, 10))
        ctk.CTkButton(row, text=_tr("Установить движок 1.7B (\u224813,5 ГБ)"),
                      width=240, height=32, corner_radius=3, font=FONT_SMALL,
                      fg_color="#c6763a", hover_color="#a95f2c",
                      text_color=COLOR_TEXT_MAIN,
                      command=lambda: (self._qwen_switch_size("1.7B"),
                                       dlg.destroy())).pack(side="left")
        ctk.CTkButton(row, text=_tr("Закрыть"), width=100, height=32,
                      corner_radius=3, font=FONT_SMALL, fg_color=COLOR_FILL_SOFT,
                      hover_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                      command=dlg.destroy).pack(side="left", padx=8)

        def _fit():
            try:
                if dlg.winfo_exists():
                    dlg.geometry(f"540x{max(180, dlg.winfo_reqheight())}")
            except Exception:
                pass
        dlg.after(60, _fit)

    def _qwen_design_dialog(self):
        if "design" not in self._qwen_repos():
            self._qwen_design_size_offer()
            return
        """✨ Дизайн голоса: VoiceDesign-модель создаёт голос по текстовому описанию."""
        if not self._qwen_installed():
            messagebox.showwarning(_tr("Дизайн голоса"), _tr("Пакет qwen-tts не установлен."))
            return
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Дизайн голоса"))
        dlg.geometry("440x490")
        _center_on_parent(dlg)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)   # фон окна в палитре приложения
        _apply_dialog_icon(dlg)                       # фирменный значок FAIR вместо квадрата Tk
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        try:
            dlg.attributes("-topmost", True)
            dlg.after(500, lambda: dlg.attributes("-topmost", False))
        except Exception:
            pass
        ctk.CTkLabel(dlg, text=_tr("Опиши голос по-английски: описание тембра на\n"
                                   "английском модель понимает надёжнее всего.\n"
                                   "Речь при этом будет по-русски — язык он берёт из текста.\n"
                                   "Тембр каждый раз чуть разный: сравни 2–3 варианта."),
                     font=FONT_SMALL, text_color=COLOR_TEXT_SEC, justify="left",
                     anchor="w").pack(fill="x", padx=16, pady=(14, 6))
        ins = ctk.CTkEntry(dlg, font=FONT_SMALL, height=58, corner_radius=3,
                           fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                           text_color=COLOR_TEXT_MAIN,
                           placeholder_text="young male, 25 years old, energetic, smiling, speaking fast…")
        ins.pack(fill="x", padx=16)
        # Плейбук — те же чипы, что в дизайне Vox (просьба Ярослава, 11.11.26):
        # подпись по-русски, а в модель уходит английская формулировка, потому что
        # описание тембра Qwen понимает по-английски надёжнее. Русские формулировки,
        # уже записанные в паспортах голосов, переводит плейбук (_qwen_instruct_xlat).
        chips = {}

        def apply_preset(ru):
            """Ставит готовую английскую формулировку в поле — править можно самому."""
            en = dict(VOX_DESIGN_PRESETS).get(ru) or ""
            if not en:
                return
            cur = ins.get().strip()
            ready = {e for _, e in VOX_DESIGN_PRESETS}

            def known(v):        # устроит и английская формулировка, и её русская версия
                return v in ready or self._qwen_instruct_xlat(v) in ready

            ins.delete(0, "end")
            # свой текст не затираем — дополняем; если в поле была другая готовая
            # формулировка, заменяем: выбор должен работать как выбор
            ins.insert(0, en if (not cur or known(cur)) else cur.rstrip(", ") + ", " + en)
            for lbl, b in chips.items():      # выбранный чип подсвечен медным
                try:
                    b.configure(fg_color=COLOR_BRAND if lbl == ru else COLOR_CARD2)
                except Exception:
                    pass
            status.configure(text=_tr("Формулировка вставлена — можно поправить самому."))

        pb = ctk.CTkFrame(dlg, fg_color="transparent")
        pb.pack(fill="x", padx=16, pady=(4, 2))
        for _c in range(5):                   # 30 чипов по 5 в ряду — 6 рядов
            pb.grid_columnconfigure(_c, weight=1)
        for idx, (ru, _en) in enumerate(VOX_DESIGN_PRESETS):
            b = ctk.CTkButton(pb, text=ru, height=22, corner_radius=3, font=FONT_TINY,
                              fg_color=COLOR_CARD2, hover_color=COLOR_SELECT,
                              text_color=COLOR_TEXT_MAIN,
                              command=lambda ru=ru: apply_preset(ru))
            b.grid(row=idx // 5, column=idx % 5, padx=2, pady=1, sticky="ew")
            chips[ru] = b
        ctk.CTkLabel(dlg, text=_tr("Текст прослушки"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=16, pady=(10, 2))
        txt = ctk.CTkEntry(dlg, font=FONT_SMALL, height=34, corner_radius=3,
                           fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                           text_color=COLOR_TEXT_MAIN)
        txt.insert(0, VoiceRecorderDialog.DEFAULT_TEXT)
        txt.pack(fill="x", padx=16)
        ctk.CTkLabel(dlg, text=_tr("Имя голоса в списке"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=16, pady=(10, 2))
        name_e = ctk.CTkEntry(dlg, font=FONT_SMALL, height=30, corner_radius=3,
                              fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                              text_color=COLOR_TEXT_MAIN, placeholder_text="Дизайн 1")
        name_e.pack(fill="x", padx=16)
        # вставка в три поля: Ctrl+V в любой раскладке, Shift+Insert и контекстное
        # меню по правому клику — в окне дизайна раньше вставка не работала (Ярослав, 09.11.26)
        def _paste_entry(w):
            t = self._clip_text()
            if not t:
                return
            try:
                w.delete("sel.first", "sel.last")
            except Exception:
                pass
            w.insert("insert", t)
        for _e in (ins, txt, name_e):
            self._bind_ctrl_v(_e._entry, lambda ev, w=_e._entry, f=_paste_entry: f(w))
            self._bind_clipboard_keys(_e._entry)
            self._attach_text_menu(_e._entry)
        status = ctk.CTkLabel(dlg, text="", font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                              anchor="w", justify="left", wraplength=400)
        status.pack(fill="x", padx=16, pady=(10, 6))
        state = {"wav": None, "ins": "", "sample": ""}

        def gen():
            d = (ins.get() or "").strip()
            t = (txt.get() or "").strip()
            if not d or not t:
                status.configure(text=_tr("Заполни описание голоса и текст."))
                return

            def work():
                try:
                    self._qwen_fetch(["design"])
                    model = self._qwen_model("design")
                    self._qwen_new_run_seed()
                    cfg = self.qwen_cfg
                    wavs, sr = self._qwen_call(
                        model.generate_voice_design, text=t, instruct=d, language=None,
                        do_sample=True, max_new_tokens=int(cfg["max_new_tokens"]),
                        top_p=float(cfg["top_p"]), top_k=int(cfg["top_k"]),
                        temperature=float(cfg["temperature"]),
                        repetition_penalty=float(cfg["repetition_penalty"]),
                        non_streaming_mode=True)
                    arr = self._qwen_to_int16(wavs)
                    if len(arr) < int(sr * 0.2):
                        self._safe_ui(lambda: status.configure(
                            text=_tr("Модель дала тишину — переформулируй описание.")))
                        return
                    path = os.path.join(self.BASE_DIR, "temp_qwen_design.wav")
                    with wave.open(path, "wb") as wf:
                        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(int(sr))
                        wf.writeframes(arr.tobytes())
                    state.update(wav=path, ins=d, sample=t)

                    def ok():
                        status.configure(text=_tr("Готово — слушаю. Нравится — жми «Сохранить»."))
                        self._play_wav(path)
                    self._safe_ui(ok)
                except Exception as e:
                    print(f"❌ Дизайн Qwen: {e}")
                    self._safe_ui(lambda e=e: status.configure(text=f"Ошибка: {e}"))
            status.configure(text=_tr("Генерирую голос…"))
            threading.Thread(target=work, daemon=True).start()

        def keep():
            if not state["wav"]:
                status.configure(text=_tr("Сначала прослушай вариант."))
                return
            vid, _info = self._first_empty_voice()
            if vid is None:
                vid = self._next_voice_id()
            wav = os.path.join(self.BASE_DIR, "voices_qwen", f"design_{vid}.wav")
            try:
                os.makedirs(os.path.dirname(wav), exist_ok=True)
                shutil.copyfile(state["wav"], wav)
            except Exception as e:
                status.configure(text=f"Не удалось сохранить: {e}")
                return
            label = (name_e.get() or "").strip() or "Дизайн"
            self._apply_custom_voice(wav, state["sample"], vid, label)
            info = self.custom_voices.get(str(vid))
            if isinstance(info, dict):
                info["instruct"] = state["ins"]   # паспорт голоса: подмешивается в каждое озвучивание
                self.save_settings()
            if self.current_engine == "Qwen":
                self.tts_combo.configure(values=self._qwen_combo_values())
                nm = info.get("name") if isinstance(info, dict) else label
                self.tts_combo.set(nm)
                self.current_tts_name = nm
                self._sync_qwen_instruct()
            status.configure(text=_tr("✅ Голос сохранён в списке — работает как клон."))

        # главное действие окна — в фирменном медно-оранжевом, как главные кнопки
        # программы (просьба Ярослава, 09.11.26)
        ctk.CTkButton(dlg, text="🔊 " + _tr("Сгенерировать и послушать"), height=30,
                      corner_radius=3, fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                      text_color=COLOR_ON_ACCENT, command=gen).pack(fill="x", padx=16, pady=(2, 4))
        ctk.CTkButton(dlg, text="💾 " + _tr("Сохранить"), height=30, corner_radius=3,
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=keep).pack(fill="x", padx=16, pady=(0, 4))
        ctk.CTkButton(dlg, text=_tr("Закрыть"), height=26, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=dlg.destroy).pack(fill="x", padx=16,
                                                                            pady=(0, 12))
        # окно по высоте содержимого — без пустого «подвала» (Ярослав, 04.11.26)
        dlg.update_idletasks()
        try:
            dlg.geometry(f"440x{max(200, dlg.winfo_reqheight())}")
            _center_on_parent(dlg)
        except Exception:
            pass

    # ─────────────── ✨ Дизайн голоса для VoxCPM2 (10.11.26) ───────────────
    # Официальное моделирование голоса у Vox — текстовая инструкция в скобках
    # перед речью: ровно так же делает официальный CLI
    # (`voxcpm design --text "…" --control "тёплый женский голос"`).
    # Окно повторяет дизайн Qwen, но результат сохраняется как WAV-эталон:
    # дальше озвучка клонирует тембр по смоделированной фразе, как по записи
    # с микрофона (просьба Ярослава: «в Vox есть функция моделирования голоса,
    # так же, как у Квен ттс»).
    def _vox_design_dialog(self):
        """✨ Дизайн голоса Vox: модель «ыграет» тембр по описанию, а фраза
        прослушки станет образцом голоса в списке."""
        if not self._vox_installed():
            self._offer_vox()          # движка нет — предлагаем поставить, как обычно
            return
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Дизайн голоса"))
        dlg.geometry("440x520")
        _center_on_parent(dlg)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)   # фон окна в палитре приложения
        _apply_dialog_icon(dlg)                       # фирменный значок FAIR вместо квадрата Tk
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        try:
            dlg.attributes("-topmost", True)
            dlg.after(500, lambda: dlg.attributes("-topmost", False))
        except Exception:
            pass
        ctk.CTkLabel(dlg, text=_tr("Опиши голос по-английски: описание тембра на\n"
                                   "английском модель понимает надёжнее всего.\n"
                                   "Речь при этом будет по-русски — язык он берёт из текста.\n"
                                   "Тембр каждый раз чуть разный: сравни 2–3 варианта."),
                     font=FONT_SMALL, text_color=COLOR_TEXT_SEC, justify="left",
                     anchor="w").pack(fill="x", padx=16, pady=(14, 6))

        def box(height):
            b = ctk.CTkTextbox(dlg, height=height, corner_radius=3, font=FONT_SMALL,
                               fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                               text_color=COLOR_TEXT_MAIN, wrap="word")
            b.pack(fill="x", padx=16)
            return b

        ins = box(58)
        # Плейбук — чипы рядами по ширине окна: 30 формулировок в дропдаун не
        # влезают (список растёт вниз за экран, прокрутки нет), ряды — влезают.
        # Подписи по-русски, в модель уходит английская формулировка (VoxCPM2
        # описание тембра по-русски не понимает).
        chips = {}

        def apply_preset(ru):
            """Ставит готовую английскую формулировку в поле — править можно самому."""
            en = dict(VOX_DESIGN_PRESETS).get(ru) or ""
            if not en:
                return
            cur = ins.get("1.0", "end").strip()
            ready = {e for _, e in VOX_DESIGN_PRESETS}
            ins.delete("1.0", "end")
            # свой текст не затираем — дополняем; если в поле была другая готовая
            # формулировка, заменяем: выбор должен работать как выбор
            ins.insert("1.0", en if (not cur or cur in ready)
                       else cur.rstrip(", ") + ", " + en)
            for lbl, b in chips.items():      # выбранный чип подсвечен медным
                try:
                    b.configure(fg_color=COLOR_BRAND if lbl == ru else COLOR_CARD2)
                except Exception:
                    pass
            status.configure(text=_tr("Формулировка вставлена — можно поправить самому."))

        pb = ctk.CTkFrame(dlg, fg_color="transparent")
        pb.pack(fill="x", padx=16, pady=(4, 2))
        for _c in range(5):                   # 30 чипов по 5 в ряду — 6 рядов
            pb.grid_columnconfigure(_c, weight=1)
        for idx, (ru, _en) in enumerate(VOX_DESIGN_PRESETS):
            b = ctk.CTkButton(pb, text=ru, height=22, corner_radius=3, font=FONT_TINY,
                              fg_color=COLOR_CARD2, hover_color=COLOR_SELECT,
                              text_color=COLOR_TEXT_MAIN,
                              command=lambda ru=ru: apply_preset(ru))
            b.grid(row=idx // 5, column=idx % 5, padx=2, pady=1, sticky="ew")
            chips[ru] = b
        ctk.CTkLabel(dlg, text=_tr("Текст прослушки"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=16, pady=(10, 2))
        # образцу нужно 5–15 секунд чистой речи — фраза длиннее, чем у Qwen
        txt = box(66)
        txt.insert("1.0", "Здравствуйте! Этот голос нейросеть смоделировала по "
                          "моему описанию. За окном ясное утро, впереди длинный день и много "
                          "интересных разговоров.")
        ctk.CTkLabel(dlg, text=_tr("Имя голоса в списке"), font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=16, pady=(10, 2))
        name_e = ctk.CTkEntry(dlg, font=FONT_SMALL, height=30, corner_radius=3,
                              fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                              text_color=COLOR_TEXT_MAIN, placeholder_text="Дизайн 1")
        name_e.pack(fill="x", padx=16)
        # вставка в поля: Ctrl+V в любой раскладке, Shift+Insert и меню по правому клику
        def _paste_into(w):
            t = self._clip_text()
            if not t:
                return
            try:
                w.delete("sel.first", "sel.last")
            except Exception:
                pass
            w.insert("insert", t)
        for _w in (ins._textbox, txt._textbox, name_e._entry):
            self._bind_ctrl_v(_w, lambda ev, w=_w: _paste_into(w))
            self._bind_clipboard_keys(_w)
            self._attach_text_menu(_w)
        status = ctk.CTkLabel(dlg, text="", font=FONT_SMALL, text_color=COLOR_TEXT_SEC,
                              anchor="w", justify="left", wraplength=400)
        status.pack(fill="x", padx=16, pady=(10, 6))
        state = {"wav": None, "sample": ""}

        def gen():
            d = ins.get("1.0", "end").strip()
            t = txt.get("1.0", "end").strip()
            if not d or not t:
                status.configure(text=_tr("Заполни описание голоса и текст."))
                return

            def work():
                try:
                    # дизайн поднимает Vox в видеопамять: модель анализа уступает место
                    self._safe_ui(lambda: status.configure(text=_tr("⏳ Загрузка голоса…")))
                    self._stop_gpu_server()
                    if not self.load_vox(show_errors=True):
                        self._safe_ui(lambda: status.configure(
                            text=_tr("VoxCPM2 недоступна — проверь видеокарту и видеопамять.")))
                        return
                    self._safe_ui(lambda: status.configure(text=_tr("Моделирую голос…")))
                    turbo = (self.vox_model is None
                             and getattr(self, "vox_turbo", None) is not None)
                    # эталона нет — голос рождается из описания: (описание)речь, схема design;
                    # cfg/steps подняты, чтобы тембр был послушнее описанию
                    out = self._vox_generate(f"({d}){t}", None, None,
                                             cfg=VOX_DESIGN_CFG, steps=VOX_DESIGN_STEPS)
                    arr, sr = self._vox_to_int16(out)
                    if len(arr) < int(sr * 0.5):
                        self._safe_ui(lambda: status.configure(
                            text=_tr("Модель дала тишину — переформулируй описание.")))
                        return
                    f32 = arr.astype(np.float32) / 32768.0
                    peak = float(np.max(np.abs(f32)))
                    if peak > 0.95:
                        f32 *= 0.95 / peak
                        arr = (np.clip(f32, -1.0, 1.0) * 32767).astype(np.int16)
                    if not turbo:
                        # классический Vox говорит вдвое медленнее — поднимаем ×2,
                        # как во всей озвучке FAIR, иначе эталон «тормозной»
                        # (у Vox Tiny коэффициент свой — см. _vox_speed_factor)
                        arr = self._stretch_int16(arr, self._vox_speed_factor())
                    path = os.path.join(self.BASE_DIR, "temp_vox_design.wav")
                    with wave.open(path, "wb") as wf:
                        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(int(sr))
                        wf.writeframes(arr.tobytes())
                    state.update(wav=path, sample=t)

                    def ok():
                        status.configure(text=_tr("Готово — слушаю. Нравится — жми «Сохранить»."))
                        self._play_wav(path)
                    self._safe_ui(ok)
                except Exception as e:
                    print(f"❌ Дизайн голоса Vox: {e}")
                    self._safe_ui(lambda e=e: status.configure(text=f"Ошибка: {e}"))
            status.configure(text=_tr("Генерирую голос…"))
            threading.Thread(target=work, daemon=True).start()

        def keep():
            if not state["wav"]:
                status.configure(text=_tr("Сначала прослушай вариант."))
                return
            vid, _info = self._first_empty_voice()
            if vid is None:
                vid = self._next_voice_id()
            wav = os.path.join(self.BASE_DIR, "voices", f"design_vox_{vid}.wav")
            try:
                os.makedirs(os.path.dirname(wav), exist_ok=True)
                shutil.copyfile(state["wav"], wav)
            except Exception as e:
                status.configure(text=f"Не удалось сохранить: {e}")
                return
            label = (name_e.get() or "").strip() or "Дизайн"
            # подпись голоса — полное описание из верхнего поля: то самое английское,
            # по которому голос и сгенерирован (просьба Ярослава 11.11.26)
            desc = ins.get("1.0", "end").strip()
            # engine="Vox": голос принадлежит Vox, даже если откроется при другом движке
            self._apply_custom_voice(wav, state["sample"], vid, label, engine="Vox", desc=desc)
            status.configure(text=_tr("✅ Голос сохранён в списке — работает как клон."))

        # главное действие окна — в фирменном медно-оранжевом, как главные кнопки программы
        ctk.CTkButton(dlg, text="🔊 " + _tr("Сгенерировать и послушать"), height=30,
                      corner_radius=3, fg_color=COLOR_BRAND, hover_color=COLOR_BRAND_HOVER,
                      text_color=COLOR_ON_ACCENT, command=gen).pack(fill="x", padx=16, pady=(2, 4))
        ctk.CTkButton(dlg, text="💾 " + _tr("Сохранить"), height=30, corner_radius=3,
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=keep).pack(fill="x", padx=16, pady=(0, 4))
        ctk.CTkButton(dlg, text=_tr("Закрыть"), height=26, corner_radius=3,
                      fg_color="transparent", border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=dlg.destroy).pack(fill="x", padx=16,
                                                                            pady=(0, 12))
        # окно по высоте содержимого — без пустого «подвала»
        dlg.update_idletasks()
        try:
            dlg.geometry(f"440x{max(200, dlg.winfo_reqheight())}")
            _center_on_parent(dlg)
        except Exception:
            pass

    def _qwen_settings_dialog(self):
        """⚙ Настройки движка Qwen: устройство, точность, язык, сэмплирование, память."""
        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Настройки Qwen3-TTS"))
        dlg.geometry("400x560")
        _center_on_parent(dlg)
        dlg.transient(self)
        try:
            dlg.iconbitmap(self._asset_path("app.ico"))   # фирменный значок в шапке
        except Exception:
            pass
        dlg.configure(fg_color=COLOR_BG)   # фон окна в палитре приложения
        try:
            dlg.attributes("-topmost", True)
            dlg.after(500, lambda: dlg.attributes("-topmost", False))
        except Exception:
            pass

        def row():
            f = ctk.CTkFrame(dlg, fg_color="transparent")
            f.pack(fill="x", padx=16, pady=3)
            f.grid_columnconfigure(0, weight=1)
            return f

        def label(parent, text, font=FONT_SMALL):
            ctk.CTkLabel(parent, text=text, font=font, text_color=COLOR_TEXT_SEC,
                         anchor="w").grid(row=0, column=0, sticky="w")

        def menu(parent, values, var, width=120):
            ctk.CTkOptionMenu(parent, values=values, variable=var, width=width, height=26,
                              corner_radius=3, font=FONT_TINY, fg_color=COLOR_CARD2,
                              button_color=COLOR_FILL_SOFT, button_hover_color=COLOR_SELECT,
                              text_color=COLOR_TEXT_MAIN).grid(row=0, column=1, sticky="e")

        r = row(); label(r, _tr("Устройство")); dev_var = ctk.StringVar(value=self.qwen_cfg["device"])
        menu(r, ["auto", "gpu", "cpu"], dev_var)
        r = row(); label(r, _tr("Точность")); prec_var = ctk.StringVar(value=self.qwen_cfg["precision"])
        menu(r, ["bf16", "fp16", "fp32"], prec_var)
        # живая подсказка под выбором точности (Ярослав, 05.11.26): меняем текст
        # вместе с пунктом меню — пользователь видит цену выбора до сохранения
        _ph = {
            "bf16": "Родной формат Qwen3-TTS: веса уже лежат в нём, ~3.8 ГБ видеопамяти, "
                    "широкий диапазон чисел — без «выпаданий» в шум. Ставь его, если нет особой причины.",
            "fp16": "Та же память и почти та же скорость, что bf16, но узкий диапазон чисел: "
                    "иногда возможны шум и артефакты звука. Пробуй ради скорости — появятся шумы, верни bf16.",
            "fp32": "Полная точность: вдвое больше видеопамяти (~7.6 ГБ) и медленнее. Нужна на CPU "
                    "или старых видеокартах без bf16 (GTX 10xx и старше), либо для поиска причины артефактов.",
        }
        _ph_lbl = ctk.CTkLabel(r, text="", font=FONT_TINY, text_color=COLOR_TEXT_SEC,
                               anchor="w", justify="left", wraplength=356)
        _ph_lbl.grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))
        prec_var.trace_add("write", lambda *_x: _ph_lbl.configure(
            text=_ph.get(str(prec_var.get()).lower(), "")))
        _ph_lbl.configure(text=_ph.get(str(prec_var.get()).lower(), ""))
        r = row(); label(r, _tr("Язык")); lang_var = ctk.StringVar(value=self.qwen_cfg["language"])
        menu(r, QWEN_LANGS, lang_var, width=140)
        r = row(); label(r, _tr("Фиксированное зерно"))
        fixed_var = ctk.BooleanVar(value=bool(self.qwen_fixed_var.get()))
        ctk.CTkSwitch(r, text="", variable=fixed_var).grid(row=0, column=1, sticky="e")
        r = row(); label(r, _tr("Зерно (0 — каждый дуб новый)"))
        seed_e = ctk.CTkEntry(r, width=120, height=26, corner_radius=3, font=FONT_TINY,
                              fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                              text_color=COLOR_TEXT_MAIN)
        seed_e.insert(0, self.qwen_seed_var.get() or "0")
        seed_e.grid(row=0, column=1, sticky="e")
        num_fields = {}
        for key, text in (("max_new_tokens", _tr("Максимум токенов на фразу")),
                          ("top_k", "top_k"), ("top_p", "top_p"),
                          ("temperature", "temperature"),
                          ("repetition_penalty", "repetition_penalty")):
            r = row(); label(r, text, font=FONT_TINY)
            e = ctk.CTkEntry(r, width=90, height=24, corner_radius=3, font=FONT_TINY,
                             fg_color=COLOR_CARD2, border_width=1, border_color=COLOR_BORDER,
                             text_color=COLOR_TEXT_MAIN)
            e.insert(0, str(self.qwen_cfg[key]))
            e.grid(row=0, column=1, sticky="e")
            num_fields[key] = e
        r = row(); label(r, _tr("Освобождать память после озвучки"))
        free_var = ctk.BooleanVar(value=bool(self.qwen_cfg.get("free_after")))
        ctk.CTkSwitch(r, text="", variable=free_var).grid(row=0, column=1, sticky="e")
        r = row(); label(r, _tr("Размер движка"))
        size_seg = SegmentToggle(r, values=["0.6B", "1.7B"], height=26, btn_width=70)
        size_seg.set(self.qwen_size if self.qwen_size in ("0.6B", "1.7B") else "1.7B")
        size_seg.grid(row=0, column=1, sticky="e")

        def save():
            try:
                if size_seg.get() in ("0.6B", "1.7B"):
                    # переключение через общую процедуру: если модели нет — предложим скачать
                    self._qwen_switch_size(size_seg.get())
            except Exception:
                pass
            changed = (dev_var.get() != self.qwen_cfg["device"]
                       or prec_var.get() != self.qwen_cfg["precision"])
            self.qwen_cfg["device"] = dev_var.get()
            self.qwen_cfg["precision"] = prec_var.get()
            self.qwen_cfg["language"] = lang_var.get()
            lim = {"max_new_tokens": (64, 2048, int), "top_k": (1, 200, int),
                   "top_p": (0.1, 1.0, float), "temperature": (0.1, 2.0, float),
                   "repetition_penalty": (0.5, 2.0, float)}
            for key, (lo, hi, cast) in lim.items():
                try:
                    self.qwen_cfg[key] = max(lo, min(hi, cast(num_fields[key].get())))
                except Exception:
                    pass
            self.qwen_fixed_var.set(bool(fixed_var.get()))
            try:
                self.qwen_seed_var.set(str(max(0, min(2_000_000_000, int(seed_e.get() or 0)))))
            except Exception:
                pass
            self.qwen_cfg["free_after"] = bool(free_var.get())
            if changed:
                self._qwen_free()   # смена устройства/точности — модель перезагрузится
            self.save_settings()
            self.update_status(_tr("✅ Настройки Qwen сохранены."))
            dlg.destroy()

        ctk.CTkButton(dlg, text="💾 " + _tr("Сохранить"), height=30, corner_radius=3,
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=save).pack(fill="x", padx=16, pady=(10, 12))
        # после удаления кнопок окно стало длиннее содержимого — подгоняем под него
        dlg.update_idletasks()
        try:
            dlg.geometry(f"400x{max(200, dlg.winfo_reqheight())}")
            _center_on_parent(dlg)
        except Exception:
            pass

    def _piper_voice_for(self, name):
        """Объект голоса Piper по имени — с кэшем (в книге у персонажей свои голоса)."""
        if not name:
            return self.tts_voice
        if self.tts_voice is not None and name == self.tts_combo.get():
            return self.tts_voice
        path = self.tts_models.get(name)
        if not path or not os.path.exists(path):
            return self.tts_voice
        cache = getattr(self, "_piper_cache", None)
        if cache is None:
            cache = self._piper_cache = {}
        if name in cache:
            return cache[name]
        if len(cache) >= 3:          # держим в памяти не больше трёх голосов
            cache.clear()
        try:
            cache[name] = PiperVoice.load(path)
        except Exception as e:
            print(f"⚠️ Piper-голос «{name}»: {e}")
            cache[name] = self.tts_voice
        return cache[name]

    def load_tts_on_select(self):
        name = self.tts_combo.get()
        if not name:
            return
        if self.current_tts_name == name and self.tts_voice is not None:
            self.update_status(f"✅ Голос '{name}' активен")
            return
        path = self.tts_models.get(name)
        if not path or not os.path.exists(path):
            self.update_status("❌ Файл голоса не найден")
            return
        self._unload_tts_models(keep="Piper")   # Vox/Qwen — из памяти: две модели не держим
        self.tts_voice = None                   # старый голос Piper тоже отпускаем
        try:
            self.tts_voice = PiperVoice.load(path)
            self.current_tts_name = name
            self.update_status(f"✅ Голос '{name}' активен")
        except Exception as e:
            self.tts_voice = None
            self.update_status("❌ Ошибка загрузки")
            messagebox.showerror("Ошибка TTS", str(e))

    # ================= НАСТРОЙКИ =================

    def _walk_widgets(self, w):
        for c in w.winfo_children():
            yield c
            yield from self._walk_widgets(c)

    def _apply_language(self):
        """Перерисовывает подписи уже созданных виджетов под выбранный язык."""
        _apply_lang(self)
        try:
            self.btn_vox_install.configure(text="⬇ " + _tr("Установить дополнение Vox"))
        except Exception:
            pass
        for cv, title, height, indent in getattr(self, "_card_title_items", []):
            try:
                self._draw_card_head(cv, title, height, indent)
            except Exception:
                pass
        try:
            self._update_char_count()
        except Exception:
            pass
        if getattr(self, "_placeholder_active", False):
            try:
                self._show_placeholder()
            except Exception:
                pass
        self._retr_v21()

    def _set_theme(self, choice):
        """Светлая / тёмная тема из макета fair-redesign: CTk сам перекрашивает
        все пары (светлая, тёмная), шапку Windows красим заново вручную."""
        mode = "dark" if ("Тёмн" in str(choice) or "Dark" in str(choice).lower()) else "light"
        self.theme = mode
        try:
            ctk.set_appearance_mode(mode)
        except Exception as e:
            print(f"⚠️ Тема: {e}")
        try:
            self.theme_toggle.set(_tr("Тёмная") if mode == "dark" else _tr("Светлая"))
        except Exception:
            pass
        self.after(60, lambda: _dwm_titlebar(self))
        self.save_settings()

    def _set_lang(self, value):
        global UI_LANG
        UI_LANG = "en" if value == "EN" else "ru"
        try:
            self.lang_toggle.set(value)
        except Exception:
            pass
        self._apply_language()
        self._translate_instruction()   # название уровня и сам промпт — на одном языке
        self.save_settings()

    def save_settings(self):
        try:
            data = {
                "engine": self.current_engine,
                "ui_scale": float(getattr(self, "ui_scale", 1.0)),
                "upd_muted": str(getattr(self, "upd_muted", "") or ""),
                "llm_model": self._actual_llm(),
                "tts_voice": self.tts_combo.get(),
                "preset": self.preset_menu.get(),
                "custom_presets": self.custom_presets,
                "instruction": self.instruction_entry.get("1.0", "end-1c").strip(),
                "auto_play": bool(self.auto_play_var.get()),
                "emo_auto": bool(self.emo_auto_var.get() if self.current_engine in ("Vox", "Qwen")
                                  else self._emo_pref),
                "chunks_on": bool(self.chunk_var.get()),
                "chunks_count": self._chunks_settings()[1],
                "chunks_by": bool(self.chapters_var.get()),
                "custom_voices": self.custom_voices,
                "engine_voices": self.engine_voices,
                "book_cast": dict(getattr(self, "book_cast", {}) or {}),
                "book_casts": self._book_casts_pack(),
                "book_key": getattr(self, "book_key", "") or "",
                "book_gain": {str(k): int(v) for k, v in (getattr(self, "book_gain", {}) or {}).items()
                              if v},
                "voice_gains": {str(k): int(v) for k, v in (getattr(self, "voice_gains", {}) or {}).items()
                                if v},
                "book_not_names": {str(k): list(v) for k, v in
                                   (getattr(self, "book_not_names", {}) or {}).items() if v},
                "book_stress": {str(bk): {str(ch): dict(r) for ch, r in (chars or {}).items() if r}
                                for bk, chars in (getattr(self, "book_stress", {}) or {}).items() if chars},
                "book_default": getattr(self, "book_default", "") or "",
                "ctx_choices": self.ctx_choices,
                "speech_rate": self.speech_rate,
                "vox_fast": bool(self.vox_fast_var.get()),
            "vox_variant": getattr(self, "vox_variant", "turbo"),
                "qwen_cfg": dict(self.qwen_cfg),
                "qwen_size": self.qwen_size,
                "setup_preview": bool(getattr(self, "setup_preview", False)),
                "setup_done": bool(getattr(self, "setup_done", False)),
                "qwen_instruct": (self.qwen_instruct.get()
                                  if getattr(self, "qwen_instruct", None) is not None else ""),
                "qwen_seed_fixed": self._qwen_seed_saved(),
                "qwen_seed_on": bool(self.qwen_fixed_var.get()),
                "llm_gpu": bool(self.llm_gpu_var.get()),
                "external_llms": self.external_llms,
                "geometry": self.geometry(),
                "theme": getattr(self, "theme", "light"),
                "ui_lang": UI_LANG,
                "donate_done": bool(getattr(self, "donate_done", False)),
                "model_offer_muted": bool(getattr(self, "model_offer_muted", False)),
                "voices_seeded": bool(getattr(self, "voices_seeded", False)),
                "builtin_vox_seeded": bool(getattr(self, "builtin_vox_seeded", False)),
                "seeded_builtin_voices": list(getattr(self, "seeded_builtin_voices", None) or []),
                "seeded_builtin_emo_v2": list(getattr(self, "seeded_builtin_emo_v2", None) or []),
                "vox_offer_done": bool(getattr(self, "vox_offer_done", False)),
            }
            tmp = self.SETTINGS_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.SETTINGS_FILE)  # файл не бьётся при сбое
        except Exception as e:
            print(f"⚠️ Настройки: {e}")

    def _migrate_voice(self, info):
        """Пути в settings.json могли остаться от старой машины — чиним по имени файла."""
        if not isinstance(info, dict):
            return info
        path = info.get("path") or ""
        if path and not os.path.exists(path):
            candidate = os.path.join(self.BASE_DIR, os.path.basename(path))
            if os.path.exists(candidate):
                info["path"] = candidate
        # у старых голосов метки движка нет: instruct — дизайн Qwen, остальные — Vox.
        # пустой слот не мигрируем: он достанется тому движку, который первым запишет
        if info.get("path") and info.get("engine") not in ("Vox", "Qwen"):
            info["engine"] = "Qwen" if info.get("instruct") else "Vox"
        return info

    def load_settings(self):
        try:
            if not os.path.exists(self.SETTINGS_FILE):
                self._apply_engine("Piper")        # первый запуск — Piper по умолчанию
                self.preset_menu.set("Кратко (50%)")
                self.apply_preset("Кратко (50%)")
                self._seed_builtin_vox_voices()    # «Алсу» — сразу в слоте
                self.update_status("✅ Готово. Вставьте ссылку на статью или видео, текст или файл.")
                return
            with open(self.SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            self._apply_engine("Vox")
            self.preset_menu.set("Кратко (50%)")
            self.apply_preset("Кратко (50%)")
            self._seed_builtin_vox_voices()
            return

        global UI_LANG
        lang = str(data.get("ui_lang", "ru")).lower()
        if lang in ("ru", "en"):
            UI_LANG = lang
            try:
                self.lang_toggle.set("EN" if lang == "en" else "RU")
            except Exception:
                pass

        geo = data.get("geometry")
        if isinstance(geo, str) and re.fullmatch(r"\d+x\d+([+-]-?\d+){2}", geo):
            try:
                m = re.match(r"(\d+)x(\d+)([+-]-?\d+)([+-]-?\d+)", geo)
                w, h, x, y = (int(m.group(1)), int(m.group(2)),
                              int(m.group(3)), int(m.group(4)))
                if w < 1240:       # шапка с кнопками книги должна влезать целиком
                    x = min(x, max(0, self.winfo_screenwidth() - 1240 - 10))
                    w = 1240
                self.geometry(f"{w}x{h}{x:+d}{y:+d}")
            except Exception:
                pass

        if data.get("custom_voice_path") and data.get("custom_voice_text"):
            self.custom_voices["1"] = {"path": data["custom_voice_path"], "text": data["custom_voice_text"]}
        cv = data.get("custom_voices")
        if isinstance(cv, dict):
            for slot, info in cv.items():
                info = self._migrate_voice(dict(info) if isinstance(info, dict) else info)
                if not isinstance(info, dict):
                    info = {}
                if not info.get("name"):
                    info["name"] = f"Свой {slot}"  # старый формат — имя по номеру
                self.custom_voices[str(slot)] = info
        ev = data.get("engine_voices")
        if isinstance(ev, dict):
            self.engine_voices = {k: v for k, v in ev.items()
                                  if k in ("Vox", "Qwen", "Piper") and isinstance(v, str) and v}

        # голоса персонажей «Книги по голосам» — помним между запусками
        bc = data.get("book_cast")
        if isinstance(bc, dict):
            self.book_cast = {str(k): str(v) for k, v in bc.items() if k and v}
        self.book_default = str(data.get("book_default") or "")
        # голоса по книгам: {название книги: {персонаж: голос}}
        casts = data.get("book_casts")
        if isinstance(casts, dict):
            self.book_casts = {}
            for k, v in casts.items():
                if isinstance(v, dict):
                    self.book_casts[str(k)] = {str(a): str(b) for a, b in v.items() if a and b}
        self.book_key = str(data.get("book_key") or "")
        bg = data.get("book_gain")
        if isinstance(bg, dict):
            self.book_gain = {}
            for k, v in bg.items():
                try:
                    self.book_gain[str(k)] = max(-5, min(5, int(v)))
                except (TypeError, ValueError):
                    pass
        vg = data.get("voice_gains")
        if isinstance(vg, dict):
            self.voice_gains = {}
            for k, v in vg.items():
                try:
                    self.voice_gains[str(k)] = max(-5, min(5, int(v)))
                except (TypeError, ValueError):
                    pass
        bnn = data.get("book_not_names")
        if isinstance(bnn, dict):
            self.book_not_names = {}
            for k, v in bnn.items():
                if isinstance(v, (list, tuple)):
                    self.book_not_names[str(k)] = [str(w).lower().replace("ё", "е")
                                                   for w in v if str(w).strip()]
        bst = data.get("book_stress")
        if isinstance(bst, dict):
            self.book_stress = {}
            for bk, chars in bst.items():
                if not isinstance(chars, dict):
                    continue
                for ch, rules in chars.items():
                    if not isinstance(rules, dict):
                        continue
                    clean = {str(w).lower(): str(v) for w, v in rules.items()
                             if str(w).strip() and str(v).strip()}
                    if clean:
                        self.book_stress.setdefault(str(bk), {})[str(ch)] = clean
        if self.book_key and self.book_key in self.book_casts:
            self.book_cast = dict(self.book_casts[self.book_key])
        elif self.book_cast:
            # старый формат (одна таблица на всё) — переносим в память текущей книги
            self.book_key = self.book_key or "—"
            self.book_casts.setdefault(self.book_key, dict(self.book_cast))

        # встроенные голоса («Алсу», «Джон»): добавляем в свободные слоты, если их ещё нет
        # (до _apply_engine — список голосов он построит уже с ними)
        self.builtin_vox_seeded = bool(data.get("builtin_vox_seeded", False))
        self.seeded_builtin_voices = [str(x) for x in (data.get("seeded_builtin_voices") or [])
                                      if str(x).strip()]
        self.seeded_builtin_emo_v2 = [str(x) for x in (data.get("seeded_builtin_emo_v2") or [])
                                   if str(x).strip()]
        self._seed_builtin_vox_voices()

        cc = data.get("ctx_choices")
        if isinstance(cc, dict):
            self.ctx_choices = cc

        self.auto_play_var.set(bool(data.get("auto_play", False)))
        self._emo_pref = bool(data.get("emo_auto", False))
        self.emo_auto_var.set(self._emo_pref and self.current_engine == "Vox")
        self.chunk_var.set(bool(data.get("chunks_on", False)))
        # границы числа чанков снимли: сколько человек набрал, столько и частей
        try:
            _cc = max(1, int(data.get("chunks_count", 4)))
        except Exception:
            _cc = 4
        self.chunk_count_var.set(str(_cc))
        self._chunk_count_ok = str(_cc)
        self.chapters_var.set(bool(data.get("chunks_by", False)))
        self._sync_chunk_menu()
        self._refresh_chapters_count()
        self.model_offer_muted = bool(data.get("model_offer_muted", False))
        self.voices_seeded = bool(data.get("voices_seeded", False))
        self.vox_offer_done = bool(data.get("vox_offer_done", False))
        self.qwen_size = str(data.get("qwen_size") or "1.7B")
        if self.qwen_size not in ("0.6B", "1.7B"):
            self.qwen_size = "1.7B"
        self.setup_preview = bool(data.get("setup_preview", False))
        self.setup_done = bool(data.get("setup_done", False))

        rate = data.get("speech_rate", 1.0)
        try:
            rate = round(min(1.5, max(0.5, float(rate))), 1)
        except Exception:
            rate = 1.0
        self.speech_rate = rate
        self.rate_slider.set(rate)
        self.rate_label.configure(text=f"×{rate:.1f}")
        self.vox_fast_var.set(bool(data.get("vox_fast", False)))
        vv = str(data.get("vox_variant") or "turbo").lower()
        self.vox_variant = vv if vv in ("turbo", "classic", "tiny", "voxen") else "turbo"
        try:
            self.ui_scale = max(UI_SCALE_MIN, min(UI_SCALE_MAX,
                                                 round(float(data.get("ui_scale", 1.0) or 1.0), 2)))
        except Exception:
            self.ui_scale = 1.0
        try:
            self.after(0, self._sync_zoom_buttons)
        except Exception:
            pass
        self.upd_muted = str(data.get("upd_muted") or "")
        if float(getattr(self, "ui_scale", 1.0)) > float(getattr(self, "_ui_scale_eff", 1.0)) + 0.001:
            _want = int(round(float(self.ui_scale) * 100))
            _got = int(round(float(self._ui_scale_eff) * 100))
            self.after(1500, lambda: self.update_status(
                f"Масштаб {_want} % не влезает в экран — открыл {_got} %"))
        qc = data.get("qwen_cfg")
        if isinstance(qc, dict):   # подкрученные параметры движка Qwen
            for key in ("device", "precision", "language"):
                if isinstance(qc.get(key), str):
                    self.qwen_cfg[key] = qc[key]
            for key, lo, hi, cast in (("max_new_tokens", 64, 2048, int), ("top_k", 1, 200, int),
                                      ("top_p", 0.1, 1.0, float), ("temperature", 0.1, 2.0, float),
                                      ("repetition_penalty", 0.5, 2.0, float)):
                try:
                    self.qwen_cfg[key] = max(lo, min(hi, cast(qc.get(key, self.qwen_cfg[key]))))
                except Exception:
                    pass
        # legacy-ключ qwen_instruct больше не вставляем: строка в карточке — зеркало
        # паспорта голоса, оно заполнится при выборе голоса/движка (в readonly нельзя и programmatically)
        try:
            self.qwen_seed_var.set(str(max(0, min(2_000_000_000, int(data.get("qwen_seed_fixed", 0) or 0)))))
        except Exception:
            pass
        self.qwen_fixed_var.set(bool(data.get("qwen_seed_on", False)))
        self.llm_gpu_var.set(bool(data.get("llm_gpu", False)))
        self._update_gpu_labels()
        self._sync_chunk_menu()

        engine = data.get("engine", "Piper")   # по умолчанию — Piper: работает без дополнений
        if engine not in ("Piper", "Vox", "Qwen"):
            engine = "Piper"
        if engine == "Qwen" and not self._qwen_installed():
            engine = "Piper"                   # пакет qwen-tts не установлен — тихий откат
        if engine == "Vox" and not self._vox_installed():
            engine = "Piper"                   # дополнение Vox не поставлено — молча на Piper
        self._apply_engine(engine)

        voice = data.get("tts_voice")
        allowed = list(self.tts_combo.cget("values"))
        if voice and voice in allowed:
            self.tts_combo.set(voice)
            self.current_tts_name = voice
            self.engine_voices.setdefault(engine, voice)
            self._sync_qwen_instruct()
            if engine == "Vox":
                self._sync_vox_voice_field(voice)   # поле + палитра Vox вместо дропдауна

        ex = data.get("external_llms")
        if isinstance(ex, dict):
            for nm, pth in ex.items():
                if isinstance(pth, str) and os.path.exists(pth):
                    self.external_llms[str(nm)] = os.path.abspath(pth)
                    self.llm_models.setdefault(str(nm), os.path.abspath(pth))
            self._rebuild_llm_menu()

        llm = data.get("llm_model")
        if llm and llm in self.llm_models:
            for disp, act in self.llm_display.items():
                if act == llm:
                    self.llm_combo.set(disp)
                    break

        cp = data.get("custom_presets")
        if isinstance(cp, dict):
            for name, info in cp.items():
                if not isinstance(info, dict) or not (info.get("prompt") or "").strip():
                    continue
                try:
                    ratio = float(info.get("ratio", 0.5))
                except Exception:
                    ratio = 0.5
                self.custom_presets[str(name)] = {
                    "ratio": max(0.05, min(1.0, ratio)),
                    "prompt": info.get("prompt") or "",
                }
        self._refresh_preset_menu()

        preset = data.get("preset")
        if preset in self.preset_values():
            self.preset_menu.set(preset)
            self._last_preset = preset
        else:
            preset = "Кратко (50%)"
            self.preset_menu.set(preset)
            self._last_preset = preset

        instruction = data.get("instruction")
        if instruction and "2–3 предложения, не более 10% объёма" in instruction:
            # старый промпт «Только суть»: 2–3 предложения спорили с лимитом 10% на коротких текстах
            instruction = instruction.replace("2–3 предложения",
                                              "одно-два коротких предложения")
        if instruction and any(marker in instruction for marker in self.LEGACY_PROMPTS):
            # промпт прежней версии — подставляем актуальный для выбранного пресета
            instruction = None

        self.instruction_entry.delete("1.0", "end")
        if instruction:
            self.instruction_entry.insert("1.0", instruction)
            self._translate_instruction()   # промпт мог сохраниться на другом языке
        else:
            self.apply_preset(preset)

        self.update_status(f"✅ Настройки восстановлены: {engine}, "
                           f"«{_voice_pretty(self.tts_combo.get())}».")

    def _apply_engine(self, value):
        self.current_engine = value
        self.after(30, self._sync_docbar_voice)
        self._unload_tts_models(keep=value)   # в памяти остаётся только выбранный движок
        if value == "Piper":
            self.engine_menu.set("Piper (CPU)")
        elif value == "Vox":
            self.engine_menu.set("Vox (GPU)")
        elif value == "Qwen":
            self.engine_menu.set("Qwen (GPU)")
        hint = getattr(self, "engine_hint", None)
        if hint is not None:
            if value == "Vox":
                hint.configure(text=_tr("⚠ Vox — от 8 ГБ видеопамяти · Vox Turbo — от 12 ГБ"),
                               text_color=COLOR_TEXT_MAIN)
            elif value == "Qwen":
                hint.configure(text=_tr("⚠ Qwen требует видеокарту с 6 ГБ видеопамяти"),
                               text_color=COLOR_TEXT_MAIN)
            else:
                hint.configure(text=_tr("Piper: процессор, видеокарта не нужна"),
                               text_color=COLOR_TEXT_SEC)
        if value == "Qwen":
            self._show_piper_import(False)
            self._ensure_empty_slot()
            names = self._qwen_combo_values()
            self.tts_combo.configure(values=names)
            cur = self.engine_voices.get("Qwen") or ""      # голос, выбранный на Qwen раньше
            if cur not in names:
                cur = self.current_tts_name if self.current_tts_name in names else ""
            if not cur:
                tv = self.tts_combo.get()
                cur = tv if tv in names else "Вивиан"
            if cur:
                self.tts_combo.set(cur)
                self.current_tts_name = cur
        elif value == "Vox":
            self._show_custom_voice(True)
            self._show_piper_import(False)
            self._ensure_empty_slot()
            names = self.voice_values("Vox")
            self.tts_combo.configure(values=names)
            cur = self.engine_voices.get("Vox") or ""       # голос, выбранный на Vox раньше
            if cur not in names:
                cur = self.current_tts_name if self.current_tts_name in names else ""
            if not cur:
                vid, info = self._first_empty_voice()
                filled = [i.get("name") for _, i in self._voice_items()
                          if isinstance(i, dict) and i.get("path") and os.path.exists(i.get("path") or "")
                          and self._voice_engine(i) == "Vox"]
                cur = filled[-1] if filled else (info.get("name") if info else (names[0] if names else ""))
            if cur:
                self.tts_combo.set(cur)
                self.current_tts_name = cur
        elif value == "Piper":
            self._show_custom_voice(False)
            self._show_piper_import(True)
            self.tts_combo.configure(values=sorted(self.tts_models.keys()))
            names = sorted(self.tts_models.keys())
            default = next((n for n in names if "irina" in n.lower()), names[0] if names else "")
            self.tts_combo.set(default)
            self.current_tts_name = default or None
            if default:
                self.engine_voices["Piper"] = default
                self.load_tts_on_select()
        self._show_qwen_tools(value == "Qwen")
        self._show_vox_tools(value == "Vox")
        self._sync_emo_auto()

    # ---- чанки (09.11.26): разбивка длинного текста на части при анализе ----
    def _sync_chunk_menu(self, *_):
        """Поле числа чанков живёт только при включённом тумблере «Чанки»;
        галочка «по главам» — тоже только тогда. При включённой галочке поле числа
        гаснет: чанков будет столько, сколько глав в тексте."""
        try:
            on = bool(self.chunk_var.get())
            chap = on and bool(self.chapters_var.get())
            self.chunk_entry.configure(state="normal" if (on and not chap) else "disabled")
            if not on:
                self.chunk_count_var.set(self._chunk_count_ok)
            self.lbl_chunks.configure(
                text_color=COLOR_TEXT_MAIN if on else COLOR_TEXT_SEC)
            self.chapters_cb.configure(state="normal" if on else "disabled")
            self.lbl_chapters.configure(
                text_color=COLOR_TEXT_MAIN if chap else COLOR_TEXT_SEC)
        except Exception:
            pass

    def _on_chunks_toggle(self):
        self.save_settings()
        self._sync_chunk_menu()
        self.refresh_model_info()      # лимиты знаков растут с числом частей (17.11.26)

    def _on_chapters_toggle(self):
        # «по главам» без чанков бессмысленна: тумблер «Чанки» включаем сами
        # (просьба Ярослава 10.11.26)
        try:
            if self.chapters_var.get() and not self.chunk_var.get():
                self.chunk_var.set(True)
        except Exception:
            pass
        self.save_settings()
        self._sync_chunk_menu()
        if self._chapters_setting():
            self._refresh_chapters_count()   # число глав = число чанков (13.11.26)
        else:
            try:
                self.chunk_count_var.set(self._chunk_count_ok)   # вернуть ручной выбор
            except Exception:
                pass
        self.refresh_model_info()            # лимиты под число частей (17.11.26)

    def _on_chunk_key(self, *_):
        """В поле числа чанков проходят только цифры (буквы/минус срезаются)."""
        try:
            raw = self.chunk_count_var.get() or ""
            clean = re.sub(r"\D", "", raw)
            if clean != raw:
                self.chunk_count_var.set(clean)
        except Exception:
            pass

    def _commit_chunk_count(self, *_):
        """Число из поля ОБЯЗАНО доходить до настроек: раньше выбор жил только в
        виджете-меню и анализ брал дефолт (баг нашла связка 09.11.26). Верхней
        границы нет — сколько набрал, столько частей; пустое поле или ноль =
        откат к последнему годному значению."""
        try:
            n = int(re.sub(r"\D", "", self.chunk_count_var.get() or "") or 0)
        except Exception:
            n = 0
        if n < 1:
            try:
                n = max(1, int(self._chunk_count_ok))
            except Exception:
                n = 4
        self._chunk_count_ok = str(n)
        self.chunk_count_var.set(str(n))
        self.save_settings()
        self.refresh_model_info()          # пересчитать лимиты под новое число частей

    def _pick_setup_pack(self, label):
        """Выбор LLM-модели в окне первичной установки.
        (С 09.11.26 не используется: модель выбирается чекбоксами — см.
        _setup_llm_chosen; оставлено на случай возврата сегмента.)"""
        for p in self.MODEL_PACKS:
            if p["label"] == label:
                self._setup_pack = p
                break

    def _setup_llm_chosen(self):
        """Модели, отмеченные чекбоксами в окне первичной установки (список паков)."""
        vars_ = getattr(self, "_setup_llm_vars", None) or {}
        out = []
        for p in self.MODEL_PACKS:
            v = vars_.get(p["name"])
            if v is not None and v.get():
                out.append(p)
        return out

    def _emo_quick(self):
        """Кнопка «Добавить эмоции»: то же, что анализ «Без изменений» + «Добавить эмоции»."""
        if self.is_processing:
            return
        if self.current_engine == "Piper":
            messagebox.showinfo(
                _tr("Добавить эмоции"),
                _tr("Эмоции ставятся на Vox и Qwen. Переключите движок в карточке «ОЗВУЧКА»."))
            return
        try:
            self.preset_menu.set(self.NO_PROCESS)     # «Без изменений»
        except Exception as e:
            print(f"⚠️ Пресет: {e}")
        self._emo_pref = True
        try:
            self.emo_auto_var.set(True)
            self._on_emo_auto_toggle()               # подскажет, если у голоса нет эмоций
        except Exception as e:
            print(f"⚠️ Эмоции: {e}")
        self.start_full_process()

    def _sync_emo_auto(self):
        """«Добавить эмоции» имеет смысл только на Vox: на Piper переключатель гаснет."""
        cb = getattr(self, "emo_auto_cb", None)
        if cb is None:
            return
        if self.current_engine in ("Vox", "Qwen"):
            cb.configure(state="normal")
            self.emo_auto_var.set(bool(self._emo_pref))
        else:
            self._emo_pref = bool(self.emo_auto_var.get())
            cb.configure(state="disabled")
            self.emo_auto_var.set(False)

    def _on_emo_auto_toggle(self):
        """Включили «Добавить эмоции»: предупреждаем, если у голоса нет записанных эмоций."""
        self._emo_pref = bool(self.emo_auto_var.get())
        self.save_settings()
        if not self.emo_auto_var.get():
            return
        names = self._auto_emotion_names(self.tts_combo.get())
        if names:
            if self.current_engine == "Qwen":
                self.update_status("🎭 Разметю текст эмоциями — у Qwen весь справочник без записей")
            else:
                self.update_status("🎭 Разметю текст эмоциями: " + ", ".join(names))
        else:
            messagebox.showinfo(
                _tr("Добавить эмоции"),
                _tr("У голоса «{v}» пока нет записанных эмоций.\n\n"
                    "Нажми «🎙 Образец голоса» → «😊 Эмоции» и синтезируй их кнопкой ✨: "
                    "только записанные эмоции нейросеть и сможет ставить в скобках."
                    ).format(v=self.tts_combo.get()))

    def _emo_scope(self, speaker=None):
        """Чьи образцы эмоций учитываем: в «Книге по голосам» — весь каст (15.11.26).

        Разметка идёт одна на книгу, а говорит каждый персонаж своим голосом:
        список эмоций должен быть объединением по касту, иначе у персонажа с
        другим голосом маркер не сработает."""
        voices = []
        if getattr(self, "book_mode", False):
            try:
                voices = list(dict.fromkeys((getattr(self, "book_cast", {}) or {}).values()))
            except Exception:
                voices = []
        if not voices:
            name = speaker or getattr(self, "current_tts_name", "") or ""
            voices = [name] if name else []
        return voices

    def _auto_emotion_names(self, speaker):
        """Эмоции, которые реально сработают для этого голоса (образец записан)."""
        if self.current_engine == "Qwen":
            # Qwen не требует образцов-эмоций: маркеры из всего справочника
            # движок сам превращает в интонацию (_split_emotion_segments_qwen)
            return list(EMOTION_TAB.keys())
        if self.current_engine != "Vox":
            return []
        names = []
        for v in (self._emo_scope(speaker) or [speaker]):
            for label, _path, _text in self._emotion_samples(v).values():
                if label not in names:
                    names.append(label)
        return names

    _MARKER_LIKE = re.compile(r"\(\s*([A-Яа-яЁёA-Za-z][A-Яа-яЁёA-Za-z\s,;:-]{0,39})\s*\)")

    def _strip_unknown_markers(self, text, speaker):
        """Маркер эмоции, которой нет у голоса, вырезаем: иначе синтез прочитает
        «(радостный)» словами вместо интонации."""
        if self.current_engine == "Qwen":
            # у Qwen эмоции задаются инструкцией, а не образцом — годится весь справочник
            emos = {self._emo_stem(k): (k, "", "") for k in EMOTION_TAB}
        else:
            # в книге — объединение по касту: маркер, валидный для чужого голоса,
            # вырезать нельзя, иначе модель разметит, а мы сами всё сотрём (15.11.26)
            emos = {}
            for v in (self._emo_scope(speaker) or [speaker]):
                emos.update(self._emotion_samples(v))

        def fix(m):
            word = (re.split(r"[\s,;:]+", m.group(1).strip()) or [""])[0]
            return m.group(0) if word and emos.get(self._emo_stem(word)) else ""

        out = self._MARKER_LIKE.sub(fix, text or "")
        return re.sub(r"[ \t]{2,}", " ", out).strip()

    def _actual_llm(self):
        return self.llm_display.get(self.llm_combo.get(), self.llm_combo.get())

    # ================= ОТМЕНА =================

    def cancel_processes(self):
        self.cancel_event.set()
        # is_processing НЕ снимаем: рабочий поток ещё в цикле. Если разрешить запуск
        # сразу, второй поток дёрнет ту же модель — llama.cpp падает с GGML_ASSERT
        # (проверено: два потока на одном Llama = SIGSEGV). Флаг снимет finally потока.
        self.after(0, self.progress_bar.stop)
        self.after(0, lambda: self.update_status("⏹ Останавливаю…"))

    # ================= ОБРАБОТЧИКИ =================

    def on_engine_change(self, value):
        if value.startswith("Qwen"):
            eng = "Qwen"
        elif value.startswith("Vox"):
            eng = "Vox"
        else:
            eng = "Piper"
        if eng == "Qwen" and not self._qwen_installed():
            if self._vox_installed() and messagebox.askyesno(
                    _tr("Движок Qwen"),
                    _tr("Пакет qwen-tts не установлен. Скачать и установить его? (≈30 МБ)")):
                self._apply_engine("Qwen")
                self.save_settings()

                def qwork():
                    ok, out = self._qwen_pip_install()
                    if ok:
                        self._safe_ui(lambda: self.update_status(
                            _tr("✅ Пакет Qwen3-TTS установлен.")))
                        self._safe_ui(self._qwen_prepare)
                    else:
                        self._safe_ui(lambda out=out: self.update_status(
                            f"❌ qwen-tts: {out[-140:]}"))

                        def back():
                            self.engine_menu.set("Piper (CPU)")
                            self._apply_engine("Piper")
                            self.save_settings()
                        self._safe_ui(back)
                threading.Thread(target=qwork, daemon=True).start()
            else:
                self.engine_menu.set("Piper (CPU)")
                self._apply_engine("Piper")
                self.save_settings()
                messagebox.showwarning(
                    _tr("Движок Qwen"),
                    _tr("Пакет qwen-tts не установлен — движок Qwen недоступен. "
                        "Сначала нужна GPU-среда (движок Vox или первичная установка)."))
            return
        if eng == "Vox" and not self._vox_installed():
            # дополнение Vox не стоит — вместо ошибки предлагаем поставить
            self.engine_menu.set("Piper")
            self._apply_engine("Piper")
            self.save_settings()
            self._vox_wanted = True
            self._first_run_setup("vox")
            return
        self._apply_engine(eng)
        if eng == "Vox":
            self.update_status(f"Движок: {self._vox_var_name()} (GPU).")
            if self.vox_model is None:
                threading.Thread(target=self.load_vox_threaded, daemon=True).start()
        elif eng == "Qwen":
            self.update_status("Движок: Qwen3-TTS (GPU).")
            self._qwen_prepare()
        else:
            self.update_status(f"Движок: Piper (CPU). Голос: "
                               f"«{_voice_pretty(self.tts_combo.get())}»")
        self.save_settings()
        if getattr(self, "_voices_on", False):
            self._voices_fill()          # панель голосов показывает голоса НОВОГО движка

    # ================= ВИДЕОКАРТА (CUDA) =================

    def _gpu_binary(self):
        for name in ("llama-server.exe", "llama-server"):
            path = os.path.join(self.BASE_DIR, "tools", "llama-cuda", name)
            if os.path.exists(path):
                return path
        return None

    def _port_free(self, port):
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.4)
            return s.connect_ex(("127.0.0.1", port)) != 0

    def _stop_gpu_server(self):
        proc = self._gpu_server
        self._gpu_server = None
        self._gpu_server_port = None
        self._gpu_server_model = None
        self._gpu_server_ctx = None
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=10)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def _ensure_gpu_server(self, model_path, n_ctx):
        """Поднимает llama-server на CUDA и ждёт, пока модель встанет на видеокарту."""
        exe = self._gpu_binary()
        if not exe:
            raise Exception("CUDA-сборка llama.cpp не найдена:\n"
                            + os.path.join(self.BASE_DIR, "tools", "llama-cuda"))

        if (self._gpu_server is not None and self._gpu_server.poll() is None
                and self._gpu_server_model == model_path and self._gpu_server_ctx == n_ctx):
            return self._gpu_server_port

        self._stop_gpu_server()

        port = next((p for p in (8123, 8124, 8125, 8126) if self._port_free(p)), None)
        if port is None:
            raise Exception("Нет свободного порта для GPU-сервера (8123–8126 заняты)")

        log_path = os.path.join(self.BASE_DIR, "tools", "llama-cuda", "server.log")
        log = open(log_path, "w", encoding="utf-8", errors="ignore")

        cmd = [exe, "-m", model_path, "-ngl", "999", "-c", str(int(n_ctx)),
               "--host", "127.0.0.1", "--port", str(port), "--jinja", "--no-warmup"]
        print("🚀 GPU-сервер:", " ".join(cmd))
        try:
            proc = subprocess.Popen(cmd, cwd=os.path.dirname(exe), stdout=log, stderr=subprocess.STDOUT,
                                    creationflags=0x08000000)  # CREATE_NO_WINDOW
        except Exception as e:
            log.close()
            raise Exception(f"Не удалось запустить GPU-сервер: {e}")

        import urllib.request
        deadline = time.time() + 180
        while time.time() < deadline:
            if proc.poll() is not None:
                log.close()
                tail = ""
                try:
                    with open(log_path, encoding="utf-8", errors="ignore") as f:
                        tail = "".join(f.readlines()[-12:])
                except Exception:
                    pass
                hint = _tr(
                    "Не хватает памяти видеокарты. Включите «Чанки» в карточке «МОДЕЛЬ ИИ» "
                    "и разделите текст на части — так нужно меньше памяти. Или уменьшите "
                    "«Контекст» ползунком.")
                raise Exception(_tr("GPU-сервер завершился при загрузке модели.\n")
                                + tail.strip()[-600:] + "\n\n" + hint)
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(1.0)
        else:
            log.close()
            raise Exception("GPU-сервер не ответил за 180 секунд")

        self._gpu_server = proc
        self._gpu_server_port = port
        self._gpu_server_model = model_path
        self._gpu_server_ctx = n_ctx
        self.after(0, lambda: self.update_status(f"✅ Модель на видеокарте (порт {port})"))
        return port

    def _update_gpu_labels(self):
        """Активный режим — тёмным, неактивный — серым."""
        on = bool(self.llm_gpu_var.get())
        if hasattr(self, "lbl_mode_cpu") and hasattr(self, "lbl_mode_gpu"):
            self.lbl_mode_cpu.configure(text_color=COLOR_TEXT_SEC if on else COLOR_TEXT_MAIN)
            self.lbl_mode_gpu.configure(text_color=COLOR_TEXT_MAIN if on else COLOR_TEXT_SEC)

    def _on_gpu_toggle(self):
        self.save_settings()
        self._update_gpu_labels()
        self.refresh_model_info()     # оценка памяти зависит от режима (ОЗУ/VRAM)
        if not self.llm_gpu_var.get():
            self._stop_gpu_server()
            self.update_status("Режим: процессор (CUDA выключена)")
            return
        if not self._gpu_binary():
            self._offer_cuda_download()
            return
        self.update_status("Режим: видеокарта (CUDA)")

    # ---------------- CUDA-сборка llama.cpp: авто-докачка ----------------
    # Та же сборка, что лежит в dev-папке tools/llama-cuda (проверена на NVIDIA RTX).
    # Сборка и CUDA-рантайм (cublas/cudart) — два отдельных архива на GitHub.
    LLAMA_CUDA_TAG = "b11829"
    LLAMA_CUDA_ZIPS = (
        ("llama-cuda-main.zip",
         "https://github.com/ggml-org/llama.cpp/releases/download/b11829/"
         "llama-b11829-bin-win-cuda-12.4-x64.zip", 273_000_000),
        ("llama-cuda-cudart.zip",
         "https://github.com/ggml-org/llama.cpp/releases/download/b11829/"
         "cudart-llama-bin-win-cuda-12.4-x64.zip", 391_000_000),
    )

    def _gpu_rollback(self):
        """CUDA-сборка не получена — переключаем режим обратно на процессор."""
        self.llm_gpu_var.set(False)
        self._update_gpu_labels()
        self.save_settings()

    def _has_nvidia(self):
        return bool(shutil.which("nvidia-smi"))

    def _cuda_wanted(self):
        """Нужна ли сборка видеокарты в пакет модели: NVIDIA есть, самой сборки нет."""
        return self._has_nvidia() and not self._gpu_binary()

    def _fetch_cuda_pack(self, cb, cancel, on_extract=None):
        """Общее: качает оба архива в tools/ и распаковывает в tools/llama-cuda.
        cb(номер_файла, скачано, всего) — прогресс. True — сборка на месте,
        False — скачивание отменено. Оборванное продолжается с места (.part)."""
        import zipfile
        zips = self.LLAMA_CUDA_ZIPS
        tools = os.path.join(self.BASE_DIR, "tools")
        target = os.path.join(tools, "llama-cuda")
        os.makedirs(target, exist_ok=True)
        for i, (zname, url, _approx) in enumerate(zips):
            if not self._fetch_file(url, os.path.join(tools, zname),
                                    on_bytes=(lambda d, t, _i=i: cb(_i, d, t)),
                                    cancel=cancel):
                return False
        if on_extract is not None:
            try:
                on_extract()
            except Exception:
                pass
        for zname, _url, _approx in zips:
            zp = os.path.join(tools, zname)
            with zipfile.ZipFile(zp) as z:
                for n in z.namelist():
                    parts = n.replace("\\", "/").split("/")
                    if not parts[-1] or ".." in parts:
                        continue
                    with z.open(n) as src, open(os.path.join(target, parts[-1]), "wb") as dst:
                        shutil.copyfileobj(src, dst, 262144)
            os.remove(zp)
        return self._gpu_binary()

    def _offer_cuda_download(self):
        """GPU включили, а сборки нет. NVIDIA есть — докачиваем сами сразу, без
        предложений (сборка ставится один раз — она идёт в пакете вместе с моделью ИИ).
        NVIDIA нет — докачка не поможет: возвращаем режим на процессор."""
        if not self._has_nvidia():
            messagebox.showwarning(
                _tr("Видеокарта"),
                _tr("Для режима «Видеокарта» нужна видеокарта NVIDIA — она не найдена.\n"
                    "Режим возвращён на процессор."))
            self._gpu_rollback()
            return
        old = getattr(self, "_cuda_dialog", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift()
                old.focus_force()
                return
        except Exception:
            pass

        dlg = ctk.CTkToplevel(self)
        dlg.title(_tr("Видеокарта"))
        dlg.geometry("540x330")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.configure(fg_color=COLOR_BG)
        _apply_dialog_icon(dlg)
        dlg.after(150, lambda: _apply_dialog_icon(dlg))
        self._cuda_dialog = dlg
        self._cuda_cancel = threading.Event()
        self._cuda_thread = None

        def _on_close(event=None):
            if event is None or getattr(event, "widget", None) is dlg:
                self._cuda_cancel.set()
                if not self._gpu_binary():
                    self._gpu_rollback()

        dlg.bind("<Destroy>", _on_close)

        body = ctk.CTkFrame(dlg, fg_color=COLOR_PANEL, corner_radius=R_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(body, text=_tr("Нужна CUDA-сборка llama.cpp"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD).pack(pady=(16, 4))
        ctk.CTkLabel(body, justify="left", wraplength=470, font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC,
                     text=_tr("llama.cpp для видеокарт NVIDIA, ≈630 МБ — докачивается автоматически "
                              "и только один раз.\nМожно отменить: тогда режим вернётся на процессор.")
                     ).pack(padx=16, anchor="w")

        bar = ctk.CTkProgressBar(body, height=10, corner_radius=6, progress_color="#c6763a",
                                 fg_color=COLOR_CARD2)
        bar.set(0)
        bar.pack(fill="x", padx=16, pady=(16, 6))
        info = ctk.CTkLabel(body, text=_tr("Сборка не скачана"), font=FONT_TINY,
                            text_color=COLOR_TEXT_SEC)
        info.pack(anchor="w", padx=16)

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(12, 14), side="bottom")

        btn_go = ctk.CTkButton(row, text=_tr("Отмена"), width=150, height=34,
                               corner_radius=R_PANEL, font=FONT_SUBHEADER,
                               fg_color="#c6763a", hover_color="#a95f2c",
                               text_color=COLOR_ON_ACCENT,
                               command=lambda: self._start_cuda_download(dlg, bar, info, btn_go))
        btn_go.pack(side="left")
        self._start_cuda_download(dlg, bar, info, btn_go)

    def _start_cuda_download(self, dlg, bar, info, btn):
        if self._cuda_thread is not None and self._cuda_thread.is_alive():
            self._cuda_cancel.set()
            btn.configure(text=_tr("Отмена…"), state="disabled")
            return
        self._cuda_cancel = threading.Event()
        btn.configure(text=_tr("Отмена"))
        self._cuda_thread = threading.Thread(target=self._download_cuda_pack,
                                             args=(dlg, bar, info, btn), daemon=True)
        self._cuda_thread.start()

    def _download_cuda_pack(self, dlg, bar, info, btn):
        """Качает сборку и CUDA-рантайм в tools/, распаковывает в tools/llama-cuda."""
        zips = self.LLAMA_CUDA_ZIPS
        total_all = sum(a for _, _, a in zips)

        def set_info(text):
            try:
                if dlg.winfo_exists():
                    info.configure(text=text)
            except Exception:
                pass

        def set_btn(text, state="normal"):
            try:
                if dlg.winfo_exists():
                    btn.configure(text=text, state=state)
            except Exception:
                pass

        drawn = [0.0]

        def cb(i, d, t):
            now = time.time()
            if now - drawn[0] > 0.25 or d >= t:
                drawn[0] = now
                acc = sum(a for _, _, a in zips[:i]) + d
                pct = acc / total_all if total_all else 0
                self._ui(set_info, f"{i + 1}/{len(zips)} · {d / 1048576:,.0f} / "
                                   f"{t / 1048576:,.0f} " + _tr("МБ") +
                         f" · {pct * 100:.0f}%")
                self._ui(bar.set, min(pct, 1.0))

        try:
            if not self._fetch_cuda_pack(cb, self._cuda_cancel,
                                         on_extract=lambda: self._ui(set_info,
                                                                     _tr("Распаковка…"))):
                if not self._cuda_cancel.is_set():
                    raise Exception(_tr("Сборка не найдена после распаковки"))
                self._ui(set_btn, _tr("Продолжить"))
                self._ui(set_info, _tr("Загрузка остановлена — можно продолжить позже"))
                self._gpu_rollback()
                return
            self._ui(bar.set, 1.0)
            try:
                if dlg.winfo_exists():
                    dlg.destroy()
            except Exception:
                pass
            self.after(0, lambda: self.update_status("✅ " + _tr("CUDA-сборка установлена")))
        except Exception as e:
            self._ui(set_info, f"{_tr('Ошибка загрузки')}: {e}")
            self._ui(set_btn, _tr("Повторить"))
            self._gpu_rollback()

    def load_vox_threaded(self):
        self._stop_gpu_server()  # освобождаем VRAM: модель анализа не должна мешать Vox
        _nm = self._vox_var_name()
        _g, _d = ("готов", "недоступен") if _nm == "Vox Turbo" else ("готова", "недоступна")
        self.after(0, lambda: self.update_status(f"⏳ Загрузка {_nm} (веса ~5 ГБ)..."))
        if self.load_vox(show_errors=True):
            self.after(0, lambda: self.update_status(f"✅ {_nm} {_g} (GPU)"))
        else:
            self.after(0, lambda: self.update_status(f"❌ {_nm} {_d}"))

    def on_tts_change(self, value):
        self.after(30, self._sync_docbar_voice)
        if self.current_engine == "Piper":
            self.load_tts_on_select()
        elif self.current_engine == "Qwen":
            if value in QWEN_DISPLAY:
                _sid, _gen, desc = QWEN_BY_DISPLAY[value]
                self.current_tts_name = value
                self.update_status(f"✅ Голос «{value}» — встроенный Qwen ({desc})")
                self._sync_qwen_instruct()
            else:
                vid, info = self._find_voice(value)
                if info is None:
                    return
                path = info.get("path") or ""
                if not path or not os.path.exists(path):
                    self.add_custom_voice(initial_slot=value)  # пустой слот — сразу на запись
                    return
                self.current_tts_name = value
                self.update_status(f"✅ Голос «{value}» — клон Qwen по образцу")
                self._sync_qwen_instruct()
        elif self.current_engine == "Vox":
            vid, info = self._find_voice(value)
            self._sync_vox_voice_field(value)  # имя на кнопке + строка-описание
            if info is None:
                return
            path = info.get("path") or ""
            if not path or not os.path.exists(path):
                self.add_custom_voice(initial_slot=value)  # пустой слот — сразу на запись
                return
            self.current_tts_name = value
            emos = [lbl for lbl, _p, _t in self._emotion_samples(value).values()]
            hint = f" · эмоции: {', '.join(emos)}" if emos else ""
            self.update_status(f"✅ Голос «{value}» активен{hint}")
        if value:
            self.engine_voices[self.current_engine] = value   # у каждого движка свой голос
        self.save_settings()

    def add_custom_voice(self, initial_slot=None):
        """Записать/перезаписать образец: текущий слот, пустой слот или новый."""
        target = initial_slot or self.tts_combo.get()
        vid, info = self._find_voice(target)
        if info is None:
            vid, info = self._first_empty_voice()
        if info is None:
            vid = self._next_voice_id()
            info = {"name": f"Свой {vid}", "path": "", "text": ""}
            self.custom_voices[vid] = info
        self.voice_dialog = VoiceRecorderDialog(self, self._apply_custom_voice, vid,
                                                info.get("name"), self.custom_voices)

    def _apply_custom_voice(self, path, text, slot_id, name, engine=None, desc=None):
        slot_id = str(slot_id)
        name = (name or "").strip() or f"Свой {slot_id}"
        # имена не должны совпадать — иначе в списке не выбрать нужный голос
        base, n = name, 2
        while any(isinstance(i, dict) and i.get("name") == name and k != slot_id
                  for k, i in self.custom_voices.items()):
            name = f"{base} ({n})"
            n += 1
        # пример-заглушку храним в исходном виде, каким бы языком интерфейса он ни был показан
        _sample = VoiceRecorderDialog.DEFAULT_TEXT
        if text.strip() in (_tr(_sample), _sample):
            text = _sample
        prev = self.custom_voices.get(slot_id)
        info = {"name": name, "path": path, "text": text}
        if isinstance(prev, dict) and prev.get("samples"):
            info["samples"] = prev["samples"]   # эмоции живут в том же слоте — не теряем
        if isinstance(prev, dict) and prev.get("instruct"):
            info["instruct"] = prev["instruct"] # паспорт дизайн-голоса — не теряем
        if isinstance(prev, dict) and prev.get("desc"):
            info["desc"] = prev["desc"]         # подпись голоса для строки под сеткой
        if isinstance(prev, dict) and prev.get("gain") is not None:
            info["gain"] = int(prev["gain"])    # громкость всего голоса — не теряем
        if desc and str(desc).strip():
            info["desc"] = str(desc).strip()[:200]
        # голос принадлежит движку, под которым записан: списки голосов разделены (Ярослав 05.11)
        eng = engine if engine in ("Vox", "Qwen") else (
            self.current_engine if self.current_engine in ("Vox", "Qwen") else "Vox")
        info["engine"] = eng
        self.custom_voices[slot_id] = info
        self._ensure_empty_slot()  # после записи появляется следующий пустой слот
        if self.current_engine == "Qwen":
            self.tts_combo.configure(values=self._qwen_combo_values())
        elif self.current_engine == "Vox":
            self.tts_combo.configure(values=self.voice_values("Vox"))
        if eng == self.current_engine:
            # голос сохранён для текущего движка — сразу делаем его текущим
            self.tts_combo.set(name)
            self.current_tts_name = name
            self.engine_voices[self.current_engine] = name
        else:
            self.update_status(f"✅ Голос «{name}» сохранён для движка {eng}")
        self.update_status(f"✅ Голос «{name}» сохранён")
        if self.current_engine == "Vox":
            self._sync_vox_voice_field()       # поле: новый голос/подсветка
        self.save_settings()

    def _delete_voice(self, vid=None, name=None):
        """Убрать свой голос из списка (Vox/Qwen): указанный слот vid+name или
        текущий выбранный. Файл образца сносим, только если он лежит в
        хранилище приложения; чужие файлы не трогаем."""
        try:
            if vid is None:
                name = self.tts_combo.get()
                vid, info = self._find_voice(name)
            else:
                vid = str(vid)
                info = self.custom_voices.get(vid)
                name = name or (info or {}).get("name") or ""
            if vid is None or not isinstance(info, dict) or not info.get("path"):
                return
            if not messagebox.askyesno(_tr("Удалить"),
                                       f"{_tr('Удалить голос')} «{name}»?", parent=self):
                return
            path = (info.get("path") or "").strip()
            gone = ""
            try:
                p = os.path.abspath(path)
                root_app = os.path.abspath(self.BASE_DIR)
                inside = p.lower().startswith(root_app.lower() + os.sep)
                builtin = (os.sep + "voices_builtin" + os.sep).lower() in p.lower()
                if inside and not builtin and os.path.isfile(p):
                    os.remove(p)
                    gone = f" {_tr('(образец-файл тоже удалён)')}"
            except Exception:
                pass
            del self.custom_voices[vid]
            self.engine_voices = {k: v for k, v in self.engine_voices.items() if v != name}
            if self.current_tts_name == name:
                self.current_tts_name = None
            self._ensure_empty_slot()
            eng = self.current_engine
            names = (self._qwen_combo_values() if eng == "Qwen"
                     else self.voice_values("Vox") if eng == "Vox" else [])
            self.tts_combo.configure(values=names)
            filled = [i.get("name") for _, i in self._voice_items()
                      if isinstance(i, dict) and i.get("path")
                      and os.path.exists(i.get("path") or "")
                      and self._voice_engine(i) == eng]
            nxt = filled[-1] if filled else (names[0] if names else "")
            if nxt:
                self.tts_combo.set(nxt)
                self.current_tts_name = nxt
                self.engine_voices[eng] = nxt
                if eng == "Qwen":
                    self._sync_qwen_instruct()
            if self.current_engine == "Vox":
                self._sync_vox_voice_field(nxt or None)   # поле: чипа больше нет
            self.save_settings()
            self.update_status(f"🗑 {_tr('Голос удалён')}: {name}{gone}")
            return True
        except Exception as e:
            self.update_status(f"❌ Ошибка: {e}")
        return False

    def _apply_emotion_voice(self, path, text, slot_id, label):
        """Сохранить образец эмоции внутри существующего голоса."""
        slot_id = str(slot_id)
        info = self.custom_voices.get(slot_id)
        if not isinstance(info, dict):
            return
        label = (label or "").strip()
        if not label:
            return
        samples = info.get("samples")
        if not isinstance(samples, dict):
            samples = info["samples"] = {}
        stem = self._emo_stem(label)
        for old in [k for k in samples if self._emo_stem(k) == stem and k != label]:
            samples.pop(old, None)          # «радостно» и «радостный» — одна эмоция, перезапись
        _sample = VoiceRecorderDialog.DEFAULT_TEXT
        if text.strip() in (_tr(_sample), _sample):
            text = _sample
        _g = (samples.get(label) or {}).get("gain")
        samples[label] = {"path": path, "text": text}
        if _g:
            samples[label]["gain"] = _g     # ползунок громкости пережидает перезапись
        self.update_status(f"✅ Эмоция «{label}» добавлена к голосу «{info.get('name')}»")
        self.save_settings()

    # ---------------- панель эмоций (правая колонка, Vox) ----------------

    # русское название эмоции (по 5 первым буквам, как _emo_stem) ->
    # инструкция для VoxCPM2 на английском (контролируемое клонирование:
    # тембр из нейтрального образца, интонация — из описания в скобках)
    EMOTION_INSTR = {_emo_key(n): i for n, (i, _) in EMOTION_TAB.items()}

    # ---------------- эмоции голоса (API для колонки в окне «Образец голоса») ----------------

    _emo_busy = False
    _emo_batch = None
    voice_dialog = None     # открытое окно «Образец голоса» — обновляем колонку после синтеза

    def _refresh_voice_dialog(self):
        d = self.voice_dialog
        try:
            if d is not None and d.winfo_exists():
                d._refresh_emotions()
        except Exception:
            pass

    def _emo_neutral(self, slot_id):
        """Нейтральный образец слота (путь, текст) — база для синтеза эмоции."""
        info = self.custom_voices.get(str(slot_id)) or {}
        path = info.get("path") or ""
        if not path or not os.path.exists(path):
            return None
        return path, (info.get("text") or VoiceRecorderDialog.DEFAULT_TEXT)

    def _emo_scroll_refresh(self, rows=None):
        """Пересчитать площадь прокрутки списка эмоций.

        CTk пересчитывает scrollregion только когда меняют размер всей площадки;
        когда же внутри просто добавляются/исчезают строки, площадь остаётся
        старой и колесо мыши «не едет» — до пятой записи не достаться (просьба
        Ярослава, 11.11.26). Пересчитываем сами."""
        box = None
        for row in (rows if rows is not None
                    else getattr(self, "_emo_rows_all", [])) or []:
            m = row["frame"].master
            if m is not None and hasattr(m, "_parent_canvas"):
                box = m
                break
        if box is None:
            return
        try:
            cv = box._parent_canvas
            cv.update_idletasks()
            cv.configure(scrollregion=cv.bbox("all") or "-1 -1 0 0")
        except Exception:
            pass

    def refresh_emotion_rows(self, rows, slot_id):
        """Окно образца спрашивает, что уже есть в слоте по эмоциям."""
        self._emo_rows_all = rows          # для отложенного пересчёта линий громкости
        info = self.custom_voices.get(str(slot_id)) or {}
        samples = info.get("samples") or {}
        for row in rows:
            label = (row["ent"].get() or "").strip()
            row["label"] = label
            if not label:
                row["stat"].configure(text="— " + _tr("не задана"))
                for b in (row["rec"], row["syn"], row["del"]):
                    b.configure(state="disabled")
                self._emo_play_btn(row, False)
                self._emo_gain_slider(row, False)
                continue
            smp = samples.get(label)
            if smp and os.path.exists(smp.get("path") or ""):
                row["stat"].configure(text="✅ " + _tr("записана"))
                for b in (row["rec"], row["syn"], row["del"]):
                    b.configure(state="normal")
                self._emo_play_btn(row, True)
                try:    # куда ползунок поставили раньше — вернуть как было
                    row["gain"].set(max(-5, min(5, int(smp.get("gain") or 0))))
                except Exception:
                    pass
                self._emo_gain_slider(row, True)
            else:
                row["stat"].configure(text="— " + _tr("не записана"))
                row["rec"].configure(state="normal")
                row["syn"].configure(state="normal")
                row["del"].configure(state="disabled")
                self._emo_play_btn(row, False)
                self._emo_gain_slider(row, False)

        # строки поменялись (появились/исчезли ползунки) — площадь прокрутки тоже
        self._emo_scroll_refresh(rows)

    def _emo_gain_slider(self, row, show):
        """
        Ползунок громкости эмоции — справа от «▶», виден только у записанной
        эмоции (просьба Ярослава, 11.11.26). Линия симметрична кнопке
        «Синтезировать» (одинаковый вылет слева и справа), справа от неё —
        значок громкости; размеры считает _emo_gain_line.
        """
        sl = row.get("gain")
        if sl is None:
            return
        try:
            if show:
                sl.configure(state="normal")
                self._emo_gain_mark(row, int(round(float(sl.get()))))
                if sl.winfo_manager() != "pack":
                    sl.pack(side="left", padx=(10, 0))
                ico = row.get("gico")
                if ico is not None and ico.winfo_manager() != "pack":
                    ico.pack(side="left", padx=(8, 0))
                self._schedule_gain_layout()
            else:
                sl.configure(state="disabled")
                if sl.winfo_manager() == "pack":
                    sl.pack_forget()
                ico = row.get("gico")
                if ico is not None and ico.winfo_manager() == "pack":
                    ico.pack_forget()
        except Exception:
            pass

    # выступ линии за границы кнопки «Синтезировать» (пикселей с каждой стороны)
    GAIN_OVERHANG = 12

    def _schedule_gain_layout(self):
        """Пересчёт линий громкости одним отложенным проходом: рядов много,
        а мерилом служит уже разложенная кнопка «Синтезировать»."""
        try:
            job = getattr(self, "_gain_job", None)
            if job:
                self.after_cancel(job)
            self._gain_job = self.after(140, self._relayout_gain)
        except Exception:
            pass

    def _relayout_gain(self):
        self._gain_job = None
        try:
            self.update_idletasks()
        except Exception:
            pass
        for row in getattr(self, "_emo_rows_all", []) or []:
            self._emo_gain_line(row)
        self._emo_scroll_refresh()

    def _emo_gain_line(self, row):
        """Линия «ползунок + значок» относительно кнопки «Синтезировать»:
        ползунок выходит за неё на столько же слева и справа (просьба Ярослава,
        11.11.26), значок громкости — в освобождённом месте справа."""
        sl, ico = row.get("gain"), row.get("gico")
        play, syn = row.get("play"), row.get("syn")
        if not all((sl, ico, play, syn)):
            return
        try:
            if sl.winfo_manager() != "pack" or not sl.winfo_ismapped():
                return
            if not syn.winfo_ismapped() or syn.winfo_width() < 40:
                return
            o = self.GAIN_OVERHANG
            srow = play.master
            syn_l, syn_r = syn.winfo_x(), syn.winfo_x() + syn.winfo_width()
            right = srow.winfo_x() + srow.winfo_width() - 2
            base = play.winfo_x() + play.winfo_width()   # где начался бы ползунок без отступа
            left = max(base + 6, syn_l - o)
            gap, ico_w = 6, max(ico.winfo_reqwidth(), 30)
            end = min(syn_r + o, right - gap - ico_w)    # значку всегда хватает места
            w = int(end - left)
            if w < 60:                                   # окно очень узкое — не мучим
                sl.configure(width=60)
                sl.pack(side="left", padx=(max(4, left - base), 0))
                ico.pack(side="left", padx=(gap, 0))
                return
            sl.configure(width=w)
            sl.pack(side="left", padx=(max(0, left - base), 0))
            ico.pack(side="left", padx=(gap, 0))
        except Exception:
            pass

    @staticmethod
    def _gain_icon_text(steps):
        """Значок у ползунка: тише / как записано / громче."""
        if steps < 0:
            return "🔉", COLOR_TEXT_SEC
        if steps > 0:
            return "📢", COLOR_BRAND
        return "🔊", COLOR_TEXT_SEC

    def _emo_gain_mark(self, row, steps):
        """Подкрасить значок под текущее положение ползунка."""
        ico = row.get("gico")
        if ico is None:
            return
        try:
            txt, col = self._gain_icon_text(int(steps))
            ico.configure(text=txt, text_color=col)
        except Exception:
            pass

    @staticmethod
    def _emo_play_btn(row, show):
        """«▶» у статуса эмоции: у записанной — показать, иначе скрыть."""
        btn = row.get("play")
        if btn is None:
            return
        try:
            if show:
                btn.pack(side="left", padx=(6, 0))
                btn.configure(state="normal", text="▶")
            else:
                btn.pack_forget()
                btn.configure(state="disabled", text="▶")
        except Exception:
            pass

    # ---------- «Записать все эмоции»: очередь (просьба Ярослава, 14.11.26) ----------

    def emo_synth_batch(self, slot_id, labels):
        """Поставить все эмоции в очередь: каждая синтезируется после предыдущей."""
        self._emo_batch = {"slot": str(slot_id), "labels": list(labels),
                           "done": [], "fail": [], "cur": None}
        self._emo_batch_next()

    def _emo_batch_next(self):
        b = getattr(self, "_emo_batch", None)
        if not b:
            return
        if not b["labels"]:
            done, fail = len(b["done"]), len(b["fail"])
            self._emo_batch = None
            msg = f"✅ {_tr('Записано эмоций')}: {done}"
            if fail:
                msg += f" · {_tr('с ошибкой')}: {fail}"
            self.update_status(msg)
            self._refresh_voice_dialog()
            return
        label = b["labels"].pop(0)
        b["cur"] = label
        total = len(b["done"]) + len(b["fail"]) + len(b["labels"]) + 1
        self.update_status(f"⏳ «{label}» — {len(b['done']) + len(b['fail']) + 1}/{total}")
        self.emotion_synth(b["slot"], label)

    def _emo_batch_step(self, ok):
        """Отметить результат текущей эмоции и запустить следующую из очереди."""
        b = getattr(self, "_emo_batch", None)
        if not b:
            return False
        (b["done"] if ok else b["fail"]).append(b.get("cur"))
        self.after(80, self._emo_batch_next)     # даём окну перерисоваться
        return True

    def emotion_synth(self, slot_id, label):
        """Синтез эмоционального образца нейросетью из нейтрального образца этого голоса."""
        if self._emo_busy:
            self.update_status(_tr("Синтез идёт — подожди."))
            return
        if self.current_engine != "Vox":
            self.update_status("❌ " + _tr("Эмоции синтезирует движок Vox — переключитесь на него."))
            return
        base = self._emo_neutral(slot_id)
        if base is None:
            self.update_status("❌ " + _tr("Сначала запишите нейтральный образец голоса."))
            return
        label = (label or "").strip()
        instr = self.EMOTION_INSTR.get(self._emo_stem(label))
        if not instr:
            self.update_status("❌ " + _tr("Не знаю такую эмоцию. Напиши: радостный, грустный, злой…"))
            return
        ref_wav, ref_text = base
        _lang = "en" if VoiceRecorderDialog._is_english(ref_text) else "ru"
        phrase = VoiceRecorderDialog._emo_sample_text(label, lang=_lang)
        if phrase in (VoiceRecorderDialog._EMO_FALLBACK_RU, VoiceRecorderDialog._EMO_FALLBACK_EN):
            phrase = ref_text      # эмоция вне справочника — берём текст самого образца
        self._emo_busy = True
        self.update_status(f"⏳ {_tr('Синтез эмоции')} «{label}»...")

        def work():
            try:
                if not self.load_vox(show_errors=True):
                    raise Exception(_tr("VoxCPM2 недоступна"))
                _turbo_used = False
                if self.vox_model is None and getattr(self, "vox_turbo", None) is not None:
                    _turbo_used = True
                    out = self._vox_generate_turbo(f"({instr}){phrase}", ref_wav, "")
                else:
                    m = self.vox_model
                    out, last = None, None
                    for kw in ({"cfg_value": 2.0, "inference_timesteps": 10},
                               {"cfg_value": 2.0}, {}):
                        try:
                            out = m.generate(text=f"({instr}){phrase}", reference_wav_path=ref_wav, **kw)
                            break
                        except TypeError as e:
                            last = e
                        except Exception as e:
                            last = e
                            break
                    if out is None:
                        raise Exception(f"VoxCPM2: {last}")
                arr, sr = self._vox_to_int16(out)
                if len(arr):
                    f32 = arr.astype(np.float32) / 32768.0
                    peak = float(np.max(np.abs(f32)))
                    if peak > 0.95:
                        f32 *= 0.95 / peak
                    arr = (np.clip(f32, -1.0, 1.0) * 32767).astype(np.int16)
                # классик: автоподтяжка скорости ×2, как во всей озвучке FAIR;
                # Turbo уже в естественном темпе — не ускоряем
                if len(arr) and not _turbo_used:
                    print(f"🎚 Эмоция «{label}»: {(len(arr) / sr):.2f} с → ускоряем "
                          f"×{self._vox_speed_factor():g}, как обычный синтез текста")
                    arr = self._stretch_int16(arr, self._vox_speed_factor())
                fp = os.path.join(BASE_DIR,
                                  VoiceRecorderDialog._emotion_filename(slot_id, label))
                with wave.open(fp, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(sr)
                    w.writeframes(arr.tobytes())
                secs = len(arr) / max(sr, 1)
                self.after(0, lambda: self._emotion_synth_ok(slot_id, label, fp, phrase, secs))
            except Exception as e:
                self.after(0, lambda e=e: self._emotion_synth_fail(e))

        threading.Thread(target=work, daemon=True).start()

    def _emotion_synth_ok(self, slot_id, label, fp, phrase, secs):
        self._emo_busy = False
        batch = self._emo_batch_step(True)
        info = self.custom_voices.get(str(slot_id))
        if isinstance(info, dict):
            samples = info.setdefault("samples", {})
            stem = self._emo_stem(label)
            for old in [k for k in samples
                        if self._emo_stem(k) == stem and k != label]:
                samples.pop(old, None)
            _g = (samples.get(label) or {}).get("gain")
            samples[label] = {"path": fp, "text": phrase, "synth": True}
            if _g:
                samples[label]["gain"] = _g     # ползунок громкости тот же
            self.save_settings()
        self._refresh_voice_dialog()
        if not batch:      # в очереди «Записать все» статус ведёт сама очередь
            self.update_status(f"✨ «{label}» — {_tr('синтезирована')} ({secs:.1f} с)")

    def _emotion_synth_fail(self, err):
        self._emo_busy = False
        batch = self._emo_batch_step(False)
        if not batch:
            self.update_status(f"❌ {_tr('Эмоция не синтезирована')}: {str(err)[:160]}")
        else:
            print(f"⚠️ Эмоция в очереди не синтезирована: {str(err)[:160]}")
        self._refresh_voice_dialog()

    def delete_emotion(self, slot_id, label):
        """Убрать эмоцию из слота (файл синтезированной эмоции тоже удаляем)."""
        info = self.custom_voices.get(str(slot_id))
        if not isinstance(info, dict):
            return
        smp = (info.get("samples") or {}).get(label)
        if not isinstance(smp, dict):
            return
        info["samples"].pop(label, None)
        try:
            p = (smp.get("path") or "").replace("\\", "/")
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
        self.save_settings()
        self.update_status(f"🗑 {_tr('Эмоция')} «{label}» — {_tr('удалена')}")
        self._refresh_voice_dialog()

    def on_llm_change(self, value):
        self.unload_llm()  # освобождаем память под новую модель
        self.update_status("Выбрана модель. Загрузится при анализе.")
        self._probe_model(value)
        self.save_settings()

    def scan_models(self):
        self.update_status("Сканирование моделей…")
        base = self.BASE_DIR
        tts_files = glob.glob(os.path.join(base, "*.onnx")) + glob.glob(os.path.join(base, "models", "*.onnx"))
        self.tts_models = {os.path.basename(f).replace(".onnx", ""): f for f in tts_files}

        llm_files = glob.glob(os.path.join(base, "*.gguf")) + glob.glob(os.path.join(base, "models_llm", "*.gguf"))
        self.llm_models = {os.path.basename(f): f for f in llm_files}
        for nm, pth in self.external_llms.items():
            if os.path.exists(pth):
                self.llm_models[nm] = pth

        self._rebuild_llm_menu()
        # панель «Модель ИИ» открыта — обновить список (после скачивания/выбора)
        try:
            if getattr(self, "_models_on", False):
                self._models_fill()
        except Exception:
            pass

    def _rebuild_llm_menu(self, keep=None):
        """Меню моделей: найденные в models_llm/ + добавленные пользователем вручную."""
        self.llm_display = {}
        seen = set()
        for actual in sorted(self.llm_models.keys()):
            disp = actual if len(actual) <= 32 else actual[:29] + "..."
            while disp in seen:
                disp += "_"
            seen.add(disp)
            self.llm_display[disp] = actual
        if not self.llm_display:
            # пустой список: без подсказки CTkOptionMenu показывает «CTkOptionMenu»
            self.llm_combo.configure(values=[], state="disabled")
            self.llm_combo.set(_tr("Нет модели — нажмите «Другая модель»"))
            return
        self.llm_combo.configure(values=list(self.llm_display.keys()), state="normal")
        if keep and keep in self.llm_display:
            self.llm_combo.set(keep)
        elif self.llm_display:
            self.llm_combo.set(list(self.llm_display.keys())[0])

    def pick_llm_file(self):
        """Добавить свою GGUF-модель для анализа текста (из любой папки)."""
        start = os.path.join(self.BASE_DIR, "models_llm")
        path = filedialog.askopenfilename(
            title="Выберите модель .gguf для анализа текста",
            initialdir=start if os.path.isdir(start) else self.BASE_DIR,
            filetypes=[("Модель GGUF", "*.gguf"), ("Все файлы", "*.*")])
        if not path:
            return
        path = os.path.abspath(path)
        if not path.lower().endswith(".gguf"):
            messagebox.showwarning("Внимание", "Нужен файл модели в формате .gguf")
            return
        name = os.path.basename(path)
        known = self.llm_models.get(name)
        if known and os.path.abspath(known) != path:
            self.unload_llm()  # имя совпало, но файл другой — старую выгружаем
        self.llm_models[name] = path
        proj = os.path.normcase(os.path.abspath(self.BASE_DIR))
        if not os.path.normcase(path).startswith(proj + os.sep):
            self.external_llms[name] = path
        self._rebuild_llm_menu()
        disp = next((d for d, a in self.llm_display.items() if a == name), None)
        if disp:
            self.llm_combo.set(disp)
            self.on_llm_change(disp)
        self.update_status(f"Модель для анализа: {name} — загрузится при запуске анализа.")

    def _card_head(self, card, title, height=28, indent=20):
        """Шапка карточки: заливка-глянец во всю ширину, заголовок — с отступом слева.

        Заливка рисуется на собственном холсте, а не под надписью: подпись
        непрозрачна и съедала заливку, отчего та обрывалась, не доходя до границ.
        """
        cv = tk.Canvas(card, height=height, highlightthickness=0, bd=0,
                       bg=_mode_color(COLOR_CARD))
        cv.pack(fill="x")
        if getattr(self, "_card_title_items", None) is None:
            self._card_title_items = []
        self._card_title_items.append((cv, title, height, indent))
        cv.bind("<Configure>", lambda e: self._draw_card_head(cv, title, height, indent))
        self._draw_card_head(cv, title, height, indent)
        return cv

    def _add_side_edges(self, card, width=11):
        """Вертикальные «грани» карточки: полоска рамки + золотая кромка + градиент.

        Полоска рисуется по всей высоте карточки, но её низ жёстко привязан
        к нижней линии рамки: последняя строка красится цветом рамки, а всё,
        что оказалось НИЖЕ рамки из-за дробной раскладки (у карточек разная
        высота, округление даёт ±1 px), закрашивается цветом фона — перебег
        становится невидимым. Так срез замкнут и не «торчит» ни на пиксель.
        """
        try:
            base = _mode_color(COLOR_CARD)
            edge = _mode_color(COLOR_BORDER)
            bgc = _mode_color(COLOR_BG)
            dark = ctk.get_appearance_mode() == "Dark"
            outer = "#120d08" if dark else "#e0d2b4"   # тон у самого края — «срез страницы»
            hair = "#2f2419" if dark else "#cbb68d"    # золотая кромка
            paints = []
            canvases = []
            for side in ("left", "right"):
                cv = tk.Canvas(card, width=width, highlightthickness=0, bd=0, bg=base)
                # height=+1 даёт запас в одну строку ниже карточки; лишнее закрасим фоном
                if side == "left":
                    cv.place(x=0, y=1, relheight=1, height=1, width=width)
                else:
                    cv.place(relx=1, x=0, y=1, relheight=1, height=1, width=width, anchor="ne")

                def paint(_cv=cv, _side=side):
                    try:
                        h = _cv.winfo_height() or 500
                        # Строка нижней линии рамки карточки в координатах холста.
                        # Берём ГАБАРИТ реально нарисованной рамки (tag border_parts) на
                        # внутреннем холсте карточки — это единственный способ, который не
                        # зависит от округления высоты: у карточек с чётной/нечётной высотой
                        # рамка ложится то на последнюю, то на предпоследнюю строку.
                        t = None
                        try:
                            fcv = card._canvas
                            bb = fcv.bbox("inner_parts")      # фактическая заливка карточки
                            if bb:
                                # последняя залитая строка = строка нижней линии рамки
                                t = (fcv.winfo_rooty() + bb[3] - 1) - _cv.winfo_rooty()
                        except Exception:
                            t = None
                        if t is None:
                            try:
                                t = (card.winfo_rooty() + card.winfo_height() - 2) - _cv.winfo_rooty()
                            except Exception:
                                t = h - 2
                        t = max(1, min(t, h - 1))
                        _cv.delete("all")
                        for x in range(width):
                            if _side == "right":
                                d = (width - 1 - x) / max(1, width - 3)   # 0 — внешний край
                            else:
                                d = x / max(1, width - 3)
                            if d <= 0:
                                col = edge            # рамка карточки
                            elif d <= 1.0 / (width - 3):
                                col = hair            # золотая кромка
                            else:
                                col = _blend(outer, base, (d - 1.0 / (width - 3)) ** 0.7)
                            _cv.create_line(x, 0, x, t, fill=col)
                            _cv.create_line(x, t, x, t + 1, fill=edge)   # замыкаем срез
                        if t + 1 < h:
                            _cv.create_rectangle(0, t + 1, width + 1, h + 1,
                                                 fill=bgc, outline=bgc)  # перебег — в цвет фона
                    except Exception as e:
                        print(f"⚠️ грань {_side}: {e}")

                paints.append(paint)
                canvases.append(cv)
                cv.bind("<Configure>", lambda e, p=paint: p())
                paint()

            def repaint_all(event=None):
                for p in paints:
                    p()

            card.bind("<Configure>", repaint_all, add="+")
            card.after(120, repaint_all)   # после того как карточка набрала высоту
            card.after(400, repaint_all)   # контрольный проход после полной раскладки

            if os.environ.get("FAIR_DEBUG_EDGES"):
                def _dump():
                    try:
                        fcv = card._canvas
                        rec = {
                            "title": getattr(card, "_card_title", ""),
                            "card": [card.winfo_rootx(), card.winfo_rooty(),
                                     card.winfo_width(), card.winfo_height()],
                            "fcv": [fcv.winfo_rootx(), fcv.winfo_rooty(),
                                    fcv.winfo_width(), fcv.winfo_height()],
                            "bbox_border": list(fcv.bbox("border_parts") or ()),
                            "bbox_inner": list(fcv.bbox("inner_parts") or ()),
                            "strips": [[c.winfo_rootx(), c.winfo_rooty(),
                                        c.winfo_width(), c.winfo_height()] for c in canvases],
                        }
                        with open(os.path.join(tempfile.gettempdir(), "fair_edges_debug.jsonl"),
                                  "a", encoding="utf-8") as fh:
                            fh.write(json.dumps(rec) + "\n")
                    except Exception as e:
                        print("dump:", e)
                card.after(2000, _dump)
        except Exception as e:
            print(f"⚠️ грани карточки: {e}")

    def _draw_card_head(self, cv, title, height, indent):
        """Градиент сверху вниз + подпись; перерисовывается при смене языка и размера."""
        try:
            base = _mode_color(COLOR_CARD)
            top = "#3a2c1e" if ctk.get_appearance_mode() == "Dark" else "#fffdf6"
            cv.delete("all")
            w = cv.winfo_width() or 400
            for i in range(height):
                t = (i / max(1, height - 1)) ** 1.5
                cv.create_line(0, i, w, i, fill=_blend(top, base, t))
            cv.create_line(0, 0, w, 0, fill="#b08a3c", width=1)
            cv.create_text(indent, height // 2 + 1, text=_tr(title), anchor="w",
                           fill=_mode_color(COLOR_TEXT_SEC),
                           font=(FONT_FAMILY, 10, "bold"))
        except Exception as e:
            print(f"⚠️ шапка карточки: {e}")

    def _add_gloss(self, frame, height=30):
        """Мягкий вертикальный блик сверху панели — «глянец» в духе MusicBee.

        Вызывать сразу после создания фрейма, до наполнения контентом:
        блик ложится вниз по стопке и не перекрывает элементы.
        """
        try:
            base = frame.cget("fg_color")
            if isinstance(base, (tuple, list)):
                base = base[1] if ctk.get_appearance_mode() == "Dark" else base[0]
            if not isinstance(base, str) or not base.startswith("#") or len(base) != 7:
                return
            dark = ctk.get_appearance_mode() == "Dark"
            top = "#3a2c1e" if dark else "#fffdf6"
            canvas = tk.Canvas(frame, height=height, highlightthickness=0, bd=0)
            canvas.place(x=1, y=1, relwidth=1, width=-2)
            for i in range(height):
                t = (i / max(1, height - 1)) ** 1.5
                canvas.create_line(0, i, 4000, i, fill=_blend(top, base, t))
            # плотная кромка блика
            canvas.create_line(0, 0, 4000, 0, fill="#c9b78d", width=1)
        except Exception as e:
            print(f"⚠️ Глянец: {e}")

    # ---------------- свои уровни сжатия ----------------

    def preset_values(self):
        """Базовые уровни + свои + пункт создания нового."""
        values = list(self.PRESET_VALUES)
        for name in self.custom_presets:
            if name not in values:
                values.append(name)
        values.append("Новый…")
        return values

    def _refresh_preset_menu(self, select=None):
        if not hasattr(self, "preset_menu"):
            return
        values = self.preset_values()
        self.preset_menu.configure(values=values)
        target = select if select in values else (self._last_preset if self._last_preset in values
                                                  else self.PRESET_VALUES[2])
        self.preset_menu.set(target)
        self._last_preset = target

    def _preset_ratio(self, choice):
        if choice in self.custom_presets:
            try:
                return float(self.custom_presets[choice].get("ratio", 1.0))
            except Exception:
                return 1.0
        return self.PRESET_RATIOS.get(choice)

    def _next_preset_name(self):
        i = 1
        while f"Новый {i}" in self.custom_presets or f"Новый {i}" in self.PRESET_VALUES:
            i += 1
        return f"Новый {i}"

    def on_preset_select(self, choice):
        """Выбор в списке «Сжатие»."""
        if choice == "Новый…":
            self.preset_menu.set(self._last_preset)
            self.add_custom_preset()
            return
        self._last_preset = choice
        self._sync_len_segment(choice)
        if choice in self.custom_presets:
            self.instruction_entry.delete("1.0", "end")
            self.instruction_entry.insert("1.0", self.custom_presets[choice].get("prompt", ""))
            self.save_settings()
            return
        self.apply_preset(choice)

    def add_custom_preset(self):
        """Новый свой уровень: имя, доля и промпт (текущий текст поля — как основа)."""
        prompt = self.instruction_entry.get("1.0", "end-1c").strip()
        ratio = self._preset_ratio(self._last_preset) or 0.5
        PresetDialog(self, name=self._next_preset_name(), ratio=ratio, prompt=prompt,
                     on_save=self._save_custom_preset)

    def edit_selected_preset(self):
        """Кнопка «＋»: изменить свой уровень или создать новый."""
        cur = self.preset_menu.get()
        if cur in self.custom_presets:
            info = self.custom_presets[cur]
            prompt = self.instruction_entry.get("1.0", "end-1c").strip() or info.get("prompt", "")
            PresetDialog(self, name=cur, ratio=info.get("ratio", 0.5), prompt=prompt,
                         on_save=lambda n, r, p: self._save_custom_preset(n, r, p, old_name=cur),
                         on_delete=lambda: self._delete_custom_preset(cur))
        else:
            self.add_custom_preset()

    def _save_custom_preset(self, name, ratio, prompt, old_name=None):
        name = (name or "").strip()
        if not name or name == "Новый…":
            return
        if name in self.PRESET_VALUES:
            messagebox.showwarning("Внимание",
                                   f"«{name}» — встроенный уровень. Выберите другое название.")
            return
        if old_name and old_name != name:
            self.custom_presets.pop(old_name, None)
        self.custom_presets[name] = {"ratio": float(ratio), "prompt": prompt}
        self._refresh_preset_menu(select=name)
        self.instruction_entry.delete("1.0", "end")
        self.instruction_entry.insert("1.0", prompt)
        self.update_status(f"✅ Уровень сжатия «{name}» сохранён")
        self.save_settings()

    def _delete_custom_preset(self, name):
        if self.custom_presets.pop(name, None) is None:
            return
        self._refresh_preset_menu(select=self.PRESET_VALUES[2])
        self.apply_preset(self.PRESET_VALUES[2])
        self.update_status(f"🗑 Уровень «{name}» удалён")
        self.save_settings()

    def apply_preset(self, choice):
        """Промпты уровней сжатия: что именно сохранить и что выбросить.

        Стилевые требования (речь без списков, цифры словами, без англицизмов)
        живут в system-промпте, поэтому здесь — только задача по содержанию.
        """
        table = self.PRESET_PROMPTS_EN if UI_LANG == "en" else self.PRESET_PROMPTS_RU
        prompt = table.get(choice) or self.PRESET_PROMPTS_RU.get(choice, "")
        if not prompt and choice in self.custom_presets:
            prompt = self.custom_presets[choice].get("prompt", "")
        self._set_instruction(prompt)
        self.save_settings()

    def _set_instruction(self, text):
        """Заменить текст в поле промпта целиком."""
        try:
            self.instruction_entry.delete("1.0", "end")
            if text:
                self.instruction_entry.insert("1.0", text)
        except Exception as e:
            print(f"⚠️ Промпт: {e}")

    @staticmethod
    def _norm_prompt(text):
        return " ".join((text or "").split())

    def _translate_instruction(self):
        """Смена языка интерфейса переводит и сам промпт.

        Переводим только стандартные промпты уровней (сравнение по тексту, а не по
        названию): свой текст, набранный руками, не трогаем. Промпты прежней версии
        заменяем актуальным для выбранного уровня.
        """
        try:
            cur = self.instruction_entry.get("1.0", "end-1c")
        except Exception:
            return
        if not cur.strip():
            return
        norm = self._norm_prompt
        target = self.PRESET_PROMPTS_EN if UI_LANG == "en" else self.PRESET_PROMPTS_RU

        for table in (self.PRESET_PROMPTS_RU, self.PRESET_PROMPTS_EN):
            for key, text in table.items():
                if norm(cur) == norm(text):
                    new = target.get(key, "")
                    if new and norm(new) != norm(cur):
                        self._set_instruction(new)
                    return

        if any(marker in cur for marker in self.LEGACY_PROMPTS):
            self.apply_preset(self.preset_menu.get())
            return
        # свой промпт — оставляем как есть

    def _read_donate_flag(self):
        """Флаг «к оплате уже переходили» — читается до сборки интерфейса."""
        try:
            with open(self.SETTINGS_FILE, "r", encoding="utf-8") as f:
                return bool(json.load(f).get("donate_done"))
        except Exception:
            return False

    def _open_donate_page(self, event=None):
        """Страница донатов в браузере (клик по названию или кнопке)."""
        try:
            import webbrowser
            webbrowser.open(DONATE_URL)
            self.update_status("❤️ Открыта страница поддержки")
        except Exception as e:
            messagebox.showerror("Поддержка", str(e), parent=self)

    # ---------- «О приложении» и обновление по кнопке (08.12.26) ----------
    ABOUT_APPS = (
        ("plannertate", "PlannerTaTe",
         "Граф-планировщик: задачи, связи и напоминания на одном холсте. "
         "Версии для ПК и Android, синхронизация с телефоном.",
         "https://github.com/yaroslav-softcode/PlannerTaTe/releases",
         "https://plannertate.netlify.app/"),
        ("pastepen", "Paste Pen",
         "Рисование поверх любых окон: заметки от руки, фигуры, текст и картинки, "
         "скриншоты с удалением фона.",
         "https://github.com/yaroslav-softcode/paste-pen/releases",
         "https://pastepen-app.netlify.app/"),
    )

    def _open_url(self, url):
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception as e:
            messagebox.showerror(_tr("Ссылка"), str(e), parent=self)

    def _about_dialog(self):
        """Окно «О приложении»: автор, другие приложения со скриншотами и обновление по кнопке."""
        old = getattr(self, "_about_dlg", None)
        try:
            if old is not None and old.winfo_exists():
                old.lift(); old.focus_force(); return
        except Exception:
            pass
        dlg = ctk.CTkToplevel(self)
        self._about_dlg = dlg
        dlg.title(_tr("О приложении"))
        dlg.geometry("600x760")
        _center_on_parent(dlg)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()
        try:
            _apply_dialog_icon(dlg)
        except Exception:
            pass
        dlg.configure(fg_color=COLOR_BG)

        # шапка (не прокручивается)
        head = ctk.CTkFrame(dlg, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 6))
        try:
            from PIL import Image
            p = self._asset_path("rail_logo.png")
            if not os.path.isfile(p):
                p = self._asset_path("app.ico")
            im = Image.open(p).convert("RGBA")
            im.thumbnail((64, 64), Image.LANCZOS)
            self._about_logo_img = ctk.CTkImage(light_image=im, dark_image=im, size=(56, 56))
            ctk.CTkLabel(head, text="", image=self._about_logo_img).pack(side="left", padx=(0, 12))
        except Exception:
            pass
        titles = ctk.CTkFrame(head, fg_color="transparent")
        titles.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(titles, text="FAIR — Free AI Reader", font=FONT_HEADER,
                     text_color=COLOR_HEAD, anchor="w").pack(fill="x")
        ctk.CTkLabel(titles, text=_tr("Версия") + f" {APP_VERSION}", font=FONT_SMALL,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x")

        # низ (кнопки) — фиксирован
        btns = ctk.CTkFrame(dlg, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=(2, 12), side="bottom")
        ctk.CTkButton(btns, text=_tr("Закрыть"), height=30, corner_radius=3, width=110,
                      fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                      text_color=COLOR_TEXT_MAIN, command=dlg.destroy).pack(side="right")
        dlg.bind("<Escape>", lambda e: dlg.destroy())

        # прокручиваемое тело: описания, обновление, карточки приложений со скриншотами
        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent", width=540, height=560)
        body.pack(fill="both", expand=True, padx=10, pady=(0, 2))

        ctk.CTkLabel(body, text=_tr("Сокращает статьи, документы и книги с помощью ИИ "
                                    "и озвучивает их: Vox, Qwen и Piper. "
                                    "Клон голоса по образцу, эмоции, книга по голосам."),
                     font=FONT_SMALL, text_color=COLOR_TEXT_MAIN, justify="left",
                     anchor="w", wraplength=500).pack(fill="x", padx=8, pady=(0, 8))

        # --- обновление (как в PlannerTaTe: проверка и установка по кнопке) ---
        upd = ctk.CTkFrame(body, fg_color=COLOR_CARD, corner_radius=8, border_width=1,
                           border_color=COLOR_BORDER)
        upd.pack(fill="x", padx=4, pady=(0, 8))
        ctk.CTkLabel(upd, text=_tr("Обновления"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=12, pady=(8, 0))
        upd_lbl = ctk.CTkLabel(upd, text=_tr("Проверьте, есть ли новая версия на GitHub."),
                               font=FONT_SMALL, text_color=COLOR_TEXT_MAIN, anchor="w",
                               justify="left", wraplength=470)
        upd_lbl.pack(fill="x", padx=12)
        upd_row = ctk.CTkFrame(upd, fg_color="transparent")
        upd_row.pack(fill="x", padx=12, pady=(6, 8))
        upd_row2 = ctk.CTkFrame(upd, fg_color="transparent")   # появится только с кнопкой установки
        btn_chk = ctk.CTkButton(upd_row, text=_tr("Проверить обновления"), height=28,
                                corner_radius=3, width=170, fg_color="transparent",
                                border_width=1, border_color=COLOR_BORDER,
                                hover_color=COLOR_SELECT, text_color=COLOR_TEXT_MAIN)
        btn_chk.pack(side="left")
        ctk.CTkButton(upd_row, text="❤ " + _tr("Благодарить"), height=28, corner_radius=3,
                      width=150, fg_color="transparent", hover_color=COLOR_SELECT,
                      border_width=1, border_color=COLOR_BORDER,
                      text_color=COLOR_ACCENT,
                      command=self._open_donate_dialog).pack(side="left", padx=(8, 0))
        btn_inst = ctk.CTkButton(upd_row2, text=_tr("Установить и перезапустить"), height=28,
                                 corner_radius=3, width=210, fg_color=COLOR_BRAND,
                                 hover_color=COLOR_BRAND_HOVER, text_color=COLOR_ON_ACCENT)
        state = {"asset": None}

        def do_install():
            asset = state.get("asset")
            if not asset:
                return
            btn_inst.configure(state="disabled", text=_tr("Скачиваю обновление…"))
            upd_lbl.configure(text=_tr("Скачиваю обновление…"))

            def work():
                ok, msg = self._download_installer(
                    asset, lambda d, t: self._ui(lambda: upd_lbl.configure(
                        text=f"{_tr('Скачиваю обновление…')} {int(100 * d / t) if t else 0} %")))
                self._ui(lambda: upd_lbl.configure(text=msg))
                if ok:
                    self._ui(lambda: btn_inst.configure(text=_tr("Скачано, проверяю файл…")))
                    self._ui(lambda: self.update_status(_tr(
                        "Обновление готово — программа закроется и перезапустится.")))
                    self.after(1200, self._run_installer_and_exit)
                else:
                    self._ui(lambda: btn_inst.configure(state="normal",
                                                        text=_tr("Установить и перезапустить")))
            threading.Thread(target=work, daemon=True).start()

        def do_check():
            btn_chk.configure(state="disabled", text=_tr("Проверяю…"))
            upd_lbl.configure(text=_tr("Смотрю GitHub…"))
            btn_inst.pack_forget()
            upd_row2.pack_forget()

            def work():
                ver, url, size, sha = self._update_asset_info()

                def apply():
                    btn_chk.configure(state="normal", text=_tr("Проверить обновления"))
                    if ver and self._version_tuple(ver) > self._version_tuple(APP_VERSION):
                        if url:
                            state["asset"] = {"version": ver, "url": url, "size": size, "sha256": sha}
                            upd_lbl.configure(text="🎉 " + _tr("Доступна версия") + f" {ver}")
                            upd_row2.pack(fill="x", padx=12, pady=(0, 8))
                            btn_inst.pack(side="left")
                        else:
                            upd_lbl.configure(text="🎉 " + _tr("Доступна версия") + f" {ver} · "
                                              + _tr("В релизе нет установщика — открою страницу загрузки."))
                            self._open_url(f"https://github.com/{self.UPDATE_REPO}/releases")
                    elif ver:
                        upd_lbl.configure(text="✅ " + _tr("Установлена актуальная версия."))
                    else:
                        upd_lbl.configure(text="⚠ " + _tr("Нет связи с GitHub"))
                self._ui(apply)
            threading.Thread(target=work, daemon=True).start()

        btn_chk.configure(command=do_check)
        btn_inst.configure(command=do_install)

        # --- автор ---
        card = ctk.CTkFrame(body, fg_color=COLOR_CARD, corner_radius=8, border_width=1,
                            border_color=COLOR_BORDER)
        card.pack(fill="x", padx=4, pady=(0, 8))
        ctk.CTkLabel(card, text=_tr("Автор приложения"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=12, pady=(8, 0))
        ctk.CTkLabel(card, text=_tr("Ярослав Хмелёв"), font=FONT_SUBHEADER,
                     text_color=COLOR_HEAD, anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(card, text=_tr("Независимый разработчик PlannerTaTe, FAIR и Paste Pen."),
                     font=FONT_SMALL, text_color=COLOR_TEXT_MAIN, anchor="w", justify="left",
                     wraplength=470).pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(body, text=_tr("Другие приложения автора"), font=FONT_TINY,
                     text_color=COLOR_TEXT_SEC, anchor="w").pack(fill="x", padx=12, pady=(2, 4))
        for key, name, desc, repo, site in self.ABOUT_APPS:
            c = ctk.CTkFrame(body, fg_color=COLOR_CARD, corner_radius=8, border_width=1,
                             border_color=COLOR_BORDER)
            c.pack(fill="x", padx=4, pady=(0, 8))
            ctk.CTkLabel(c, text=name, font=FONT_SUBHEADER, text_color=COLOR_HEAD,
                         anchor="w").pack(fill="x", padx=12, pady=(6, 4))
            try:
                from PIL import Image
                ip = self._asset_path(os.path.join("about", f"{key}.png"))
                if os.path.isfile(ip):
                    shot = Image.open(ip).convert("RGBA")
                    img = ctk.CTkImage(light_image=shot, dark_image=shot,
                                       size=(shot.width, shot.height))
                    cache = getattr(self, "_about_shots", None) or {}
                    cache[key] = img
                    self._about_shots = cache
                    ctk.CTkLabel(c, text="", image=img).pack(pady=(0, 6))
            except Exception as e:
                print(f"⚠️ о приложении: скриншот {key}: {e}")
            ctk.CTkLabel(c, text=_tr(desc), font=FONT_SMALL, text_color=COLOR_TEXT_MAIN,
                         anchor="w", justify="left", wraplength=470).pack(fill="x", padx=12)
            row = ctk.CTkFrame(c, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=(4, 8))
            ctk.CTkButton(row, text=_tr("Скачать"), height=26, corner_radius=3, width=110,
                          fg_color=COLOR_FILL_SOFT, hover_color=COLOR_BORDER,
                          text_color=COLOR_TEXT_MAIN,
                          command=lambda u=repo: self._open_url(u)).pack(side="left")
            ctk.CTkButton(row, text=_tr("Сайт"), height=26, corner_radius=3, width=90,
                          fg_color="transparent", hover_color=COLOR_SELECT, border_width=1,
                          border_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN,
                          command=lambda u=site: self._open_url(u)).pack(side="left", padx=(8, 0))

        # подгоняем окно под содержимое (скриншоты + прокрутка), но не выше экрана
        try:
            dlg.update_idletasks()
            w = min(720, max(600, dlg.winfo_reqwidth() + 6))
            h = min(int(self.winfo_screenheight() * 0.86), max(740, dlg.winfo_reqheight() + 6))
            dlg.geometry(f"{w}x{h}")
            _center_on_parent(dlg)
        except Exception:
            pass

    def _update_asset_info(self):
        """(версия, url установщика, размер, sha256) последнего релиза GitHub."""
        import re as _re
        base = f"https://api.github.com/repos/{self.UPDATE_REPO}/releases/latest"
        try:
            r = requests.get(base, timeout=15, headers={"Accept": "application/vnd.github+json",
                                                        "User-Agent": "FAIR-updater"})
            if r.status_code != 200:
                web = self._gh_tag_via_web()      # API-лимит (403): версия со страницы релизов
                return (web[0], None, 0, "") if web else (None, None, 0, "")
            d = r.json()
            ver = str(d.get("tag_name") or "").lstrip("vV")
            for a in d.get("assets") or []:
                name = str(a.get("name") or "")
                url = str(a.get("browser_download_url") or "")
                if not name.lower().endswith(".exe") or "setup" not in name.lower():
                    continue
                if not url.startswith(f"https://github.com/{self.UPDATE_REPO}/releases/download/"):
                    continue
                digest = str(a.get("digest") or "")
                m = _re.fullmatch(r"sha256:([0-9a-fA-F]{64})", digest)
                return (ver, url, int(a.get("size") or 0), m.group(1).lower() if m else "")
            return (ver, None, 0, "")
        except Exception:
            return (None, None, 0, "")

    def _download_installer(self, asset, on_bytes):
        """Скачать и проверить установщик. (ok, текст для окна)."""
        import hashlib, tempfile
        url = asset["url"]
        path = os.path.join(tempfile.gettempdir(), os.path.basename(url.split("?")[0]))
        try:
            self._fetch_file(url, path, on_bytes)
        except Exception as e:
            return False, _tr("Не удалось скачать обновление: ") + str(e)[:120]
        try:
            size = os.path.getsize(path)
            if asset.get("size") and size != asset["size"]:
                return False, _tr("Файл обновления не прошёл проверку — скачайте заново.")
            if asset.get("sha256"):
                h = hashlib.sha256()
                with open(path, "rb") as f:
                    for chunk in iter(lambda: f.read(1 << 20), b""):
                        h.update(chunk)
                if h.hexdigest().lower() != asset["sha256"]:
                    os.remove(path)
                    return False, _tr("Файл обновления не прошёл проверку — скачайте заново.")
        except Exception as e:
            return False, str(e)[:120]
        self._pending_installer = path
        return True, _tr("Обновление готово — программа закроется и перезапустится.")

    def _run_installer_and_exit(self):
        """Запустить установщик Inno тихо и закрыть приложение."""
        import subprocess
        path = getattr(self, "_pending_installer", None)
        if not path or not os.path.isfile(path):
            return
        try:
            subprocess.Popen([path, "/SILENT", "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS"],
                             close_fds=True)
        except Exception as e:
            messagebox.showerror("FAIR", f"Не удалось запустить установщик: {e}")
            return
        self.destroy()

    def _startup_update_check(self):
        """Через 5 секунд после старта — тихая проверка GitHub (без установки)."""
        def work():
            latest, _url, err = self._latest_release()
            if err or not latest:
                return
            try:
                if self._version_tuple(latest) > self._version_tuple(APP_VERSION):
                    self._ui(lambda: self._show_update_banner(latest))
            except Exception:
                pass
        threading.Thread(target=work, daemon=True).start()

    def _show_update_banner(self, version):
        if getattr(self, "upd_muted", "") == version:
            return
        if getattr(self, "_upd_banner", None) is not None:
            return
        bar = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=8, border_width=1,
                           border_color=COLOR_BORDER)
        bar.place(relx=0.5, y=8, anchor="n")
        lbl = ctk.CTkLabel(bar, text=f"🎉 {_tr('Доступна версия')} {version} "
                                     f"{_tr('· нажмите, чтобы обновить')}",
                           font=FONT_SMALL, text_color=COLOR_TEXT_MAIN)
        lbl.pack(side="left", padx=(12, 6), pady=6)
        ctk.CTkButton(bar, text="×", width=22, height=22, corner_radius=4,
                      fg_color="transparent", hover_color=COLOR_SELECT,
                      text_color=COLOR_TEXT_SEC,
                      command=lambda: self._mute_update_banner(version)).pack(side="right", padx=(0, 6))
        for w in (bar, lbl):
            w.bind("<Button-1>", lambda e: self._about_dialog(), add="+")
        self._upd_banner = bar
        self.update_status(f"🎉 {_tr('Доступна версия')} {version}")

    def _mute_update_banner(self, version):
        self.upd_muted = version
        try:
            self._upd_banner.destroy()
        except Exception:
            pass
        self._upd_banner = None
        self.save_settings()

    def _open_donate_dialog(self):
        DonateDialog(self, self._donate_paid)

    def _donate_paid(self):
        """После «Оплатить» кнопка благодарности больше не показывается."""
        self.donate_done = True
        if self.donate_btn is not None:
            try:
                self.donate_btn.destroy()
            except Exception:
                pass
            self.donate_btn = None
        self.save_settings()
        self._open_donate_page()

    def update_status(self, text):
        text = _tr(str(text))
        if len(text) > 110:
            text = text[:107] + "…"
        try:
            self.status_label_main.configure(text=text, text_color=COLOR_TEXT_SEC)
        except Exception:
            pass
        # цвет подложки: успех — зелёный, предупреждение — терракота, работа — нейтраль
        try:
            if text.startswith("✅"):
                col = COLOR_GREEN_SOFT
            elif text.startswith("⚠"):
                col = COLOR_ACCENT_SOFT
            else:
                col = COLOR_CARD
            self.status_pill.configure(fg_color=col)
        except Exception:
            pass

    def unload_llm(self):
        if self.llm_model is not None:
            try:
                del self.llm_model
            except Exception:
                pass
            self.llm_model = None
            self.llm_model_path = None
            self.llm_model_ctx = None
            gc.collect()

    # ================= ЛОГИКА =================

    def fetch_and_clean_text(self, url):
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        return re.sub(r'\s+', ' ', soup.get_text()).strip()

    # ================= СЕРВЕР МОДЕЛИ (llama.cpp CUDA, OpenAI-совместимый API) =================

    def summarize_via_server(self, system_rules, user_content, url, expected_chars=None):
        headers = {"Content-Type": "application/json"}
        payload = {
            "messages": [
                {"role": "system", "content": system_rules},
                {"role": "user", "content": user_content}
            ],
            "temperature": 0.35,
            "stream": True,
            # Gemma 4 и другие reasoning-модели по умолчанию «думают» вслух: весь ответ
            # уходит в reasoning_content, а content приходит пустым или обрезанным.
            # Шаблон чата понимает этот флаг; обычные модели его просто игнорируют.
            "chat_template_kwargs": {"enable_thinking": False}
        }

        self._gen_truncated = False   # предохранитель: поймать обрыв по лимиту контекста
        full_text = ""
        tokens_generated = 0
        t_start = time.time()

        try:
            response = requests.post(url, json=payload, headers=headers, stream=True, timeout=60)
            response.raise_for_status()

            for line in response.iter_lines():
                if self.cancel_event.is_set():
                    break
                if line:
                    line_str = line.decode('utf-8')

                    # Более надежное удаление префикса 'data:' (с пробелом или без)
                    if line_str.startswith('data:'):
                        line_str = line_str[5:].strip()

                    if line_str == '[DONE]' or not line_str:
                        continue

                    try:
                        chunk = json.loads(line_str)
                        if chunk.get("choices"):
                            piece = chunk["choices"][0].get("delta", {}).get("content", "")
                            if piece:
                                full_text += piece
                                tokens_generated += 1
                                # Прогресс по реальному объёму текста, а не по числу
                                # кусков: иначе 95% набегает в начале генерации.
                                # При анализе по чанкам — прогресс внутри окна части.
                                pct = self._scale_window(self._progress_pct(
                                    len(full_text), expected_chars, tokens_generated))
                                # 95% — потолок шкалы: на длинном хвосте показываем «Завершение»,
                                # чтобы это не выглядело зависанием
                                lb = "Завершение (видеокарта)" if pct >= 95 else "Анализ (видеокарта)"
                                self.after(0, lambda p=pct, lb=lb: self.set_progress(p, lb))
                            if chunk["choices"][0].get("finish_reason") == "length":
                                # сервер оборвал генерацию: текст и ответ не влезли в контекст
                                self._gen_truncated = True
                    except json.JSONDecodeError:
                        print(f"⚠️ Ошибка парсинга строки сервера: {line_str}")
                        continue

        except requests.exceptions.ConnectionError:
            raise Exception("Не удалось подключиться к серверу модели (CUDA). Проверьте, что он запущен.")
        except Exception as e:
            raise Exception(f"Ошибка сервера модели: {e}")

        elapsed = time.time() - t_start
        self._gen_stats = {"tokens": tokens_generated, "elapsed": elapsed,
                           "tps": tokens_generated / elapsed if elapsed > 0 else 0}

        if not full_text.strip() and not self.cancel_event.is_set():
            # Раньше здесь молча возвращался пустой текст: при включённых «размышлениях»
            # модель тратила на них весь лимит токенов, а content приходил пустым.
            raise Exception("Модель не вернула текст — попробуйте запустить анализ ещё раз.")

        return full_text.strip()

    # Слова, которыми инструкция просит перевести текст. Если они есть, язык результата
    # задаёт инструкция, а не правило «пиши по-русски».
    TRANSLATE_MARKERS = ("перевед", "перевод", "перевест", "переведи", "translate", "translation")

    # названия языков в промпте и в правилах
    LANG_NAMES = {"ru": "русском", "en": "английском", "de": "немецком",
                  "fr": "французском", "es": "испанском", "it": "итальянском"}
    LANG_MARKERS = {
        "ru": ("по-русски", "на русском", "русск", "russian"),
        "en": ("по-английски", "на английском", "английск", "english"),
        "de": ("по-немецки", "на немецком", "немецк", "german", "deutsch"),
        "fr": ("по-французски", "на французском", "французск", "french", "français"),
        "es": ("по-испански", "на испанском", "испанск", "spanish", "español"),
        "it": ("по-итальянски", "на итальянском", "итальянск", "italian", "italiano"),
    }

    @staticmethod
    def _detect_text_lang(text):
        """Язык исходного текста по алфавиту и частым словам (ru/en/de/fr/es/it)."""
        sample = (text or "")[:3000].lower().replace("ё", "е")
        cyr = sum(1 for ch in sample if "а" <= ch <= "я")
        lat = sum(1 for ch in sample if "a" <= ch <= "z")
        if cyr > 3 and cyr >= lat * 0.5:
            return "ru"
        if lat < 5:
            return ""
        words = set(re.findall(r"[a-z']+", sample))
        hints = {
            "en": ("the", "and", "of", "to", "in", "is", "that", "for", "with", "was"),
            "de": ("der", "die", "und", "ist", "den", "von", "mit", "nicht", "auf", "das"),
            "fr": ("les", "des", "une", "est", "pour", "dans", "avec", "pas", "sur", "qui"),
            "es": ("los", "las", "una", "para", "con", "por", "del", "que", "como", "más"),
            "it": ("gli", "della", "sono", "per", "con", "non", "che", "una", "del", "come"),
        }
        scores = {code: sum(w in words for w in ws) for code, ws in hints.items()}
        best = max(scores, key=scores.get)
        return best if scores[best] >= 2 else ""

    def _lang_in_instruction(self, instruction):
        low = (instruction or "").lower().replace("ё", "е")
        for code, keys in self.LANG_MARKERS.items():
            if any(k in low for k in keys):
                return code
        return ""

    def _system_rules(self, instruction, source_text=""):
        """Системные правила для модели. Язык ответа определяет инструкция, а не правило.

        Раньше здесь жёстко стояло «отвечай на русском, английские слова заменяй русскими»:
        просьба «переведи на английский» проигрывала этому правилу, а английский текст
        при просьбе «сократи» пересказывался по-русски. Поэтому язык берём из инструкции,
        а если она его не называет — определяем по самому исходному тексту и называем явно
        (малая модель слушает «пиши по-английски», но игнорирует «на языке исходного текста»).
        """
        low = (instruction or "").lower().replace("ё", "е")
        if any(marker in low for marker in self.TRANSLATE_MARKERS):
            language_rule = ("Язык результата задаёт ИНСТРУКЦИЯ: переведи на требуемый ею язык и верни "
                             "только перевод — без исходного текста, пояснений, вариантов и комментариев. "
                             "Не оставляй в ответе слов языка оригинала, кроме имён собственных. ")
        else:
            code = self._lang_in_instruction(instruction) or self._detect_text_lang(source_text)
            if code in self.LANG_NAMES:
                language_rule = (f"Язык ответа — {self.LANG_NAMES[code]}: текст написан на этом языке, "
                                 f"поэтому и результат должен быть на нём. Не переводи текст на другой "
                                 f"язык и не меняй язык, если инструкция прямо не просит перевода. ")
            else:
                language_rule = ("Язык ответа — язык исходного текста. Не переводи текст, не меняй "
                                 "язык и не пересказывай его по-русски, если инструкция прямо не просит "
                                 "перевода. ")
        if getattr(self, "_verbatim_mode", False):
            # «Без изменений»: модель только размечает эмоции, текст не трогает
            style_rule = (
                "Сохраняй текст дословно: те же формулировки, порядок, абзацы, цифры и имена, "
                "что в исходнике; не сокращай, не пересказывай и не переоформляй. Единственная "
                "допустимая правка — маркеры эмоций вида (имя_эмоции) перед фразами, если они "
                "запрошены в инструкции; других скобок быть не должно. Если разметка эмоциями "
                "не запрошена — верни текст без единой правки. ")
        else:
            style_rule = (
                "Все цифры, даты и проценты пиши словами; пиши связной речью, "
                "без списков, маркеров, ссылок" + (
                    ", кроме скобок с названием эмоции" if getattr(self, "_emo_markers_on", False)
                    else " и скобок") + ". ")
        return ("Ты профессиональный редактор, готовящий текст для озвучки диктором. "
                "Отвечай ТОЛЬКО готовым текстом, без вступлений и пояснений. "
                + language_rule + style_rule +
                "Используй только факты из исходного текста — ничего не додумывай и не добавляй. "
                "Если задан диапазон объёма — соблюдай его строго: не больше верхней "
                "границы и не меньше нижней.")

    def _check_context_space(self, text, n_ctx, port):
        """Предохранитель перед анализом (09.11.26): сверяет фактический контекст
        GPU-сервера с выбранным и грубо оценивает, хватит ли места тексту и ответу
        (в дословном режиме ответ модели почти равен входному тексту). Один запрос
        к /props; при нехватке — предупреждение, сам анализ не прерывается.
        """
        fact = None
        try:
            pr = requests.get(f"http://127.0.0.1:{port}/props", timeout=3)
            if pr.ok:
                fact = int(pr.json().get("default_generation_settings", {})
                           .get("n_ctx") or 0) or None
        except Exception:
            pass
        eff = fact or n_ctx
        if fact and fact < int(n_ctx * 0.99):
            self.after(0, lambda a=fact, b=int(n_ctx): self.update_status(
                f"⚠️ Сервер дал контекст {a:,} вместо {b:,}".replace(",", " ")))
        try:
            per_char = 3.0 if self._detect_text_lang(text) == "ru" else 3.5
            tok_est = int(len(text) / per_char) + 1200
            need = int(tok_est * 2.2) + 400     # текст + дословный ответ с маркерами
        except Exception:
            return
        if need > eff:
            n_parts = max(2, -(-need // max(1, eff)))
            if UI_LANG == "en":
                msg = (f"Looks like there is little room: the text with its answer needs about "
                       f"{need:,} tokens, but the model has {eff:,}. Part of the text may be cut "
                       f"off. Increase the model context or enable “Split into chunks” and set "
                       f"at least {n_parts}.")
            else:
                need_s = f"{need:,}".replace(",", " ")
                eff_s = f"{eff:,}".replace(",", " ")
                msg = (f"Похоже, места мало: тексту с ответом нужно примерно {need_s} токенов, "
                       f"а у модели {eff_s}. Часть текста может обрезаться. Увеличьте контекст "
                       f"модели или включите «Разбить на чанки» и поставьте не меньше {n_parts}.")
            print(f"⚠️ {msg}")
            self.after(0, lambda m=msg: messagebox.showwarning("Мало контекста", m))

    @staticmethod
    def _progress_pct(produced, expected_chars=None, chunks=0):
        """Прогресс анализа: 15% — старт, 95% — предел до финального «Готово».

        Считается по объёму готового текста относительно ожидаемого (лимит пресета
        или длина исходника), а не по числу пришедших кусков: иначе 95% набегало
        в начале генерации и последние 5% тянулись половину времени.
        """
        if expected_chars:
            share = produced / max(1, int(expected_chars))
        else:
            share = chunks / 480.0
        return 15 + min(80, int(80 * share))

    def summarize_text(self, raw_text, instruction, server_url=None, expected_chars=None):
        if not self.llm_model and not server_url:
            raise Exception("Модель ИИ не загружена.")
        system_rules = self._system_rules(instruction, raw_text)
        user_content = f"ИНСТРУКЦИЯ: {instruction}\nТЕКСТ: {raw_text}"

        # --- Модель на видеокарте: локальный CUDA-сервер llama.cpp ---
        if server_url:
            print(f"📡 Запрос к GPU-серверу: {server_url}")
            server_text = self.summarize_via_server(system_rules, user_content, server_url,
                                                    expected_chars=expected_chars)
            return self.clean_summary(server_text)

        self._gen_truncated = False   # предохранитель: поймать обрыв по лимиту контекста
        full_text = ""
        tokens_generated = 0
        t_start = time.time()

        def feed(piece):
            nonlocal full_text, tokens_generated
            if piece:
                full_text += piece
                tokens_generated += 1
                # Прогресс по объёму готового текста: 95% больше не набегает в начале.
                # При анализе по чанкам — прогресс внутри окна части.
                pct = self._scale_window(self._progress_pct(len(full_text), expected_chars,
                                                            tokens_generated))
                lb = "Завершение" if pct >= 95 else "Анализ"
                self.after(0, lambda p=pct, lb=lb: self.set_progress(p, lb))

        stop_tokens = ["<|eot_id|>", "<|im_end|>", "</s>"]

        try:
            stream = self.llm_model.create_chat_completion(
                messages=[{"role": "system", "content": system_rules},
                          {"role": "user", "content": user_content}],
                max_tokens=4096,
                stop=stop_tokens,
                temperature=0.35,
                stream=True)
            for chunk in stream:
                if self.cancel_event.is_set():
                    break
                try:
                    piece = (chunk["choices"][0].get("delta", {}) or {}).get("content") \
                            or chunk["choices"][0].get("text", "")
                except Exception:
                    piece = ""
                try:
                    if chunk["choices"][0].get("finish_reason") == "length":
                        self._gen_truncated = True
                except Exception:
                    pass
                feed(piece)
        except Exception as e:
            print(f"⚠️ Chat-шаблон недоступен ({e}) — запасной прямой промпт")
            full_text, tokens_generated = "", 0
            prompt = (f"<|start_header_id|>system<|end_header_id|>\n{system_rules}\n<|eot_id|>"
                      f"<|start_header_id|>user<|end_header_id|>\n{user_content}\n<|eot_id|>"
                      f"<|start_header_id|>assistant<|end_header_id|>\n")
            for chunk in self.llm_model(prompt, max_tokens=4096, stop=["<|eot_id|>"],
                                        echo=False, stream=True):
                if self.cancel_event.is_set():
                    break
                feed(chunk['choices'][0].get('text', ''))

        elapsed = time.time() - t_start
        if tokens_generated == 0 and full_text:
            tokens_generated = max(1, int(len(full_text) / 1.5))
        self._gen_stats = {"tokens": tokens_generated, "elapsed": elapsed,
                           "tps": tokens_generated / elapsed if elapsed > 0 else 0}
        result = self.clean_summary(full_text.strip())
        if not result and not self.cancel_event.is_set():
            raise Exception("Модель не вернула текст — попробуйте запустить анализ ещё раз.")
        return result

    def _fit_to_limit(self, summary, target, server_url=None, max_passes=3):
        """Если модель не уложилась в лимит — дожимаем повторным проходом."""
        for attempt in range(max_passes):
            if len(summary) <= target * 1.15:
                break
            need = int(target * 0.9)
            prev = dict(getattr(self, "_gen_stats", {}) or {})
            print(f"🔁 Добивка объёма ({attempt + 1}): {len(summary)} → цель {need} знаков")
            try:
                shorter = self.summarize_text(
                    summary,
                    f"Это жёсткое требование: весь ответ не длиннее {need} знаков "
                    f"(сейчас {len(summary)} знаков). Отбрось детали и примеры, оставь только "
                    f"главную мысль и ключевые факты. Верни только готовый текст, без пояснений "
                    f"и вступлений.",
                    server_url=server_url, expected_chars=need)
            except Exception as e:
                print(f"⚠️ Добивка не удалась: {e}")
                break
            if not shorter or len(shorter) >= len(summary):
                break
            summary = shorter
            # суммируем токены и время обоих проходов
            cur = dict(getattr(self, "_gen_stats", {}) or {})
            tokens = prev.get("tokens", 0) + cur.get("tokens", 0)
            elapsed = prev.get("elapsed", 0) + cur.get("elapsed", 0)
            self._gen_stats = {"tokens": tokens, "elapsed": elapsed,
                               "tps": tokens / elapsed if elapsed else 0}
        return summary

    def clean_summary(self, text):
        junk_starts = ["Вот сокращенный вариант", "Вот краткое содержание", "Вот выжимка", "Вам нужно", "Конечно",
                       "Хорошо",
                       # английские вступления того же рода (перевод и EN-интерфейс)
                       "Here is", "Here's", "Here’s", "Sure", "Certainly", "Of course",
                       "Translation", "Translated"]
        lines = text.split("\n")
        while lines:
            first = lines[0].strip()
            if not first:
                lines.pop(0)
                continue
            if any(first.startswith(j) for j in junk_starts) or first.endswith(":"):
                lines.pop(0)
                continue
            break
        return "\n".join(lines).strip()

    def split_text_chunks(self, text, limit=1450):
        """Режем текст на фразы. Никогда не рвём слово: граница — точка, запятая, пробел."""
        text = (text or "").strip()
        if not text:
            return []
        if len(text) <= limit:
            return [text]

        def cut_point(s, lim):
            """Лучшая позиция разреза в пределах lim: конец предложения → запятая → пробел."""
            window = s[:lim]
            for pat in (r'(?<=[.!?…])\s', r'(?<=[,;:])\s', r'(?<=[—–-])\s', r'\s'):
                best = 0
                for m in re.finditer(pat, window):
                    best = m.start() + 1          # режем после знака/пробела
                if best > lim * 0.35:
                    return best
            return -1

        chunks, cur = [], ""
        for piece in re.split(r'(?<=[.!?…])\s+', text):
            piece = piece.strip()
            while piece:
                room = limit - (len(cur) + 1 if cur else 0)
                if len(piece) <= room:
                    cur = (cur + " " + piece).strip() if cur else piece
                    piece = ""
                    break
                if cur:
                    chunks.append(cur)
                    cur = ""
                    continue
                cut = cut_point(piece, limit)
                if cut <= 0:                      # нет ни пробела, ни знака — режем по лимиту
                    cut = limit
                chunks.append(piece[:cut].strip())
                piece = piece[cut:].strip()
            if cur and len(cur) >= limit * 0.6:
                chunks.append(cur)
                cur = ""
        if cur:
            chunks.append(cur)
        return [c for c in chunks if c.strip()]

    # ---- чанки (09.11.26): разбивка текста на части для анализа ----

    def _chunks_settings(self):
        """Состояние тумблера «Чанки» и выбранное число частей.
        10.11.26 (просьба Ярослава): верхней границы нет — 28, 30, 100… сколько
        набрал в поле, столько и частей; нижняя — 1 (ноль означал бы «не считать»)."""
        try:
            on = bool(self.chunk_var.get())
        except Exception:
            on = False
        try:
            n = int(self.chunk_count_var.get() or "4")
        except Exception:
            n = 4
        return on, max(1, n)

    def _chapters_setting(self):
        """Галочка «по главам» в карточке «МОДЕЛЬ ИИ»."""
        try:
            return bool(self.chapters_var.get())
        except Exception:
            return False

    def _chapters_count_now(self):
        """Сколько глав в тексте, который сейчас лежит в поле: столько будет чанков
        при включённой галочке «по главам». None — глав не нашли (или текст пуст)."""
        try:
            raw = self.result_box.get("1.0", "end-1c")
        except Exception:
            return None
        if not (raw or "").strip():
            return None
        try:
            parts = self._split_by_chapters(raw)
        except Exception:
            return None
        if not parts:
            return None
        try:
            parts = [p for p in parts
                     if re.sub(r"\s+", " ", self._unmark_chapters(p)).strip()]
        except Exception:
            pass
        return len(parts) or None

    def _refresh_chapters_count(self):
        """Просьба Ярослава 13.11.26: при «по главам» поле числа чанков само
        показывает количество глав — сразу видно, на сколько частей пойдёт разбор.
        Поле остаётся нередактируемым: число берётся из текста."""
        try:
            if not (self.chunk_var.get() and self.chapters_var.get()):
                return
            if not self.result_box.get("1.0", "end-1c").strip():
                return            # поле пустое — оставляем сохранённое число
        except Exception:
            return
        n = self._chapters_count_now()
        try:
            self.chunk_count_var.set(str(n) if n else "—")
        except Exception:
            pass

    # ---- главы текста (10.11.26, просьба Ярослава): чанки по главам ----
    def _chap_res(self):
        """Regex-набор для глав (компилируем один раз)."""
        cache = getattr(self, "_chap_re_cache", None)
        if not cache:
            cache = self._chap_re_cache = (
                # метка главы: отдельная строка [[Заголовок]] — её ставит импорт fb2/epub
                re.compile(r"^[ \t]*\[\[(.{1,90}?)\]\][ \t]*$", re.M),
                # заголовок со словом «глава/часть/том/…», «Chapter 12»
                re.compile(r"^(?:глав[аыие]?|главе|chapter|части[ya]?|часть|том|"
                           r"книг[аи]|part|section|canto|песн[яи])\b", re.I),
                # «12. Весна» / «12) Весна»
                re.compile(r"^\d{1,3}\s*[.)\-–—]\s*\S"),
                # римские: «XII» / «XII.»
                re.compile(r"^[IVXLCDM]{1,5}[.)]?$"),
            )
        return cache

    def _unmark_chapters(self, text):
        """Снять служебные метки глав [[…]]. Название главы остаётся в тексте
        только один раз: FB2 кладёт заголовок и в метку, и в начало главы, поэтому
        если следом он уже есть — метку убираем целиком, иначе заголовок
        звучал бы дважды (просьба Ярослава 10.11.26)."""
        def norm(s):
            return re.sub(r"[\s\.:;,!?—–\-]+", " ", s or "").strip().lower()

        def rep(m):
            title = m.group(1).strip()
            if norm(m.string[m.end():]).startswith(norm(title)[:60]):
                return ""           # название уже стоит следом в тексте главы
            return title

        return re.sub(r"\[\[(.{1,120}?)\]\]", rep, text or "")

    def _chapter_head_line(self, line, prev_blank, next_blank):
        """Похожа ли строка на заголовок главы (для текста, вставленного вручную,
        где меток импорта нет). Короткая строка с отбивкой сверху и снизу плюс
        ключевой признак — это он."""
        s = line.strip()
        if not (2 <= len(s) <= 90):
            return False
        mark, word, num, roman = self._chap_res()
        if word.match(s):
            return True
        if roman.match(s):
            return prev_blank and next_blank
        if num.match(s):                      # «3. Весна» — просим отбивку с двух сторон
            return prev_blank and next_blank
        if (prev_blank and next_blank and len(s) <= 60
                and s.upper() == s and sum(c.isalpha() for c in s) >= 3):
            return True                       # ЗАГЛАВАМИ — обычно название главы
        return False

    def _split_by_chapters(self, raw):
        """Разбить текст по главам.

        Сначала ищем метки импорта [[Заголовок]] (fb2/epub — они встают при
        выборе главы в окне импорта и при вставке книги целиком). Если меток нет,
        распознаём заголовки глав в самом тексте. Возвращает список частей
        (метка снята, но заголовок остался строкой — структура видна модели)
        или [] — глав не нашли, тогда разбор идёт по числу чанков.
        """
        raw = (raw or "").replace("\r\n", "\n").replace("\r", "\n")
        lines = raw.split("\n")
        mark = self._chap_res()[0]
        cuts = [i for i, ln in enumerate(lines) if mark.match(ln)]
        if not cuts:
            cuts = []
            for i, ln in enumerate(lines):
                if not ln.strip():
                    continue
                prev_blank = (i == 0) or not lines[i - 1].strip()
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                if self._chapter_head_line(ln, prev_blank, not nxt.strip()):
                    cuts.append(i)
        if not cuts:
            return []
        if len(cuts) > 400:                   # защита от ложных срабатываний
            return None                       # None = «глав слишком много»
        parts = []
        pre = "\n".join(lines[:cuts[0]]).strip()
        if pre:
            parts.append(pre)                 # то, что до первой главы (посвящение и т.п.)
        for k, i in enumerate(cuts):
            j = cuts[k + 1] if k + 1 < len(cuts) else len(lines)
            block = "\n".join(lines[i:j]).strip()
            first, sep, rest = block.partition("\n")
            m = mark.match(first)
            if m:
                head = m.group(1).strip()     # метку снимаем, заголовок оставляем
                block = f"{head}\n\n{rest.strip()}" if rest.strip() else head
            if block:
                parts.append(block)
        return [p for p in parts if p.strip()]

    def _split_for_chunks(self, text, n, hard_limit=None):
        """Режем текст на части для анализа. Границы — только по концам предложений.

        Предложение с маркером эмоции — (эмоция) из справочника — не разрывается
        и ЗАВЕРШАЕТ свой чанк: как только оно закончилось, чанк закрывается
        (правило Ярослава от 09.11.26). Части выходят близкими к равным; если
        какая-то всё же больше жёсткого лимита модели, дорезаем её принудительно.
        """
        text = (text or "").strip()
        if not text:
            return []
        units = [s.strip() for s in re.split(r"(?<=[.!?…])\s+", text) if s.strip()]
        if not units:
            return [text]

        target = max(60, -(-len(text) // max(1, n)))
        parts, cur = [], ""
        for s in units:
            emo = has_emotion_marker(s)
            if cur and not emo and len(cur) + 1 + len(s) > target and len(parts) < n - 1:
                parts.append(cur)
                cur = ""
            cur = (cur + " " + s).strip() if cur else s
            if emo:
                parts.append(cur)
                cur = ""
        if cur:
            parts.append(cur)

        if hard_limit:
            fixed = []
            for p in parts:
                if len(p) > hard_limit:
                    fixed.extend(self.split_text_chunks(p, hard_limit))
                else:
                    fixed.append(p)
            parts = fixed
        return [p for p in parts if p.strip()]

    def _scale_window(self, pct):
        """Прогресс внутри окна (lo, hi): при анализе по чанкам каждая часть
        заполняет свой отрезок шкалы, а не всю."""
        win = getattr(self, "_progress_window", None)
        if not win:
            return pct
        lo, hi = win
        k = max(0.0, min(1.0, (pct - 15) / 80.0))
        return max(15, min(95, int(lo + (hi - lo) * k)))

    def start_full_process(self):
        if self.is_processing:
            return

        url = self.url_entry.get().strip()
        box_text = "" if self._placeholder_active else self.result_box.get("1.0", "end-1c").strip()
        source_text = "" if self._result_is_generated else box_text

        # «Книга по голосам»: анализируем фрагменты, а не поле текста
        if getattr(self, "book_mode", False) and self.book_items:
            self._launch_analysis("", self._book_view_text())
            return

        if not url and not source_text:
            messagebox.showwarning("Нечего анализировать",
                                   "Вставьте ссылку на статью или видео, текст или файл — либо наберите текст в поле справа.")
            return

        # видеоссылки (YouTube / Rutube / VK) — сначала берём субтитры как текст
        if url and not source_text:
            video = self._video_kind(url)
            if video:
                self.update_status("⏳ Загрузка субтитров видео…")
                self.update_idletasks()
                try:
                    text, vtitle = self._fetch_video_transcript(*video)
                except _SubCancelled:
                    self.update_status("✅ Готово. Вставьте ссылку на статью или видео, текст или файл.")
                    return
                except Exception as e:
                    messagebox.showerror("Видео", str(e))
                    self.update_status("✅ Готово. Вставьте ссылку на статью или видео, текст или файл.")
                    return
                if len(text) < 40:
                    messagebox.showwarning("Видео", "Субтитры пустые или слишком короткие — озвучивать нечего.")
                    return
                self._put_source_text(text, vtitle)
                source_text = text
                url = ""

        if source_text:
            self._last_source = source_text

        self._launch_analysis(url, source_text)

    def _launch_analysis(self, url, source_text):
        # Живой поток анализа — стоп: две генерации на одной модели роняют llama.cpp.
        if self.is_processing or (self._analysis_thread is not None
                                  and self._analysis_thread.is_alive()):
            return

        llm_name = self.llm_combo.get()
        if not llm_name and not (self.preset_menu.get() == self.NO_PROCESS
                                 and not self.emo_auto_var.get()):
            messagebox.showwarning("Внимание", "Выберите модель ИИ в карточке «МОДЕЛЬ ИИ»")
            return

        # «Книга по голосам»: анализ идёт пакетами фрагментов и НЕ теряет разметку
        if getattr(self, "book_mode", False) and self.book_items:
            if self.preset_menu.get() == self.NO_PROCESS and not self.emo_auto_var.get():
                self.update_status(_tr("✅ Текст без изменений — нейросеть не вызывалась"))
                if self.auto_play_var.get() and not self.cancel_event.is_set():
                    self.after(300, self.play_result)
                return
            self._book_analyze_start(llm_name)
            return

        if self.current_engine == "Qwen":
            speaker = self.tts_combo.get()
            if speaker not in QWEN_DISPLAY:
                _, info = self._find_voice(speaker)
                if not speaker or info is None or not (info.get("path") and os.path.exists(info.get("path") or "")):
                    messagebox.showwarning("Внимание", "Выбери голос Qwen из списка или запиши свой: «🎙 Образец голоса».")
                    return
            self.current_tts_name = speaker
        elif self.current_engine == "Vox":
            speaker = self.tts_combo.get()
            _, info = self._find_voice(speaker)
            if not speaker or info is None or not (info.get("path") and os.path.exists(info.get("path") or "")):
                messagebox.showwarning("Внимание", "Запишите голос: «🎙 Образец голоса»")
                return

        self.cancel_event.clear()
        self._last_pct = -1
        self.is_processing = True
        self.btn_process.configure(state="disabled", text="Обработка…")
        self.progress_bar.stop()
        self.progress_bar.set(0)
        self.update_status("⏳ Подготовка текста…")
        self.save_settings()

        self._analysis_thread = threading.Thread(target=self.process_pipeline,
                                                 args=(url, llm_name, source_text), daemon=True)
        self._analysis_thread.start()

    def process_pipeline(self, url: str, llm_name: str, source_text: str):
        gpu_url = None  # адрес CUDA-сервера анализа (если модель считает на видеокарте)
        try:
            if self.cancel_event.is_set():
                raise Cancelled()

            self._last_pct = -1
            self.after(0, lambda: self.stats_label.configure(text=""))

            raw_text = ""
            if source_text:
                raw_text = source_text
                text = re.sub(r'\s+', ' ', source_text).strip()
                self.after(0, lambda: self.update_status("Анализ вашего текста…"))
            else:
                self.after(0, lambda: self.update_status("Загрузка статьи…"))
                text = raw_text = self.fetch_and_clean_text(url)
            self.after(0, lambda: self.set_progress(5, "Подготовка текста"))

            # «Без изменений»: без авто-эмоций текст идёт в озвучку как есть, модель не нужна.
            # С «Добавить эмоции» остаётся тот же дословный формат: модель лишь расставляет
            # маркеры (правило разметки добавляется ниже, стилевая перезапись снята).
            self._verbatim_mode = (self.preset_menu.get() == self.NO_PROCESS)
            if self._verbatim_mode and not self.emo_auto_var.get():
                if len(text) < 100:
                    raise Exception("Текст слишком короткий или пустой")
                if not source_text:
                    # текст уже в поле — не трогаем его даже пробелами; при ссылке — кладём статью
                    self.after(0, lambda s=text: self._set_box_text(s, generated=False))
                self.after(0, lambda n=len(text): self.stats_label.configure(
                    text=f"{n} зн. · {_tr('без изменений')}"))
                self.after(0, lambda: self.set_progress(100, "Готово"))
                self.after(0, lambda: self.update_status(
                    _tr("✅ Текст без изменений — нейросеть не вызывалась")))
                if self.auto_play_var.get() and not self.cancel_event.is_set():
                    self.after(300, self.play_result)
                return

            limit = self.model_limits.get(llm_name, FALLBACK_CHARS)
            chunks_on, chunks_want = self._chunks_settings()

            # «по главам» (просьба Ярослава 10.11.26): чанки берутся по главам текста,
            # а не по набранному в поле числу. Метки [[Заголовок]] ставит импорт fb2/epub;
            # для текста, вставленного вручную, главы ищем по заголовкам. Служебные [[…]]
            # перед моделью снимаются — остаётся сам заголовок строкой.
            chap_on = chunks_on and self._chapters_setting()
            chapter_parts = []
            if chap_on:
                parts = self._split_by_chapters(raw_text)
                if parts:
                    chapter_parts = [re.sub(r'\s+', ' ', self._unmark_chapters(p)).strip()
                                     for p in parts]
                    chapter_parts = [p for p in chapter_parts if p]
                if chapter_parts:
                    text = " ".join(chapter_parts)
                    print(f"📚 По главам: частей {len(chapter_parts)}")
                else:
                    chap_on = False
                    msg = ("Глав слишком много (больше 400) — разбиваю по числу чанков."
                           if parts is None else
                           "Ни одной главы в тексте не найдено — разбиваю по числу чанков.")
                    self.after(0, lambda m=msg: messagebox.showwarning("По главам", m))
            elif "[[" in text:
                # галочка выключена: служебные метки импорта не должны попадать ни
                # в анализ, ни в озвучку — остаётся только сам заголовок
                text = self._unmark_chapters(text)
                raw_text = self._unmark_chapters(raw_text)
            n_chars = len(text)
            need_n = max(2, -(-n_chars // max(1, limit)))   # минимум частей, чтобы текст влез

            if not chunks_on and n_chars > limit:
                if UI_LANG == "en":
                    msg = (f"The text has {n_chars:,} characters — more than the model can take "
                           f"({limit:,}). Enable “Split into chunks” in the “AI MODEL” card — set "
                           f"at least {need_n}. Or increase the context of the AI model.")
                else:
                    msg = (f"Количество знаков {n_chars:,} — это больше поддерживаемого "
                           f"моделью {limit:,} знаков. Включите «Разбить на чанки» в карточке "
                           f"«МОДЕЛЬ ИИ» — поставьте не меньше {need_n}. Или увеличьте контекст "
                           f"для модели ИИ.")
                    msg = msg.replace(",", " ")
                self.after(0, lambda m=msg: messagebox.showwarning("Слишком длинный текст", m))
                raise TooLong(msg)
            if chunks_on and not chap_on and chunks_want < need_n:
                if UI_LANG == "en":
                    msg = (f"You selected {chunks_want} chunks: {n_chars:,} characters cannot fit "
                           f"into that many parts — one part holds up to {limit:,} characters. "
                           f"Set at least {need_n} — or increase the context of the AI model.")
                else:
                    msg = (f"Чанков выбрано {chunks_want}: текст {n_chars:,} знаков не уложить "
                           f"в такое число частей — в одну влезает до {limit:,}. Поставьте "
                           f"не меньше {need_n} — или увеличьте контекст для модели ИИ.")
                    msg = msg.replace(",", " ")
                self.after(0, lambda m=msg: messagebox.showwarning("Слишком длинный текст", m))
                raise TooLong(msg)
            self.after(0, lambda: self.set_progress(10, "Проверка объёма"))

            if len(text) < 100:
                raise Exception("Текст слишком короткий или пустой")

            if self.cancel_event.is_set():
                raise Cancelled()

            actual = self.llm_display.get(llm_name, llm_name)
            path = self.llm_models.get(actual)
            if not path or not os.path.exists(path):
                raise Exception(f"Файл модели не найден: {path}")

            n_ctx = self.model_ctx.get(llm_name, 4096)

            # ---- память: озвучка уступает место модели ИИ (просьба Ярослава 10.11.26) ----
            # Голосовая модель (Vox — несколько ГБ VRAM, Qwen/Piper — RAM) обязана уйти
            # из памяти ДО загрузки модели анализа: иначе обе не влезают, и загрузка ИИ
            # падает или уходит в оффлоад. Выгружаем ВСЕГДА, а не только в режиме
            # «Видеокарта». Если включено «Озвучивать сразу после анализа», движок
            # поднимется заново сам — со статусом «⏳ Загрузка голоса…».
            # Озвучку посреди синтеза не рвём: сначала ждём её конца.
            _waited = False
            while getattr(self, "_synth_busy", False) and not self.cancel_event.is_set():
                if not _waited:
                    self.after(0, lambda: self.update_status("Ждём конец озвучки…"))
                    _waited = True
                time.sleep(0.5)
            if self.cancel_event.is_set():
                raise Cancelled()
            try:
                freed = self._unload_tts_models(keep=None)
            except Exception as e:
                print(f"⚠️ Озвучку выгрузить не удалось: {e}")
                freed = []
            if freed:
                print(f"🧹 Озвучка выгружена перед загрузкой модели ИИ: {', '.join(freed)}")
                self.after(0, lambda f=", ".join(freed): self.update_status(
                    "🧹 Модель озвучки выгружена из памяти: " + f))

            if self.llm_gpu_var.get():
                self.after(0, lambda: self.update_status("Загрузка модели на видеокарту…"))
                self.after(0, lambda: self.set_progress(12, "Загрузка на GPU"))
                port = self._ensure_gpu_server(path, n_ctx)
                gpu_url = f"http://127.0.0.1:{port}/v1/chat/completions"
                self.after(0, lambda: self.set_progress(15, "Модель на GPU"))
                # Предохранитель: сверяем фактический контекст сервера с выбранным и грубо
                # проверяем, хватит ли места тексту и ответу (дословный ответ ≈ текст).
                # При анализе по чанкам текст режется на части — предупреждение не нужно.
                if not chunks_on:
                    self._check_context_space(text, n_ctx, port)
            else:
                if (self.llm_model is not None and self.llm_model_path == path
                        and self.llm_model_ctx == n_ctx):
                    print("♻️ Модель уже в памяти — переиспользую")
                    self.after(0, lambda: self.update_status("Модель уже в памяти"))
                else:
                    self.unload_llm()
                    self.after(0, lambda n=llm_name, c=n_ctx:
                               self.update_status(f"Загрузка модели «{n}» · контекст {c}…"))
                    self.after(0, lambda: self.set_progress(12, "Загрузка модели"))
                    self.llm_model = Llama(model_path=path, n_ctx=n_ctx, n_gpu_layers=0, n_threads=-1,
                                           flash_attn=True, verbose=False)
                    self.llm_model_path = path
                    self.llm_model_ctx = n_ctx
                self.after(0, lambda: self.set_progress(15, "Модель загружена"))

            if self.cancel_event.is_set():
                raise Cancelled()

            self.after(0, lambda: self.update_status("Анализ нейросетью…"))
            instruction = self.instruction_entry.get("1.0", "end-1c").strip()

            ratio = self._preset_ratio(self.preset_menu.get())

            def _with_volume(instr, t):
                """Инструкция с ограничением объёма — под конкретный текст (весь или часть)."""
                if not ratio:
                    return instr, None
                tgt = max(60, int(len(t) * ratio))
                flr = max(40, int(tgt * 0.8))
                print(f"📏 Целевой объём: {flr}–{tgt} знаков ({int(ratio * 100)}% от {len(t)})")
                return (instr + f"\n\nОГРАНИЧЕНИЕ ОБЪЁМА: от {flr} до {tgt} знаков "
                        f"(около {int(ratio * 100)}% исходного текста). Это жёсткие границы: "
                        f"не укладываешься в верхнюю — сокращай дальше, сохраняя главное; "
                        f"не добираешь нижнюю — возвращай пропущенные значимые детали, "
                        f"цифры и имена."), tgt

            # «Добавить эмоции»: модель сама ставит (эмоцию) перед фразами. Список берём
            # из записанных образцов голоса — иная скобка ни на что не повлияла бы.
            self._emo_markers_on = bool(self.emo_auto_var.get())
            emo_names = self._auto_emotion_names(self.tts_combo.get()) if self._emo_markers_on else []
            if self._emo_markers_on and emo_names:
                instruction = instruction + "\n\n" + emotion_marker_rule(emo_names)
                print(f"🎭 Авто-эмоции: доступно {len(emo_names)}: {', '.join(emo_names)}")
            else:
                self._emo_markers_on = False

            if chunks_on:
                # Анализ по частям: текст режется на чанки. Предложение с маркером
                # эмоции не разрывается и завершает свой чанк — см. _split_for_chunks().
                if chap_on:
                    # «по главам» (просьба Ярослава 10.11.26): границы чанков — главы
                    # текста; глава крупнее лимита модели дорезается по предложениям.
                    parts_in = []
                    for p in chapter_parts:
                        if len(p) > limit:
                            parts_in.extend(self._split_for_chunks(p, 0, hard_limit=limit))
                        else:
                            parts_in.append(p)
                else:
                    parts_in = self._split_for_chunks(text, chunks_want, hard_limit=limit)
                n_parts = len(parts_in)
                print(f"🧩 Анализ по чанкам: {n_parts} части")
                done, sum_tok, sum_el, any_tr = [], 0, 0.0, False
                for i, piece in enumerate(parts_in):
                    if self.cancel_event.is_set():
                        raise Cancelled()
                    instr_i, tgt_i = _with_volume(instruction, piece)
                    lo = 15 + (80 * i) // n_parts
                    hi = 15 + (80 * (i + 1)) // n_parts
                    self._progress_window = (lo, hi)
                    self.after(0, lambda i=i, n=n_parts: self.update_status(
                        f"Анализ нейросетью… чанк {i + 1} из {n}"))
                    out = self.summarize_text(piece, instr_i, server_url=gpu_url,
                                              expected_chars=tgt_i or len(piece))
                    st = dict(getattr(self, "_gen_stats", {}) or {})
                    sum_tok += int(st.get("tokens") or 0)
                    sum_el += float(st.get("elapsed") or 0)
                    if getattr(self, "_gen_truncated", False):
                        any_tr = True
                    done.append((out or "").strip())
                self._progress_window = None
                self._gen_stats = {"tokens": sum_tok, "elapsed": sum_el,
                                   "tps": sum_tok / sum_el if sum_el else 0}
                self._gen_truncated = any_tr
                summary = " ".join(p for p in done if p).strip()
            else:
                instr_all, tgt_all = _with_volume(instruction, text)
                summary = self.summarize_text(text, instr_all, server_url=gpu_url,
                                              expected_chars=tgt_all or len(text))

            # Добивка объёма отключена (09.11.26, просьба Ярослава): второй прогон модели
            # в логе выглядел как повторная «обработка видеокартой», а текст пережимался.
            # Объём задаёт инструкция «ОГРАНИЧЕНИЕ ОБЪЁМА» первого прохода.
            # Метод _fit_to_limit оставлен в классе; вернуть — раскомментировать вызов.
            # if target:
            #     summary = self._fit_to_limit(summary, target, server_url=gpu_url)

            if self._emo_markers_on:
                summary = self._strip_unknown_markers(summary, self.tts_combo.get())
                self._emo_markers_on = False

            stats = getattr(self, '_gen_stats', {}) or {}
            truncated = getattr(self, "_gen_truncated", False)   # модель упёрлась в лимит?
            self._gen_truncated = False

            # Анализ закончен: модель анализа больше не нужна — освобождаем видеопамять,
            # чтобы Vox (GPU) мог загрузиться и не упирался в нехватку VRAM.
            if gpu_url:
                self._stop_gpu_server()
                gpu_url = None
                print("🧹 Видеопамять освобождена после анализа")

            if self.cancel_event.is_set():
                raise Cancelled()

            self.after(0, lambda: self.set_progress(100, "Готово"))
            self.after(0, lambda s=summary: self._set_box_text(s, generated=True))

            pct = round(len(summary) * 100 / max(1, len(text)))
            share = f"{len(summary)} зн. · {pct}% от исходного"
            if stats.get('tokens'):
                self.after(0, lambda s=share, st=stats: self.stats_label.configure(
                    text=" · ".join(_tr(p) for p in (
                        f"{st['tokens']} токенов", f"{st['elapsed']:.1f} с",
                        f"{st['tps']:.1f} ток/с", s))))
                self.after(0, lambda s=share: self.update_status(
                    (f"⚠️ Текст обрезан: модель упёрлась в лимит контекста · {s}"
                     " · увеличьте контекст") if truncated else f"✅ Анализ завершён · {s}"))
            else:
                self.after(0, lambda s=share: self.update_status(
                    (f"⚠️ Текст обрезан: модель упёрлась в лимит контекста · {s}"
                     " · увеличьте контекст") if truncated else f"✅ Анализ завершён · {s}"))
            if ratio and pct > int(ratio * 100) + 15:
                print(f"⚠️ Модель не уложилась в {int(ratio * 100)}%: получилось {pct}%")
            self.box_is_source = False

            if self.auto_play_var.get() and not self.cancel_event.is_set():
                self.after(300, self.play_result)

        except TooLong:
            print("⚠️ Текст длиннее контекста модели — анализ не запускался")
            self.after(0, lambda: self.update_status("⚠️ Текст длиннее контекста модели"))
        except Cancelled:
            print("⏹ Анализ отменён")
            self.after(0, lambda: self.update_status("⏹ Анализ отменён"))
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Ошибка анализа: {error_msg}")
            self.after(0, lambda m=error_msg: messagebox.showerror("Анализ", m))
            self.after(0, lambda m=error_msg: self.update_status(f"❌ Ошибка: {m[:60]}"))
        finally:
            self._progress_window = None   # анализ по чанкам мог прерваться на середине
            if gpu_url:
                self._stop_gpu_server()  # ошибка/отмена — VRAM всё равно освобождаем
                gpu_url = None
            self.is_processing = False
            self.after(0, self._update_char_count)
            self.after(0, lambda: self.btn_process.configure(state="normal", text=_tr("Запустить анализ")))
            self.after(0, self.progress_bar.stop)

    # ================= ВОСПРОИЗВЕДЕНИЕ =================

    def _play_wav(self, path):
        """Играет WAV внутри приложения, чтобы кнопка «Стоп» реально работала."""
        # синтез закончен, играет уже готовый файл: модель озвучки больше не
        # занята, и анализ может выгрузить её из памяти, не испортив звук
        self._synth_busy = False
        try:
            with wave.open(path) as w:
                sr = w.getframerate()
                ch = w.getnchannels()
                raw = w.readframes(w.getnframes())
            data = np.frombuffer(raw, dtype=np.int16)
            if ch > 1:
                data = data.reshape(-1, ch)
        except Exception as e:
            print(f"⚠️ Не удалось прочитать WAV: {e}")
            try:
                os.startfile(path)
            except Exception:
                pass
            return

        if not SD_AVAILABLE:
            try:
                os.startfile(path)
            except Exception:
                pass
            return

        self._play_data = data
        self._play_sr = sr
        self._start_playback(data, sr)

    def _safe_ui(self, fn):
        """Обновление интерфейса из фонового потока — безопасно на любом этапе."""
        try:
            self.after(0, fn)
        except Exception:
            pass

    def _close_play_stream(self):
        try:
            st = getattr(self, "_play_stream", None)
            if st is not None:
                st.abort()
                st.close()
        except Exception:
            pass
        self._play_stream = None

    def _make_pp_icons(self):
        """Рисует PNG-значки: ⏯ (треугольник + две полосы) и ■ (квадрат) — в одном стиле."""
        try:
            from PIL import Image, ImageDraw

            def icon(rgb, what="pp"):
                im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                col = (rgb[0], rgb[1], rgb[2], 255)
                if what == "stop":
                    try:
                        d.rounded_rectangle([13, 13, 51, 51], radius=5, fill=col)
                    except AttributeError:
                        d.rectangle([13, 13, 51, 51], fill=col)
                elif what == "save":
                    # ⬇ стрелка вниз в поддон — «сохранить файл»
                    d.rectangle([30, 6, 34, 33], fill=col)
                    d.polygon([(17, 27), (47, 27), (32, 44)], fill=col)
                    try:
                        d.rounded_rectangle([13, 49, 51, 54], radius=2, fill=col)
                    except AttributeError:
                        d.rectangle([13, 49, 51, 54], fill=col)
                else:
                    d.polygon([(8, 10), (38, 32), (8, 54)], fill=col)
                    d.rectangle([43, 10, 49, 54], fill=col)
                    d.rectangle([53, 10, 59, 54], fill=col)
                return im.resize((32, 32), Image.LANCZOS)

            self._pp_light = ctk.CTkImage(light_image=icon((34, 34, 34)),
                                          dark_image=icon((232, 232, 232)), size=(16, 16))
            self._pp_dark = ctk.CTkImage(light_image=icon((255, 255, 255)),
                                         dark_image=icon((31, 31, 31)), size=(16, 16))
            self._stop_icon = ctk.CTkImage(light_image=icon((34, 34, 34), "stop"),
                                           dark_image=icon((232, 232, 232), "stop"), size=(15, 15))
            self._save_icon = ctk.CTkImage(light_image=icon((34, 34, 34), "save"),
                                           dark_image=icon((232, 232, 232), "save"), size=(17, 17))
        except Exception as e:
            print(f"⚠️ Иконки Play/Pause: {e}")
            self._pp_light = self._pp_dark = self._stop_icon = self._save_icon = None

    def _pp_state(self, playing):
        """E-вариант: значок не меняется, состоянием управляет цвет кнопки."""
        try:
            if playing:
                self.btn_pp.configure(image=self._pp_dark, fg_color=COLOR_ACCENT,
                                      hover_color=COLOR_ACCENT_HOVER, text_color=COLOR_ON_ACCENT)
            else:
                self.btn_pp.configure(image=self._pp_light, fg_color=COLOR_FILL_SOFT,
                                      hover_color=COLOR_BORDER, text_color=COLOR_TEXT_MAIN)
        except Exception:
            pass

    def _start_playback(self, data, sr):
        """Играем потоково (50-мс блоками) — чтобы можно было встать на паузу по месту."""
        self._close_play_stream()
        self._play_stop_req = False
        self._play_paused = False
        self._play_done = False
        self._play_pos = 0
        try:
            ch = 1 if data.ndim == 1 else int(data.shape[1])
            stream = sd.OutputStream(samplerate=sr, channels=ch, dtype="int16")
            stream.start()
            self._play_stream = stream
        except Exception as e:
            print(f"⚠️ Воспроизведение: {e}")
            self._playing = False
            self._play_done = True
            self._safe_ui(lambda: self._pp_state(False))
            return
        self._playing = True
        self._safe_ui(lambda: self._pp_state(True))
        threading.Thread(target=self._pump_playback, args=(stream, data, sr), daemon=True).start()

    def _pump_playback(self, stream, data, sr):
        block = max(1, int(sr * 0.05))
        try:
            while True:
                if self._play_stream is not stream or self._play_stop_req:
                    return
                if self._play_pos >= len(data):
                    break
                if self._play_paused:
                    time.sleep(0.05)
                    continue
                chunk = data[self._play_pos:self._play_pos + block]
                stream.write(chunk)
                self._play_pos += len(chunk)
            if self._play_stream is stream and not self._play_stop_req:
                self._play_done = True
                self._playing = False
                self._safe_ui(lambda: self._pp_state(False))
        except Exception as e:
            print(f"⚠️ Проигрывание: {e}")

    def _toggle_play_pause(self):
        """Play/Pause: пауза по месту → повтор с места паузы; после конца — с начала."""
        if self._playing and not self._play_done:
            self._play_paused = not self._play_paused
            if self._play_paused:
                self._safe_ui(lambda: self._pp_state(False))
            else:
                self._pp_state(True)
            return
        # не играем или уже закончилось — играем то, что загружено в панель
        # (озвучка проекта из библиотеки), а не «последний» файл вообще (18.11.26)
        data = getattr(self, "_play_data", None)
        if data is not None and getattr(self, "_play_sr", None):
            if self._play_done or self._play_pos >= len(data):
                self._play_pos = 0
            self._start_playback(data, self._play_sr)
            return
        cached = getattr(self, "_last_audio", None)
        if cached and os.path.isfile(cached[4]):
            self._play_wav(cached[4])
        else:
            self.play_result()

    def stop_playback(self):
        """Стоп: глушит звук и прерывает синтез, если он ещё идёт."""
        self._play_stop_req = True
        self._play_paused = False
        self._close_play_stream()
        if SD_AVAILABLE:
            try:
                sd.stop()
            except Exception:
                pass
        self._playing = False
        self._play_done = True
        self.cancel_event.set()
        try:
            self.progress_bar.stop()
        except Exception:
            pass
        self.update_status("⏹ Остановлено")
        self._safe_ui(lambda: self._pp_state(False))

    def play_result(self):
        if self.is_processing:
            return
        # «Книга по голосам»: озвучиваем фрагменты (можно с выбранного)
        book_items = None
        self._synth_book_single = None
        self._synth_book_partial = False
        if getattr(self, "book_mode", False) and self.book_items:
            start = getattr(self, "_book_start", 0) or 0
            self._book_start = 0
            single = getattr(self, "_book_single", None)
            self._book_single = None
            if single is not None and 0 <= single < len(self.book_items):
                # «Озвучить этот фрагмент» — ТОЛЬКО он, остальные не трогаем
                item = dict(self.book_items[single])
                item["_idx"] = single
                book_items = [item]
                self._synth_book_single = single
            else:
                src_items = (self.book_items[start:] if 0 <= start < len(self.book_items)
                             else self.book_items)
                all_items = [dict(it, _idx=(start if 0 <= start < len(self.book_items) else 0) + k)
                             for k, it in enumerate(src_items)]
                voiced = [it for it in all_items if (it.get("text") or "").strip()]
                # уже озвученные фрагменты НЕ гоняем заново — берём готовое из кэша
                missing = [it for it in voiced if not self._book_cache_ok(it["_idx"])]
                if voiced and not missing:
                    self.update_status(_tr("Все фрагменты уже озвучены — собираю книгу"))
                    self._book_build_from_cache(play=True, warn=False)
                    return
                if missing and len(missing) < len(voiced):
                    self.update_status(_tr("Синтез только новых фрагментов") + f": {len(missing)} / {len(voiced)}")
                    self._synth_book_partial = True
                book_items = missing or all_items
            text = "\n".join(f"{it.get('speaker')}: {it.get('text')}" for it in book_items)
        else:
            text = "" if self._placeholder_active else self.result_box.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("Внимание", "Нет текста для озвучки.")
            return

        if self.current_engine == "Qwen":
            speaker = self.tts_combo.get()
            if speaker not in QWEN_DISPLAY:
                _, info = self._find_voice(speaker)
                if not speaker or info is None or not (info.get("path") and os.path.exists(info.get("path") or "")):
                    messagebox.showwarning("Внимание", "Выбери голос Qwen из списка или запиши свой: «🎙 Образец голоса».")
                    return
            self.current_tts_name = speaker
        elif self.current_engine == "Vox":
            speaker = self.tts_combo.get()
            _, info = self._find_voice(speaker)
            if not speaker or info is None or not (info.get("path") and os.path.exists(info.get("path") or "")):
                messagebox.showwarning("Внимание", "Запишите голос: «🎙 Образец голоса»")
                return
            self.current_tts_name = speaker
        else:  # Piper — голосовой объект должен быть готов до синтеза
            if not self.tts_voice:
                if self.tts_combo.get():
                    # голос выгрузил анализ перед моделью ИИ — поднимаем заново
                    self.update_status("⏳ Загрузка голоса…")
                    self.load_tts_on_select()
                if not self.tts_voice:
                    messagebox.showwarning("Внимание", "Голос не выбран.")
                    return

        voice_key = (self.current_tts_name or self.tts_combo.get()) \
            if self.current_engine in ("Vox", "Qwen") else self.tts_combo.get()
        # «Книга по голосам»: каждая реплика своим голосом; кэш зависит от состава
        book_segments = None
        if book_items:
            book_segments = self._book_segments(book_items)
            book_segments = [(v, t, fi) for v, t, fi in book_segments if (t or "").strip()]
            if not book_segments:
                messagebox.showwarning("Внимание", "Фрагменты пустые — озвучивать нечего.")
                return
            voice_key = ("BOOK:" + json.dumps(self.book_cast, ensure_ascii=False, sort_keys=True)
                         + "|G:" + json.dumps(getattr(self, "book_gain", {}) or {},
                                              ensure_ascii=False, sort_keys=True))
            # громкости голоса и эмоций тоже влияют на звук — иначе после правки
            # ползунка играл бы готовый WAV (громкости накладываются при сборке)
            _vg = {}
            for _name in sorted(set((self.book_cast or {}).values())):
                try:
                    _vg[_name] = int(self._voice_gain(_name) or 0)
                except Exception:
                    continue
            voice_key += "|V:" + json.dumps(_vg, ensure_ascii=False, sort_keys=True)
            _emo_gains = {}
            for _name in sorted(set((self.book_cast or {}).values())):
                try:
                    _vid, _info = self._find_voice(_name)
                    _smp = (_info or {}).get("samples") or {}
                    _emo_gains[_name] = {k: int((v or {}).get("gain") or 0)
                                         for k, v in _smp.items()}
                except Exception:
                    continue
            voice_key += "|E:" + json.dumps(_emo_gains, ensure_ascii=False, sort_keys=True)
        cached = getattr(self, "_last_audio", None)
        if (cached and cached[0] == text and cached[1] == self.current_engine
                and cached[2] == voice_key and abs(cached[3] - self.speech_rate) < 1e-9
                and os.path.isfile(cached[4])):
            # тот же текст, голос и скорость — играем готовый WAV без повторного синтеза
            self._last_pct = -1
            self.progress_bar.set(1.0)
            self._play_wav(cached[4])
            return

        self._synth_voice_key = voice_key
        self.cancel_event.clear()
        self._last_pct = -1
        self.progress_bar.stop()
        self.progress_bar.set(0)
        self.update_status("⏳ Синтез речи…")
        threading.Thread(target=self.generate_and_play, args=(text,),
                         kwargs={"segments": book_segments}, daemon=True).start()

    def _save_last_audio(self):
        """Кнопка ⬇: сохранить WAV последней озвучки в выбранный файл."""
        src = None
        cached = getattr(self, "_last_audio", None)
        if cached:
            try:
                src = cached[4]
            except Exception:
                src = None
        if not src or not os.path.isfile(src):
            src = os.path.join(BASE_DIR, "temp_output_pro.wav")
        if not os.path.isfile(src):
            messagebox.showwarning("Внимание", "Нет озвучки для сохранения — сначала нажмите «Озвучить».")
            return
        try:
            out = filedialog.asksaveasfilename(
                parent=self, title="Сохранить озвучку",
                defaultextension=".wav", filetypes=[("WAV", "*.wav"), ("Все файлы", "*.*")],
                initialfile=time.strftime("FAIR_озвучка_%Y-%m-%d_%H-%M.wav"))
            if not out:
                return
            shutil.copyfile(src, out)
            self.update_status(f"✅ {_tr('Озвучка сохранена')}: {os.path.basename(out)}")
        except Exception as e:
            messagebox.showerror("Ошибка TTS", str(e))

    # ================= СИНТЕЗ =================

    def _seg_emit(self, i, total, arr, sr, ch=1):
        """Поточная озвучка для игры: отдаём готовый чанк наружу по мере синтеза.

        Работает только если вызывающий (fair_api /tts) подставил _seg_hook;
        при обычной озвучке в окне хука нет — путь не меняется.
        """
        h = getattr(self, "_seg_hook", None)
        if h is None:
            return
        try:
            a = np.asarray(arr, dtype=np.int16).reshape(-1)
            n = max(1, int(sr * 0.015))          # 15 ms заворот на краях, чтобы стык не щёлкал
            if len(a) > 2 * n:
                w = np.linspace(0.0, 1.0, n, dtype=np.float32)
                f = a.astype(np.float32)
                f[:n] *= w
                f[-n:] *= w[::-1]
                a = f.astype(np.int16)
            a = np.concatenate([a, np.zeros(int(sr * 0.07), dtype=np.int16)])  # та же пауза, что в _join_chunks
            h(i, total, a, sr, ch)
        except Exception as e:
            print(f"\u26a0\ufe0f \u043f\u043e\u0442\u043e\u0447\u043d\u0430\u044f \u043e\u0437\u0432\u0443\u0447\u043a\u0430: \u0447\u0430\u043d\u043a {i + 1} \u043d\u0435 \u0432\u044b\u0448\u0435\u043b: {e}")

    def generate_and_play(self, text: str, play: bool = True, segments=None):
        """Точка входа озвучки (зовёт и окно, и fair_api). Флаг _synth_busy нужен
        анализу: перед выгрузкой голосовой модели он ждёт конец синтеза, чтобы не
        снять движок посреди генерации (просьба Ярослава 10.11.26).

        segments — [(голос, фраза)] для режима «Книга по голосам»: каждая реплика
        синтезируется своим голосом; None — обычная озвучка одним голосом."""
        self._synth_busy = True
        try:
            return self._synth_guarded(text, play=play, segments=segments)
        finally:
            self._synth_busy = False

    def _synth_guarded(self, text: str, play: bool = True, segments=None):
        temp_file = os.path.join(self.BASE_DIR, "temp_output_pro.wav")
        try:
            orig_text = text
            text = self.normalize_for_tts(text)
            rate = self.speech_rate
            # segments: [(голос, фраза)] или [(голос, фраза, номер_фрагмента)] —
            # номер нужен, чтобы разложить звук по фрагментам в кэш книги
            _segs = []
            for _k, _it in enumerate(segments or []):
                try:
                    if len(_it) >= 3:
                        _segs.append((_it[0], _it[1], _it[2]))
                    else:
                        _segs.append((_it[0], _it[1], _k))
                except Exception:
                    continue

            if self.current_engine == "Vox":
                if self.vox_model is None:
                    # движок выгрузил анализ (или сменился режим) — поднимаем заново
                    self.after(0, lambda: self.update_status("⏳ Загрузка голоса…"))
                    if not self.load_vox(show_errors=True):
                        raise Exception("Не удалось загрузить VoxCPM2")

                # Turbo (nano) сам говорит в естественном темпе — ×2 ресемпл не нужен
                _vx_turbo = (self._vox_variant_effective() == "turbo")
                actual_rate = rate * self._vox_speed_factor()
                fast = False
                self.after(0, lambda: self.update_status(f"⏳ Синтез VoxCPM2 (GPU, ×{actual_rate:.2f})..."))

                speaker = self.current_tts_name or self.tts_combo.get()
                if not speaker:
                    _, info = self._first_empty_voice()
                    filled = [i.get("name") for _, i in self._voice_items()
                              if isinstance(i, dict) and i.get("path") and os.path.exists(i.get("path") or "")]
                    speaker = filled[-1] if filled else ""
                if not speaker:
                    raise Exception("Не выбран голос для озвучки: запишите образец «🎙 Образец голоса».")
                ref_wav, ref_text = self.get_ref(speaker)
                # маркер (эмоция) переключает образец голоса на одно предложение;
                # по умолчанию (без маркера) — нейтральный образец слота.
                # В режиме «Книга по голосам» образцов несколько — по одному на голос.
                ref_cache = {(speaker, None): (ref_wav, ref_text)}
                chunks = []          # (голос, эмоция, текст)
                for spk, seg_text, seg_fi in (_segs or [(speaker, text, None)]):
                    seg_text = (seg_text or "").strip()
                    if not seg_text:
                        continue
                    # Vox «съедает» последнее слово, если фраза не закрыта знаком препинания
                    if not seg_text.endswith((".", "!", "?", "…", ":", ";", "»", '"', "'", ")")):
                        seg_text += "."
                    for emo, frag in self._split_emotion_segments(seg_text, spk):
                        # 200 знаков — компромисс: тембр держится, пауз между фразами немного
                        chunks += [(spk, emo, c, seg_fi) for c in self.split_text_chunks(frag, limit=200)]
                print(f"📚 Чанков для озвучки: {len(chunks)}"
                      + (f" · голосов: {len({c[0] for c in chunks})}" if len({c[0] for c in chunks}) > 1 else "")
                      + (f" · эмоции: {', '.join({c[1] for c in chunks if c[1]})}" if any(c[1] for c in chunks) else ""))
                segs = []
                seg_meta = []        # (голос, эмоция) — для выравнивания громкости
                seg_frag = []        # номер фрагмента у чанка — для кэша книги
                seg_marks = []       # (длина, голос, эмоция) — метки кусков для ползунков
                sr_out = None
                skipped = 0
                for i, (spk, emo, ch, seg_fi) in enumerate(chunks):
                    if self.cancel_event.is_set():
                        raise Cancelled()
                    self._safe_ui(lambda p=i, n=len(chunks): self.set_progress(
                        int(p * 95 / max(1, n)) + 3, f"Синтез {p + 1}/{n}"))
                    # убираем ведущие тире/кавычки/скобки/многоточия — фронтенд модели на них может дать пустоту
                    ch_clean = re.sub(r'^[^0-9A-Za-zА-Яа-яЁё]+', '', ch).strip()
                    if len(ch_clean) < 2:
                        continue
                    if ch_clean[-1] not in ".!?…:;":
                        ch_clean += "."
                    key = (spk, emo)
                    if key not in ref_cache:
                        try:
                            ref_cache[key] = self.get_ref(spk, emo)
                        except Exception as e:
                            print(f"⚠️ Голос «{spk}» недоступен ({e}) — говорю основным")
                            ref_cache[key] = ref_cache[(speaker, None)]
                    chunk_ref_wav, chunk_ref_text = ref_cache[key]
                    arr, sr = self._vox_synth_chunk(ch_clean, chunk_ref_wav, chunk_ref_text,
                                                    fast=fast, actual_rate=actual_rate)
                    # всё равно пусто — фиксируем пропуск в логе, а не молча
                    if len(arr) < int(sr * 0.1):
                        skipped += 1
                        print(f"❌ Чанк {i+1} пропущен (модель не дала аудио): {ch_clean[:70]}...")
                        continue
                    arr = self._stretch_int16(arr, actual_rate)
                    sr_out = sr
                    segs.append(arr)
                    seg_meta.append((spk, emo))
                    seg_frag.append(seg_fi)
                    seg_marks.append((len(arr), spk, emo))
                    self._seg_emit(i, len(chunks), arr, sr_out)
                if skipped:
                    print(f"⚠️ Всего пропущено чанков: {skipped}")

                if not segs:
                    raise Exception("Vox не синтезировал ни одной фразы — проверьте голос-образец.")
                self._book_level_segments(segs, seg_meta, sr_out)   # 🔊 выравнивание по голосам
                self._book_cache_store(segs, seg_frag, sr_out, seg_marks)  # 💾 звук БЕЗ ползунков
                self._book_apply_gains(segs, seg_meta, seg_frag)    # 🔊 ползунки — поверх выравнивания
                # громкость всего голоса уже вписана в чанки (_book_apply_gains),
                # второй раз её не накладываем — иначе шаг ползунка считался бы дважды
                audio = self._join_chunks(segs, sr_out)
                if self.book_mode:                                  # защита от клиппинга — в книге
                    audio = self._book_limit_peak(audio)
                with wave.open(temp_file, 'wb') as f:
                    f.setnchannels(1);
                    f.setsampwidth(2);
                    f.setframerate(sr_out)
                    f.writeframes(audio.tobytes())

                if self.cancel_event.is_set():
                    raise Cancelled()

                if play:
                    self._play_wav(temp_file)

            elif self.current_engine == "Qwen":
                actual_rate = rate * QWEN_BASE_SPEED
                self._qwen_check_import()
                speaker = self.current_tts_name or self.tts_combo.get()
                spk_id, vpack, need_kind = None, None, "custom"
                if speaker not in QWEN_DISPLAY:
                    if not speaker:
                        _v, _info = self._first_empty_voice()
                        filled = [i.get("name") for _, i in self._voice_items()
                                  if isinstance(i, dict) and i.get("path") and os.path.exists(i.get("path") or "")]
                        speaker = filled[-1] if filled else ""
                    _vid, _info = self._find_voice(speaker)
                    if not _info or not (_info.get("path") and os.path.exists(_info.get("path") or "")):
                        raise Exception("Не выбран голос: возьми встроенный голос Qwen или запишите образец «🎙 Образец голоса».")
                    spk_id, vpack, need_kind = None, (_vid, _info), "base"
                else:
                    spk_id = QWEN_BY_DISPLAY[speaker][0]
                if not self._qwen_ready(need_kind):
                    self._safe_ui(lambda: self.update_status("⏳ Скачиваю модель Qwen3-TTS..."))
                    self._qwen_fetch([need_kind], cancel=self.cancel_event)
                if self._qwen_models.get(need_kind) is None:
                    # движок выгрузил анализ (или сменился режим) — поднимаем заново
                    self.after(0, lambda: self.update_status("⏳ Загрузка голоса…"))
                model = self._qwen_model(need_kind)
                self.after(0, lambda: self.update_status(f"⏳ Синтез Qwen3-TTS (×{actual_rate:.2f})..."))
                lang = self.qwen_cfg.get("language") or "auto"
                lang = None if lang == "auto" else lang
                # поле инструкции в карточке — только зеркало; характер живёт
                # в паспорте голоса (vpack) и подмешивается в _qwen_instruct_for
                user_instr = ""
                # «Книга по голосам»: реплики разных персонажей — разными голосами Qwen
                qwen_spk_cache = {speaker: (spk_id, vpack, need_kind)}
                chunks = []          # (голос, эмоция, текст)
                for spk, seg_text, seg_fi in (_segs or [(speaker, text, None)]):
                    seg_text = (seg_text or "").strip()
                    if not seg_text:
                        continue
                    # как у Vox: незакрытая пунктуацией фраза «съедает» хвост фразы
                    if not seg_text.endswith((".", "!", "?", "…", ":", ";", "»", '"', "'", ")")):
                        seg_text += "."
                    for emo, frag in self._split_emotion_segments_qwen(seg_text):
                        chunks += [(spk, emo, c, seg_fi) for c in self.split_text_chunks(frag, limit=220)]
                print(f"📚 Чанков Qwen: {len(chunks)}"
                      + (f" · голосов: {len({c[0] for c in chunks})}" if len({c[0] for c in chunks}) > 1 else "")
                      + (f" · эмоции: {', '.join(dict.fromkeys(c[1] for c in chunks if c[1]))}"
                         if any(c[1] for c in chunks) else ""))
                self._qwen_new_run_seed()
                segs = []
                seg_meta = []        # (голос, эмоция) — для выравнивания громкости
                seg_frag = []        # номер фрагмента у чанка — для кэша книги
                seg_marks = []       # (длина, голос, эмоция) — метки кусков для ползунков
                sr_out = None
                skipped = 0
                for i, (spk, emo, ch, seg_fi) in enumerate(chunks):
                    if self.cancel_event.is_set():
                        raise Cancelled()
                    self._safe_ui(lambda p=i, n=len(chunks): self.set_progress(
                        int(p * 95 / max(1, n)) + 3, f"Синтез {p + 1}/{n}"))
                    ch_clean = re.sub(r'^[^0-9A-Za-zА-Яа-яЁё]+', '', ch).strip()
                    if len(ch_clean) < 2:
                        continue
                    if ch_clean[-1] not in ".!?…:;":
                        ch_clean += "."
                    if spk not in qwen_spk_cache:
                        try:
                            qwen_spk_cache[spk] = self._qwen_voice_for(spk)
                        except Exception as e:
                            print(f"⚠️ Голос «{spk}» недоступен ({e}) — говорю основным")
                            qwen_spk_cache[spk] = qwen_spk_cache[speaker]
                    _sid, _vpack, _kind = qwen_spk_cache[spk]
                    _model = model if (spk == speaker) else self._qwen_model(_kind)
                    arr, sr = self._qwen_synth_chunk(_model, _sid, _vpack, ch_clean,
                                                     emo, user_instr, lang)
                    if len(arr) < int(sr * 0.1):
                        skipped += 1
                        print(f"❌ Чанк {i+1} пропущен (модель не дала аудио): {ch_clean[:70]}...")
                        continue
                    arr = self._stretch_int16(arr, actual_rate)
                    sr_out = sr
                    segs.append(arr)
                    seg_meta.append((spk, emo))
                    seg_frag.append(seg_fi)
                    seg_marks.append((len(arr), spk, emo))
                    self._seg_emit(i, len(chunks), arr, sr_out)
                if skipped:
                    print(f"⚠️ Всего пропущено чанков: {skipped}")
                if not segs:
                    raise Exception("Qwen не синтезировал ни одной фразы.")
                self._book_level_segments(segs, seg_meta, sr_out)   # 🔊 выравнивание по голосам
                self._book_cache_store(segs, seg_frag, sr_out, seg_marks)  # 💾 звук БЕЗ ползунков
                self._book_apply_gains(segs, seg_meta, seg_frag)    # 🔊 ползунки — поверх выравнивания
                # громкость всего голоса уже вписана в чанки (_book_apply_gains),
                # второй раз её не накладываем — иначе шаг ползунка считался бы дважды
                audio = self._join_chunks(segs, sr_out)
                if self.book_mode:                                  # защита от клиппинга — в книге
                    audio = self._book_limit_peak(audio)
                with wave.open(temp_file, 'wb') as f:
                    f.setnchannels(1);
                    f.setsampwidth(2);
                    f.setframerate(sr_out)
                    f.writeframes(audio.tobytes())
                if self.cancel_event.is_set():
                    raise Cancelled()
                if self.qwen_cfg.get("free_after"):
                    self._qwen_free()
                if play:
                    self._play_wav(temp_file)

            elif self.current_engine == "Piper":  # Piper (CPU)
                cfg = None
                if rate != 1.0:
                    try:
                        from piper import SynthesisConfig
                        cfg = SynthesisConfig(length_scale=1.0 / rate)
                    except Exception:
                        cfg = None

                # «Книга по голосам»: у каждой реплики свой Piper-голос
                pieces = []          # (голос|None, текст, номер фрагмента)
                for spk, seg_text, seg_fi in (_segs or [(None, text, None)]):
                    seg_text = (seg_text or "").strip()
                    if not seg_text:
                        continue
                    for pc in (self.split_text_chunks(seg_text, limit=240) or [seg_text]):
                        pieces.append((spk, pc, seg_fi))
                total = len(pieces)
                all_bytes = []
                plan = []            # (голос|None, байт) — границы кусков для громкости
                sr, ch = None, None
                for idx, (spk, piece, seg_fi) in enumerate(pieces):
                    if self.cancel_event.is_set():
                        raise Cancelled()
                    self._safe_ui(lambda i=idx, n=total: self.set_progress(
                        int(i * 95 / max(1, n)), f"Синтез {i + 1}/{n}"))
                    _p0 = len(all_bytes)     # потоковая озвучка: начало этого куска
                    voice_obj = self._piper_voice_for(spk) if spk else self.tts_voice
                    try:
                        gen = voice_obj.synthesize(piece, cfg) if cfg is not None else voice_obj.synthesize(piece)
                    except TypeError:
                        gen = voice_obj.synthesize(piece)
                        cfg = None
                    for chunk in gen:
                        if hasattr(chunk, 'audio_int16_bytes'):
                            all_bytes.append(chunk.audio_int16_bytes)
                            plan.append((spk, len(chunk.audio_int16_bytes), seg_fi))
                            if sr is None: sr, ch = chunk.sample_rate, chunk.sample_channels
                        elif hasattr(chunk, 'audio_float_array'):
                            a = (chunk.audio_float_array * 32767).astype(np.int16)
                            all_bytes.append(a.tobytes())
                            plan.append((spk, a.nbytes, seg_fi))
                            if sr is None: sr, ch = chunk.sample_rate, chunk.sample_channels
                    if idx < total - 1:  # естественная пауза между фрагментами
                        gap = np.zeros(int((sr or 22050) * 0.12), dtype=np.int16)
                        all_bytes.append(gap.tobytes())
                        plan.append((None, gap.nbytes, None))
                    self._seg_emit(idx, total,
                                   np.frombuffer(b"".join(all_bytes[_p0:]), dtype=np.int16),
                                   sr or 22050, ch or 1)

                if not all_bytes:
                    raise Exception("Piper не сгенерировал аудио")

                data = b"".join(all_bytes)
                # 🔊 громкость: сначала выравнивание по персонажам, ручные ползунки — поверх
                if self.book_mode and plan:
                    try:
                        ch_n = ch or 1
                        arr_all = np.frombuffer(data, dtype=np.int16).copy()
                        parts, meta, off = [], [], 0
                        for spk_i, blen, _fi in plan:
                            n = (blen // 2) // ch_n * ch_n
                            parts.append(arr_all[off:off + n])
                            off += n
                            meta.append((spk_i or "__gap__", None))
                        self._book_level_segments(parts, meta, sr)
                        # 💾 кэш по фрагментам: звук БЕЗ ползунков + метки кусков
                        _buf, _bufm = {}, {}
                        for _part, (_spk, _blen, _fi) in zip(parts, plan):
                            if _fi is None:
                                continue
                            _buf.setdefault(_fi, []).append(_part)
                            if _spk and not str(_spk).startswith("__"):
                                _bufm.setdefault(_fi, []).append([int(_part.size), _spk, None])
                        for _fi, _pp in _buf.items():
                            try:
                                _arr = np.concatenate(_pp)
                                _mk = _bufm.get(_fi) or []
                                if rate != 1.0 and cfg is None:
                                    _arr2 = self._stretch_int16(_arr, rate)
                                    _mk = self._book_marks_scaled(_mk, _arr.size, _arr2.size)
                                    _arr = _arr2
                                self._book_cache_save(_fi, _arr, sr, _mk)
                            except Exception as e:
                                print(f"⚠️ Кэш фрагмента {_fi + 1}: {e}")
                        for i, m in enumerate(meta):
                            if m[0] != "__gap__" and parts[i].size:
                                _fi = plan[i][2]
                                parts[i] = self._book_gain_of(
                                    m[0], None, parts[i],
                                    self._book_char(_fi) if _fi is not None else None)
                        data = np.concatenate(parts).astype(np.int16).tobytes()
                    except Exception as e:
                        print(f"⚠️ Громкость Piper: {e}")
                elif plan:
                    # обычный режим: громкость ВСЕГО голоса (ползунок в окне образца)
                    _vg = self._current_voice_gain()
                    if _vg:
                        try:
                            ch_n = ch or 1
                            arr_g = np.frombuffer(data, dtype=np.int16).copy()
                            n_g = (arr_g.size // ch_n) * ch_n
                            _arr = VoiceRecorderDialog._apply_gain(arr_g[:n_g], _vg)
                            if _vg > 0:
                                _arr = self._book_limit_peak(_arr)
                            data = _arr.tobytes()
                        except Exception as e:
                            print(f"⚠️ Громкость голоса (Piper): {e}")
                if rate != 1.0 and cfg is None:
                    arr = np.frombuffer(data, dtype=np.int16)
                    arr = self._stretch_int16(arr, rate)
                    data = arr.tobytes()
                if self.book_mode:      # защита от клиппинга — только в книжном режиме
                    try:
                        arr = self._book_limit_peak(np.frombuffer(data, dtype=np.int16))
                        data = arr.tobytes()
                    except Exception:
                        pass

                with wave.open(temp_file, 'wb') as f:
                    f.setnchannels(ch);
                    f.setsampwidth(2);
                    f.setframerate(sr)
                    f.writeframes(data)

                if self.cancel_event.is_set():
                    raise Cancelled()

                if play:
                    self._play_wav(temp_file)

            if self.cancel_event.is_set():
                raise Cancelled()

            self._last_audio = (orig_text, self.current_engine,
                                getattr(self, "_synth_voice_key", self.tts_combo.get()),
                                rate, temp_file)
            self._safe_ui(lambda p=temp_file: self._lib_attach_audio(p))
            # «Озвучить этот фрагмент»: звук уже в кэше — пересобираем книгу целиком
            _single = getattr(self, "_synth_book_single", None)
            if _single is not None and getattr(self, "book_mode", False):
                self._synth_book_single = None
                self._synth_book_partial = False
                self._safe_ui(lambda: self._book_build_from_cache(play=True, warn=False))
            elif getattr(self, "_synth_book_partial", False) and getattr(self, "book_mode", False):
                # досинтезировали недостающие — собираем книгу из кэша целиком
                self._synth_book_partial = False
                self._safe_ui(lambda: self._book_build_from_cache(play=True, warn=False))
            if getattr(self, "book_mode", False):
                self._safe_ui(self._book_render_view)      # обновить ▶ у озвученных
            self._safe_ui(lambda: self.set_progress(100, "Синтез завершён"))
            self.after(0, self.progress_bar.stop)
            return temp_file

        except Cancelled:
            print("⏹ Синтез отменён")
            self.after(0, self.progress_bar.stop)
            return None

        except Exception as e:
            msg = str(e)
            print(f"❌ Ошибка синтеза: {msg}")
            self.after(0, lambda: messagebox.showerror("Звук", msg))
            self.after(0, self.progress_bar.stop)
            return None


# ---- одна копия приложения (14.11.26, просьба Ярослава) ----
_SINGLETON_MUTEX = None


def _activate_existing_window():
    """Поднять на передний план уже открытое окно FAIR (заголовок ровно «FAIR»)."""
    try:
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        found = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def _cb(h, _l):
            if not user32.IsWindowVisible(h):
                return True
            title = ctypes.create_unicode_buffer(128)
            user32.GetWindowTextW(h, title, 128)
            if title.value in ("FAIR", APP_TITLE):
                found.append(h)
            return True

        user32.EnumWindows(_cb, 0)
        if not found:
            return False
        # Windows не даёт фоновому процессу просто взять фокус: поднимаем окно
        # через AttachThreadInput к потоку текущего foreground-окна (иначе
        # SetForegroundWindow молча игнорируется), затем SwitchToThisWindow.
        kernel32 = ctypes.windll.kernel32
        fg = user32.GetForegroundWindow()
        tid_fg = user32.GetWindowThreadProcessId(fg, None)
        tid_me = kernel32.GetCurrentThreadId()
        for h in found:
            user32.ShowWindow(h, 9)          # SW_RESTORE — развернуть, если свёрнуто
            attached = False
            if tid_fg and tid_fg != tid_me:
                attached = bool(user32.AttachThreadInput(tid_me, tid_fg, True))
            try:
                user32.BringWindowToTop(h)
                user32.SetForegroundWindow(h)
                user32.SwitchToThisWindow(h, True)
            finally:
                if attached:
                    user32.AttachThreadInput(tid_me, tid_fg, False)
        return True
    except Exception as e:
        print(f"⚠️ активация окна: {e}")
        return False


def ensure_single_instance(quiet=False):
    """Не даём запустить две копии FAIR: второй экземпляр поднимает окно первого,
    показывает сообщение и выходит. True — можно продолжать запуск.

    Имя мьютекса ОБЩЕЕ для dev- и установленной версии: они делят порт API 8756
    и видеопамять (модель ИИ/Vox), так что две копии ломают друг другу работу.
    quiet=True или FAIR_SILENT_SINGLETON=1 — без диалога (нужно автотестам:
    MessageBox заблокировал бы процесс до нажатия кнопки)."""
    global _SINGLETON_MUTEX
    if os.name != "nt":
        return True
    try:
        from ctypes import wintypes
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        handle = kernel32.CreateMutexW(None, True, "Local\\FAIR21_FreeAIReader_single")
        if not handle:
            return True
        if kernel32.GetLastError() != 183:        # ERROR_ALREADY_EXISTS
            _SINGLETON_MUTEX = handle             # держим до конца процесса
            return True
        kernel32.CloseHandle(handle)
        if os.environ.get("FAIR_SCALE_HANDOFF") == "1":
            # Смена масштаба: новая копия стартует, пока старая ещё на экране.
            # Мьютекс перехватим позже (_takeover_mutex), когда старая закроется.
            return True
        _activate_existing_window()
        if not (quiet or os.environ.get("FAIR_SILENT_SINGLETON") == "1"):
            ctypes.windll.user32.MessageBoxW(
                0,
                "FAIR уже запущен — окно программы открыто.\n"
                "FAIR is already running — its window has been brought to the front.",
                "FAIR", 0x40)                     # MB_ICONINFORMATION
        return False
    except Exception as e:
        print(f"⚠️ single instance: {e}")
        return True


if __name__ == "__main__":
    if not ensure_single_instance():
        sys.exit(0)          # вторая копия: окно первого уже поднято
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FAIR.FreeAIReader")
    except Exception:
        pass
    app = ModernTTSApp()
    app.mainloop()