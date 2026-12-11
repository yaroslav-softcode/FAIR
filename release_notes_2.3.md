# FAIR 2.3

## A reliability release: the voice engines now heal themselves

- **The “VoxCPM2: No module named 'transformers.models.llama'” error is fixed at the root.** The voice add-on could be left half-installed after a cancelled or interrupted `pip` run — the broken `transformers` package then shadowed the good built-in one. FAIR 2.3 detects a damaged package, moves it aside and keeps working on the built-in transformer; a fresh install now verifies `transformers.models.llama` before reporting success.
- **Interrupted installations are no longer permanent.** A marker is written while the add-on is being installed and cleared only when the final check passes. The next run cleans up the leftovers (keeping the already downloaded 2.4 GB `torch`) and installs the rest again.
- **One `transformers` version for both engines.** Vox used to pin 4.49 and Qwen 4.57 into the same folder, overwriting each other. Both now use 4.57.3, which VoxCPM2 supports.
- **Qwen installs are reversible.** The pinned packages are moved to a backup instead of being deleted; if `pip` fails or the install is cancelled, the previous working environment is restored.
- **Free-space checks before big downloads.** Vox needs about 10 GB, Qwen 10–20 GB; FAIR now refuses to start an install that cannot finish and tells you the exact number.
- **Installer warns about low disk space** (less than 3 GB free) before copying files.
- **Portable runtime insurance:** the CRT DLLs are copied next to the bundled Python of the add-on, so third-party wheels cannot fail on a missing `msvcp140.dll`.
- **Clearer error text:** if a damaged environment cannot be repaired automatically, FAIR explains what happened and offers a reinstall instead of showing a raw `transformers` traceback.

Everything from 2.2 is here: all 26 Alsu emotions, the Ryan voice, stress marks in “Books by voices”, the About window, interface scaling and the update button.

---

# FAIR 2.3 (русский)

## Выпуск надёжности: движки озвучки теперь лечат себя сами

- **Ошибка «VoxCPM2: No module named 'transformers.models.llama'» устранена в корне.** После отменённой или прерванной установки дополнения оставался недокачанный `transformers`, который перекрывал рабочий встроенный. FAIR 2.3 замечает повреждённый пакет, убирает его в сторону и продолжает работать на встроенном; установка теперь проверяет `transformers.models.llama` до того, как сообщить об успехе.
- **Прерванная установка больше не «залипает».** Пока идёт установка дополнения, пишется маркер, а снимается он только после успешной финальной проверки. При следующем запуске FAIR чистит остатки (сохраняя уже скачанный `torch` на 2,4 ГБ) и доставляет недостающее.
- **Одна версия `transformers` для обоих движков.** Vox ставил 4.49, Qwen — 4.57 в одну и ту же папку, и они перетирали друг друга. Теперь везде 4.57.3 — её VoxCPM2 поддерживает.
- **Установка Qwen стала обратимой.** Пинованные пакеты не удаляются, а уводятся в бэкап; если `pip` упал или установку отменили, прежняя рабочая среда возвращается на место.
- **Проверка свободного места перед большими загрузками.** Vox требует около 10 ГБ, Qwen — 10–20 ГБ; FAIR не начинает установку, которая не сможет завершиться, и называет точную цифру.
- **Установщик предупреждает о нехватке места** (меньше 3 ГБ свободно) до копирования файлов.
- **Страховка для переносимого рантайма:** CRT-DLL кладутся рядом с Python дополнения, чтобы сторонние wheel не падали из-за отсутствующего `msvcp140.dll`.
- **Понятный текст ошибки:** если повреждённую среду не удалось починить автоматически, FAIR объясняет причину и предлагает переустановку вместо сырого трейсбека `transformers`.

Всё из 2.2 на месте: 26 эмоций Алсу, голос Райана, ударения в «Книге по голосам», окно «О приложении», масштаб интерфейса и кнопка обновления.

## Первая загрузка стала видимой

- В мастере появилась карточка **«Скачивание»**: с первого нажатия видно, что именно качается, полосу прогресса, **проценты, скорость (МБ/с), сколько скачано и остаток времени**.
- У Vox отдельно и явно показывается **torch (2,4 ГБ)** — заголовок карточки меняется на «Vox · скачивается torch (2,4 ГБ)», под ним «1 008 / 2 400 МБ · 42% · 12,3 МБ/с · ~5 мин».
- Подсказки на шагах мастера говорят, что модели и движки скачиваются один раз, а прогресс — внизу окна.
- Те же проценты, скорость и остаток времени показываются при загрузке голосов Piper.
