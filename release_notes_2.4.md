# FAIR 2.4

## A new engine — OmniVoice — plus interface polish

- **OmniVoice engine** (optional, GPU, from 4.5 GB VRAM): a light 0.6B text-to-speech engine. Clone your voice from a 5–15 s sample, design a brand-new voice from a text description (gender, age, pitch, accent, whisper), 26 emotions (4 native tag types, the rest via emotional samples).
- Setting it up is one click: choosing “OmniVoice” in the engine switch opens the setup wizard, which installs the GPU environment if needed, its Python packages (~130 MB, PyPI) and downloads the public model k2-fsa/OmniVoice (~3.2 GB, Hugging Face). No account or token is required.
- The OmniVoice voice list shows every own voice with a WAV sample — including voices recorded for Vox/Qwen and by other programs — plus the “Auto” voice that picks a timbre itself.
- ⚙ OmniVoice settings: device (auto/GPU/CPU), precision (bf16/fp16/fp32), synthesis steps (16/24/32/48), language, free memory after speaking.
- “Design voice” dialogs for Vox and Qwen are 1.5× wider (660 px), and the Vox preset list grew to 60 voices (+20 new: Teacher, Doctor, Diplomat, Robot, Witch, Warrior, Princess, Pirate, Banker, Tour guide, Mom, Mischief, Athlete, Hipster, Spy, Commander, Sage, Quiz host, Snow Maiden, Female announcer).
- **▶ button next to the selected voice** (all engines: Piper, Vox, Qwen, OmniVoice): listen to the selected voice right from the list without changing the selection; for Piper a short phrase is spoken with the chosen voice.
- Cleaner main window: the “Length 10% 30% 50% 100% · Custom” panel and the whole row under the breadcrumbs are gone; the word/duration counter moved into the header, right after the character count (“71 зн.  10 слов · 0:05”).
- OmniVoice fixes: “Speak” no longer says “No voice is selected” when using your own voice; the dropdown popups in OmniVoice dialogs use the app palette (no grey); the redundant Download button was removed from OmniVoice settings.

Everything from 2.3 is here: self-healing voice environments, the single transformers 4.57.3, reversible Qwen installs, free-space checks, the disk-space warning in the installer, portable runtime CRT insurance, clearer error messages, the download card with percent/speed/time left, and all 2.2 features (26 Alsu emotions, the Ryan voice, stress marks, the About window, interface scaling, the update button).

---

# FAIR 2.4 (русский)

## Новый движок — OmniVoice — и полировка интерфейса

- **Движок OmniVoice** (опционально, видеокарта от 4,5 ГБ видеопамяти): лёгкий TTS-движок 0.6B. Клон голоса по образцу 5–15 с, дизайн голоса по текстовому описанию (пол, возраст, высота, акцент, шёпот), 26 эмоций (4 — родными тегами, остальные — образцами эмоций).
- Установка в один клик: при выборе «OmniVoice» в переключателе движков открывается мастер — он при необходимости ставит GPU-среду, пакеты движка (≈130 МБ, PyPI) и скачивает публичную модель k2-fsa/OmniVoice (≈3,2 ГБ, Hugging Face). Аккаунт и токен не нужны.
- В списке голосов OmniVoice — все свои голоса с WAV-образцом (включая записанные для Vox/Qwen и другими программами) и голос «Авто», который сам выбирает тембр.
- ⚙ Настройки OmniVoice: устройство (авто/GPU/CPU), точность (bf16/fp16/fp32), шаги синтеза (16/24/32/48), язык, освобождение памяти после озвучки.
- Окна «✨ Дизайн голоса» у Vox и Qwen стали в 1,5 раза шире (660 px), список пресетов Vox вырос до 60 голосов (+20 новых: Учительница, Доктор, Дипломат, Робот, Ведьма, Богатырь, Царевна, Пират, Банкир, Экскурсовод, Мама, Озорница, Спортсмен, Хипстер, Шпион, Командир, Мудрец, Ведущий шоу, Снегурочка, Женский диктор).
- **Кнопка ▶ рядом с выбранным голосом** (все движки: Piper, Vox, Qwen, OmniVoice): послушать выбранный голос прямо из списка, не меняя выбор; для Piper выбранным голосом произносится короткая фраза.
- Чище главное окно: панель «Длина 10% 30% 50% 100% · Своя» и вся строка под хлебными крошками убраны; счётчик слов и длительности переехал в шапку — сразу за количеством знаков («71 зн.  10 слов · 0:05»).
- Исправления OmniVoice: «Озвучить» больше не пишет «Голос не выбран» при своём голосе; выпадающие списки в диалогах OmniVoice — в палитре приложения (не серые); из настроек OmniVoice убрана лишняя кнопка «Скачать».

Всё из 2.3 на месте: самолечение сред движков, единый transformers 4.57.3, обратимая установка Qwen, проверка свободного места, предупреждение установщика о нехватке диска, страховка CRT для переносимого рантайма, понятные ошибки, карточка скачивания с процентами/скоростью/остатком времени и всё из 2.2 (26 эмоций Алсу, голос Райана, ударения, окно «О приложении», масштаб интерфейса, кнопка обновления).
