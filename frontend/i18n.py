"""Модуль локализации интерфейса LawLight AI Privacy Guard (Русский / Қазақша / English)."""

from typing import Tuple

try:
    from backend.ml_core.legal_bases import LEGAL_BASES as _RU_LEGAL_BASES
except ImportError:
    from ml_core.legal_bases import LEGAL_BASES as _RU_LEGAL_BASES

LANGUAGES = {
    "ru": "🇷🇺 Русский",
    "kk": "🇰🇿 Қазақша",
    "en": "🇬🇧 English",
}

RISK_LABELS = {
    "ru": {
        "Критичный": "Критичный",
        "Высокий": "Высокий",
        "Средний": "Средний",
        "Низкий": "Низкий",
    },
    "kk": {
        "Критичный": "Сыни",
        "Высокий": "Жоғары",
        "Средний": "Орташа",
        "Низкий": "Төмен",
    },
    "en": {
        "Критичный": "Critical",
        "Высокий": "High",
        "Средний": "Medium",
        "Низкий": "Low",
    },
}

TRANSLATIONS = {
    "ru": {
        "operator_label": "👤 Оператор (для отчёта ИБ)",
        "operator_default": "Оператор",
        "sidebar_intro": "**AI Privacy Guard** — локальный privacy-слой между пользователем и генеративным ИИ (ChatGPT, Claude и др.).",
        "sidebar_legal_md": """### ⚖️ Правовое соответствие (Законодательство РК):
- **ст. 21 Конституции РК** — тайна личной жизни, переписки и телефонных переговоров.
- **ст. 114 Гражданского кодекса РК** — охрана тайны личной жизни.
- **Цифровой кодекс РК** (ст. 4, 5, 16, 20, 21, 41, 43):
  - *ст. 21* — защита идентификационных записей как нематериальных благ
  - *ст. 41* — право на удаление, анонимизацию и ограничение обработки
- **Закон РК «О персональных данных и их защите»**:
  - *ст. 6* — категории идентификаторов
  - *ст. 7 п. 8* — запрет несанкционированного сбора ПД для обучения ИИ
  - *ст. 8* — регламент согласия и его отзыв
  - *ст. 11* — конфиденциальность данных ограниченного доступа
  - *ст. 16* — запрет трансграничной передачи ПД без согласия
  - *ст. 17* — режим обезличивания данных
  - *ст. 23-2* — фиксация инцидентов в Реестре нарушений безопасности ПД
- **Закон РК «Об искусственном интеллекте»**:
  - *ст. 17 п. 2* — классификация как система низкой автономности (Human-in-the-loop)""",
        "sidebar_local_info": "🔒 Все документы обрабатываются в локальном контуре. Исходные тексты и таблица демаскирования хранятся только в памяти вашей сессии.",
        "app_title": "🛡️ AI Privacy Guard (LawLight)",
        "app_caption": "Предотвращение несанкционированной утечки персональных данных во внешние генеративные сервисы",
        "tab_file": "📁 Загрузить файл (PDF / DOCX / TXT / Скан)",
        "tab_paste": "📋 Вставить текст напрямую",
        "file_uploader_label": "Выберите документ",
        "file_uploader_help": "Поддерживаются договоры, иски, таблицы DOCX, PDF и сканы (при наличии Tesseract OCR)",
        "btn_upload": "🚀 Извлечь текст и запустить Privacy-анализ",
        "spinner_upload": "Извлечение текста и NLP-анализ на соответствие Закону РК...",
        "upload_success": "Документ обработан! Обнаружено сущностей: {count}",
        "paste_label": "Вставьте текст договора или запроса сюда:",
        "paste_placeholder": "ТОО МФО... БИН... ФИО... ИИН...",
        "btn_paste": "🔍 Проанализировать текст",
        "spinner_paste": "NLP-анализ текста...",
        "paste_success": "Анализ завершён! Обнаружено сущностей: {count}",
        "paste_empty_warn": "Пожалуйста, введите текст для анализа.",
        "ocr_used_info": "🔎 Обнаружен скан-документ: текст извлечён с помощью локального Tesseract OCR.",
        "ocr_missing_warning": "Загруженный документ является сканом или изображением без текстового слоя, а движок Tesseract OCR не установлен в системе. Распознайте файл или загрузите DOCX/TXT.",
        "metric_crit": "🔴 Критический риск (ИИН/Паспорт/Карта)",
        "metric_high": "🟠 Высокий риск (ФИО/Конф.)",
        "metric_med": "🟡 Средний риск (Тел/Email/Адрес/IBAN/Авто)",
        "metric_low": "🟢 Низкий риск (БИН/Организации/Города)",
        "orig_subheader": "📄 Исходный текст документа",
        "orig_text_label": "Оригинальный контент",
        "pdl_subheader": "⚖️ Privacy Decision Layer",
        "pdl_desc": "Проверьте найденные идентификаторы и выберите режим маскирования:",
        "no_entities_ok": "✅ Персональные данные ограниченного доступа не найдены.",
        "col_num": "№",
        "col_value": "Значение",
        "col_category": "Категория",
        "col_risk": "Уровень риска",
        "col_action": "Действие",
        "col_action_help": "mask — заменить на безопасный токен, keep — оставить в оригинале",
        "col_legal": "Правовое основание",
        "col_legal_hdr": "Правовое основание (Законы РК)",
        "col_rec": "Рекомендация",
        "manual_expander": "➕ Добавить сущность вручную (если NLP пропустил)",
        "manual_input": "Точный фрагмент текста для скрытия",
        "manual_category": "Категория",
        "manual_btn": "Добавить в таблицу",
        "manual_added": "Добавлено вхождений: {count}",
        "manual_not_found": "Фрагмент не найден в тексте или уже включён в таблицу.",
        "btn_mask": "🛡️ Сформировать безопасную версию (Обезличить)",
        "spinner_mask": "Контекстное маскирование...",
        "mask_success": "Безопасная версия готова к отправке в ИИ!",
        "results_header": "✅ Результаты обработки",
        "safe_text_subheader": "🤖 Безопасный текст для передачи в ChatGPT / Claude",
        "safe_text_label": "Скопируйте этот текст в промпт внешнего LLM",
        "btn_dl_txt": "📥 Скачать безопасный текст (.txt)",
        "btn_dl_docx": "📄 Скачать обезличенный DOCX",
        "audit_subheader": "📋 Privacy Audit Report",
        "audit_caption": "Отчет для службы информационной безопасности (ст. 16, 17, 23-2 Закона РК «О ПД»)",
        "btn_dl_md": "📑 Отчет (.md)",
        "btn_dl_json": "🧾 Отчет (.json)",
        "unmask_subheader": "🔄 Обратное демаскирование (ответ от ChatGPT / Claude)",
        "unmask_caption": "Вставьте ответ внешнего ИИ, содержащий токены вида `[Заказчик_1]`, `[ИИН_1]` — система вернёт реальные данные локально в браузере.",
        "mapping_expander": "🔑 Локальная таблица соответствий текущей сессии",
        "col_token": "Токен",
        "col_original": "Исходное значение",
        "llm_input_label": "Ответ от внешнего ИИ с токенами:",
        "llm_input_placeholder": "Например: [Заказчик_1] обязан уведомить [Водитель_1] по телефону [Телефон_1]...",
        "btn_unmask": "🔓 Восстановить реальные данные",
        "unmasked_label": "Восстановленный итоговый текст:",
        "btn_dl_unmasked": "📥 Скачать восстановленный ответ (.txt)",
        "log_expander": "📜 Журнал аудита (локальная история без сохранения ПД)",
        "log_empty": "Журнал пока пуст. Записи появятся после первого обезличивания документа.",
        "log_col_timestamp": "Дата и время",
        "log_col_operator": "Оператор",
        "log_col_doc": "Документ",
        "log_col_compliant": "Соответствие",
        "log_col_total": "Всего",
        "log_col_masked": "Обезличено",
        "log_col_crit_unmasked": "Крит. не скрыто",
        "log_col_high_unmasked": "Высок. не скрыто",
        "demo_bar_label": "⚡ Быстрый старт — загрузить пример договора для проверки:",
        "btn_demo_ru": "🇷🇺 Демо-договор (RU)",
        "btn_demo_kz": "🇰🇿 Үлгі шарт (KZ)",
        "btn_demo_en": "🇬🇧 AIFC Contract (EN)",
        "demo_loaded": "Загружен демо-договор! Обнаружено сущностей: {count}",
        "view_highlighted": "🎨 С подсветкой ПД",
        "view_plain": "📝 Обычный текст",
        "legend_crit": "Критичный",
        "legend_high": "Высокий",
        "legend_med": "Средний",
        "legend_low": "Низкий",
        "safe_tab_copy": "📋 Копировать в 1 клик",
        "safe_tab_edit": "📝 Просмотр текста",
        "safe_copy_hint": "Нажмите иконку копирования в правом верхнем углу блока ниже:",
        "unmasked_tab_copy": "📋 Копировать в 1 клик",
        "unmasked_tab_edit": "📝 Просмотр текста",
        "main_tab_workspace": "🛡️ Рабочая область",
        "main_tab_tutorial": "📖 Инструкция (Туториал)",
        "tut_title": "📖 Как пользоваться LawLight — AI Privacy Guard",
        "tut_intro": "Пошаговое руководство по безопасному обезличиванию договоров и документов перед отправкой в ChatGPT, Claude и другие внешние ИИ в соответствии с законодательством Республики Казахстан.",
        "tut_s1_title": "Шаг 1. Выберите язык и загрузите документ",
        "tut_s1_body": (
            "1. В боковой панели выберите язык интерфейса (**Русский / Қазақша / English**) и при необходимости укажите имя оператора для аудита ИБ.\n"
            "2. Нажмите одну из кнопок **быстрого старта (Демо-договор RU / KZ / EN)**, чтобы сразу проверить сервис, **либо** загрузите свой файл (`.pdf`, `.docx`, `.txt`, скан/изображение `.png`/`.jpg`) или вставьте текст вручную.\n"
            "3. Нажмите **«Извлечь текст и запустить Privacy-анализ»**."
        ),
        "tut_s1_caption": "Главный экран: выбор языка, правовая база РК, кнопки демо-договоров и загрузка документа",
        "tut_s2_title": "Шаг 2. Проверьте подсветку ПД и Privacy Decision Layer",
        "tut_s2_body": (
            "1. Система автоматически найдёт 11 категорий данных (ФИО, ИИН/БИН с проверкой контрольного разряда, паспорта, карты по алгоритму Луна, госномера авто, IBAN, телефоны, email, адреса).\n"
            "2. Слева текст отображается **с цветной подсветкой по уровню риска** (красный — критичный, оранжевый — высокий, жёлтый — средний, зелёный — низкий).\n"
            "3. Справа в таблице **Privacy Decision Layer** вы можете переключить действие (`mask` — скрыть / `keep` — оставить) или раскрыть **«➕ Добавить сущность вручную»**, если нужно скрыть редкий фрагмент."
        ),
        "tut_s2_caption": "Анализ: счётчики рисков, цветная подсветка в тексте и таблица Privacy Decision Layer",
        "tut_s3_title": "Шаг 3. Обезличьте документ и сохраните аудит-отчёт",
        "tut_s3_body": (
            "1. Нажмите **«🛡️ Сформировать безопасную версию (Обезличить)»** — данные заменятся на контекстные роли (`[Заказчик_1]`, `[Водитель_1]`, `[ИИН_1]`), чтобы ИИ сохранял смысл договора.\n"
            "2. На вкладке **«📋 Копировать в 1 клик»** скопируйте безопасный текст и вставьте его в ChatGPT / Claude, либо скачайте `.txt` / обезличенный `.docx` (таблицы реквизитов сохраняются!).\n"
            "3. Справа сформируется честный **Privacy Audit Report** — его можно скачать в `.md` или `.json` для службы информационной безопасности."
        ),
        "tut_s3_caption": "Результат: безопасный текст для ИИ, скачивание .txt/.docx и отчёт Privacy Audit Report",
        "tut_s4_title": "Шаг 4. Восстановите реальные данные в ответе ИИ (Обратное демаскирование)",
        "tut_s4_body": (
            "1. Когда ChatGPT или Claude вернёт юридический разбор или правки с токенами вида `[Заказчик_1]`, `[ИИН_1]`, вставьте этот ответ в блок **«🔄 Обратное демаскирование»**.\n"
            "2. Нажмите **«🔓 Восстановить реальные данные»** — сервис локально в вашем браузере подставит настоящие имена, ИИН, карты и номера обратно.\n"
            "3. Готовый документ можно скопировать в 1 клик или скачать в `.txt`."
        ),
        "tut_s4_caption": "Обратное демаскирование: восстановление реальных ФИО и реквизитов из ответа внешнего ИИ",
        "tut_tips_title": "💡 Полезные советы и гарантии безопасности",
        "tut_tips_body": (
            "- **Zero-Trust локальная сессия:** таблица соответствий хранится только в оперативной памяти вашей текущей сессии браузера.\n"
            "- **Чистый журнал аудита:** локальная история фиксирует лишь время, имя документа и счётчики (никакие реальные ФИО или ИИН в журнал не попадают).\n"
            "- **Склонения ФИО связываются автоматически:** *Иманалиев Касым Муратович*, *Иманалиеву Касыму* и *Иманалиев К.М.* получат один общий токен, а разные люди *Иванов А.А.* и *Иванов Б.Б.* — разные.\n"
            "- **БИН юрлица:** определяется отдельно от ИИН и по умолчанию имеет действие `keep`, так как является публичным реквизитом компании (ст. 16, 20 Цифрового кодекса РК)."
        ),
    },
    "kk": {
        "operator_label": "👤 Оператор (АҚ есебі үшін)",
        "operator_default": "Оператор",
        "sidebar_intro": "**AI Privacy Guard** — пайдаланушы мен генеративті ЖИ (ChatGPT, Claude және т.б.) арасындағы жергілікті privacy-қабат.",
        "sidebar_legal_md": """### ⚖️ Құқықтық сәйкестік (ҚР Заңнамасы):
- **ҚР Конституциясының 21-бабы** — жеке өмірге қол сұғылмаушылық, хат жазысу мен телефон сөйлесулерінің құпиясы.
- **ҚР Азаматтық кодексінің 114-бабы** — жеке өмір құпиясын қорғау.
- **ҚР Цифрлық кодексі** (4, 5, 16, 20, 21, 41, 43-баптар):
  - *21-бап* — сәйкестендіру цифрлық жазбаларын материалдық емес игілік ретінде қорғау
  - *41-бап* — өшіру, иесіздендіру және өңдеуді шектеу құқығы
- **«Дербес деректер және оларды қорғау туралы» ҚР Заңы**:
  - *6-бап* — сәйкестендіргіштер санаттары
  - *7-бап 8-т.* — ЖИ оқыту үшін дербес деректерді рұқсатсыз жинауға тыйым салу
  - *8-бап* — келісім беру және оны кері қайтарып алу тәртібі
  - *11-бап* — қолжетімділігі шектеулі деректердің құпиялылығы
  - *16-бап* — келісімсіз дербес деректерді трансшекаралық беруге тыйым
  - *17-бап* — деректерді иесіздендіру режимі
  - *23-2-бап* — дербес деректер қауіпсіздігін бұзу тізілімінде тіркеу
- **«Жасанды интеллект туралы» ҚР Заңы**:
  - *17-бап 2-т.* — дербестігі төмен жүйе ретінде жіктеу (Human-in-the-loop)""",
        "sidebar_local_info": "🔒 Барлық құжаттар жергілікті контурда өңделеді. Бастапқы мәтіндер мен кері қалпына келтіру кестесі тек сессия жадында сақталады.",
        "app_title": "🛡️ AI Privacy Guard (LawLight)",
        "app_caption": "Сыртқы генеративті сервистерге дербес деректердің рұқсатсыз таралуын болдырмау",
        "tab_file": "📁 Файл жүктеу (PDF / DOCX / TXT / Скан)",
        "tab_paste": "📋 Мәтінді тікелей енгізу",
        "file_uploader_label": "Құжатты таңдаңыз",
        "file_uploader_help": "Шарттар, талап-арыздар, DOCX кестелері, PDF және скан-құжаттар (Tesseract OCR болғанда) қолдау табады",
        "btn_upload": "🚀 Мәтінді шығару және Privacy-талдауды бастау",
        "spinner_upload": "Мәтінді шығару және ҚР Заңына сәйкес NLP-талдау...",
        "upload_success": "Құжат өңделді! Анықталған нысандар: {count}",
        "paste_label": "Шарт немесе сұраным мәтінін осы жерге қойыңыз:",
        "paste_placeholder": "ЖШС... БСН... Аты-жөні... ЖСН...",
        "btn_paste": "🔍 Мәтінді талдау",
        "spinner_paste": "Мәтінді NLP-талдау...",
        "paste_success": "Талдау аяқталды! Анықталған нысандар: {count}",
        "paste_empty_warn": "Талдау үшін мәтін енгізіңіз.",
        "ocr_used_info": "🔎 Скан-құжат анықталды: мәтін жергілікті Tesseract OCR арқылы шығарылды.",
        "ocr_missing_warning": "Жүктелген құжат — мәтіндік қабаты жоқ скан немесе сурет, ал жүйеде Tesseract OCR орнатылмаған. Файлды танып немесе DOCX/TXT жүктеңіз.",
        "metric_crit": "🔴 Сыни тәуекел (ЖСН/Құжат/Карта)",
        "metric_high": "🟠 Жоғары тәуекел (Аты-жөні/Құпия)",
        "metric_med": "🟡 Орташа тәуекел (Тел/Email/Мекенжай/IBAN/Авто)",
        "metric_low": "🟢 Төмен тәуекел (БСН/Ұйымдар/Қалалар)",
        "orig_subheader": "📄 Құжаттың бастапқы мәтіні",
        "orig_text_label": "Түпнұсқа мазмұны",
        "pdl_subheader": "⚖️ Privacy Decision Layer",
        "pdl_desc": "Табылған сәйкестендіргіштерді тексеріп, бүркемелеу режимін таңдаңыз:",
        "no_entities_ok": "✅ Қолжетімділігі шектеулі дербес деректер табылған жоқ.",
        "col_num": "№",
        "col_value": "Мәні",
        "col_category": "Санаты",
        "col_risk": "Тәуекел деңгейі",
        "col_action": "Әрекет",
        "col_action_help": "mask — қауіпсіз токенге ауыстыру, keep — түпнұсқада қалдыру",
        "col_legal": "Құқықтық негіздеме",
        "col_legal_hdr": "Құқықтық негіздеме (ҚР Заңдары)",
        "col_rec": "Ұсыныс",
        "manual_expander": "➕ Нысанды қолмен қосу (NLP өткізіп алса)",
        "manual_input": "Жасырылатын мәтіннің нақты үзіндісі",
        "manual_category": "Санаты",
        "manual_btn": "Кестеге қосу",
        "manual_added": "Қосылған кездесулер саны: {count}",
        "manual_not_found": "Үзінді мәтінде табылмады немесе кестеде бар.",
        "btn_mask": "🛡️ Қауіпсіз нұсқаны жасау (Иесіздендіру)",
        "spinner_mask": "Контекстік бүркемелеу...",
        "mask_success": "Қауіпсіз нұсқа ЖИ-ге жіберуге дайын!",
        "results_header": "✅ Өңдеу нәтижелері",
        "safe_text_subheader": "🤖 ChatGPT / Claude-қа жіберуге арналған қауіпсіз мәтін",
        "safe_text_label": "Осы мәтінді сыртқы LLM промптына көшіріңіз",
        "btn_dl_txt": "📥 Қауіпсіз мәтінді жүктеу (.txt)",
        "btn_dl_docx": "📄 Иесіздендірілген DOCX жүктеу",
        "audit_subheader": "📋 Privacy Audit Report",
        "audit_caption": "Ақпараттық қауіпсіздік қызметіне арналған есеп («Дербес деректер туралы» ҚР Заңы 16, 17, 23-2-б.)",
        "btn_dl_md": "📑 Есеп (.md)",
        "btn_dl_json": "🧾 Есеп (.json)",
        "unmask_subheader": "🔄 Кері қалпына келтіру (ChatGPT / Claude жауабы)",
        "unmask_caption": "`[Заказчик_1]`, `[ИИН_1]` сияқты токендері бар ЖИ жауабын қойыңыз — жүйе нақты деректерді браузерде жергілікті түрде қайтарады.",
        "mapping_expander": "🔑 Ағымдағы сессияның сәйкестік кестесі",
        "col_token": "Токен",
        "col_original": "Бастапқы мәні",
        "llm_input_label": "Токендері бар сыртқы ЖИ жауабы:",
        "llm_input_placeholder": "Мысалы: [Заказчик_1] [Водитель_1] тұлғасына [Телефон_1] нөмірі бойынша хабарлауы тиіс...",
        "btn_unmask": "🔓 Нақты деректерді қалпына келтіру",
        "unmasked_label": "Қалпына келтірілген қорытынды мәтін:",
        "btn_dl_unmasked": "📥 Қалпына келтірілген жауапты жүктеу (.txt)",
        "log_expander": "📜 Аудит журналы (дербес деректерсіз жергілікті тарих)",
        "log_empty": "Журнал әзірге бос. Жазбалар құжатты алғаш рет иесіздендіргеннен кейін пайда болады.",
        "log_col_timestamp": "Күні мен уақыты",
        "log_col_operator": "Оператор",
        "log_col_doc": "Құжат",
        "log_col_compliant": "Сәйкестік",
        "log_col_total": "Барлығы",
        "log_col_masked": "Иесіздендірілді",
        "log_col_crit_unmasked": "Сыни ашық",
        "log_col_high_unmasked": "Жоғары ашық",
        "demo_bar_label": "⚡ Жылдам бастау — тексеру үшін үлгі шартты жүктеу:",
        "btn_demo_ru": "🇷🇺 Демо-шарт (RU)",
        "btn_demo_kz": "🇰🇿 Үлгі шарт (KZ)",
        "btn_demo_en": "🇬🇧 AIFC Шарт (EN)",
        "demo_loaded": "Үлгі шарт жүктелді! Анықталған нысандар: {count}",
        "view_highlighted": "🎨 ДД түспен белгіленген",
        "view_plain": "📝 Қарапайым мәтін",
        "legend_crit": "Сыни",
        "legend_high": "Жоғары",
        "legend_med": "Орташа",
        "legend_low": "Төмен",
        "safe_tab_copy": "📋 1 басу арқылы көшіру",
        "safe_tab_edit": "📝 Мәтінді қарау",
        "safe_copy_hint": "Төмендегі блоктың оң жақ жоғарғы бұрышындағы көшіру белгісін басыңыз:",
        "unmasked_tab_copy": "📋 1 басу арқылы көшіру",
        "unmasked_tab_edit": "📝 Мәтінді қарау",
        "main_tab_workspace": "🛡️ Жұмыс аймағы",
        "main_tab_tutorial": "📖 Нұсқаулық (Туториал)",
        "tut_title": "📖 LawLight — AI Privacy Guard қолдану жөніндегі нұсқаулық",
        "tut_intro": "Қазақстан Республикасының заңнамасына сәйкес ChatGPT, Claude және басқа сыртқы ЖИ-ге жібермес бұрын шарттар мен құжаттарды қауіпсіз иесіздендіру бойынша қадамдық нұсқаулық.",
        "tut_s1_title": "1-қадам. Тілді таңдап, құжатты жүктеңіз",
        "tut_s1_body": (
            "1. Бүйірлік панельде интерфейс тілін (**Русский / Қазақша / English**) таңдаңыз және қажет болса АҚ аудиті үшін оператор атын көрсетіңіз.\n"
            "2. Сервисті бірден тексеру үшін **жылдам бастау (Демо-шарт RU / KZ / EN)** батырмаларының бірін басыңыз **немесе** өз файлыңызды (`.pdf`, `.docx`, `.txt`, скан `.png`/`.jpg`) жүктеңіз, я болмаса мәтінді қолмен қойыңыз.\n"
            "3. **«Мәтінді шығару және Privacy-талдауды бастау»** батырмасын басыңыз."
        ),
        "tut_s1_caption": "Негізгі экран: тілді таңдау, ҚР құқықтық базасы, демо-шарттар және құжат жүктеу",
        "tut_s2_title": "2-қадам. Түспен белгіленген ДД және Privacy Decision Layer кестесін тексеріңіз",
        "tut_s2_body": (
            "1. Жүйе деректердің 11 санатын (аты-жөні, бақылау разряды тексерілетін ЖСН/БСН, жеке куәлік, Луна алгоритмі бойынша банк картасы, авто нөмірлері, IBAN, телефон, email, мекенжай) автоматты түрде табады.\n"
            "2. Сол жақта мәтін **тәуекел деңгейі бойынша түсті белгілеумен** көрсетіледі (қызыл — сыни, қызғылт сары — жоғары, сары — орташа, жасыл — төмен).\n"
            "3. Оң жақтағы **Privacy Decision Layer** кестесінде әрекетті ауыстыра аласыз (`mask` — жасыру / `keep` — қалдыру) немесе сирек үзіндіні жасыру үшін **«➕ Нысанды қолмен қосу»** бөлімін қолданыңыз."
        ),
        "tut_s2_caption": "Талдау: тәуекел есептегіштері, мәтіндегі түсті белгілеу және Privacy Decision Layer кестесі",
        "tut_s3_title": "3-қадам. Құжатты иесіздендіріп, аудит-есепті сақтаңыз",
        "tut_s3_body": (
            "1. **«🛡️ Қауіпсіз нұсқаны жасау (Иесіздендіру)»** батырмасын басыңыз — ЖИ шарт мағынасын жоғалтпауы үшін деректер контекстік рөлдерге (`[Заказчик_1]`, `[Водитель_1]`, `[ИИН_1]`) ауыстырылады.\n"
            "2. **«📋 1 басу арқылы көшіру»** қойындысынан қауіпсіз мәтінді көшіріп ChatGPT / Claude-қа қойыңыз, немесе `.txt` / иесіздендірілген `.docx` жүктеп алыңыз (деректемелер кестесі сақталады!).\n"
            "3. Оң жақта ақпараттық қауіпсіздік қызметі үшін шынайы **Privacy Audit Report** жасалады — оны `.md` немесе `.json` форматында жүктеуге болады."
        ),
        "tut_s3_caption": "Нәтиже: ЖИ-ге арналған қауіпсіз мәтін, .txt/.docx жүктеу және Privacy Audit Report есебі",
        "tut_s4_title": "4-қадам. ЖИ жауабындағы нақты деректерді қалпына келтіріңіз (Кері қалпына келтіру)",
        "tut_s4_body": (
            "1. ChatGPT немесе Claude `[Заказчик_1]`, `[ИИН_1]` сияқты токендері бар заңды талдауды қайтарғанда, сол жауапты **«🔄 Кері қалпына келтіру»** блогына қойыңыз.\n"
            "2. **«🔓 Нақты деректерді қалпына келтіру»** батырмасын басыңыз — сервис браузерде жергілікті түрде нақты есімдер мен ЖСН/карта деректерін орнына қояды.\n"
            "3. Дайын құжатты 1 басумен көшіруге немесе `.txt` форматында жүктеуге болады."
        ),
        "tut_s4_caption": "Кері қалпына келтіру: сыртқы ЖИ жауабынан нақты деректерді қайта орнату",
        "tut_tips_title": "💡 Пайдалы кеңестер және қауіпсіздік кепілдіктері",
        "tut_tips_body": (
            "- **Zero-Trust жергілікті сессия:** сәйкестік кестесі тек ағымдағы браузер сессиясының жедел жадында сақталады.\n"
            "- **Таза аудит журналы:** жергілікті тарих тек уақытты, құжат атауын және санауыштарды тіркейді (нақты Аты-жөні немесе ЖСН сақталмайды).\n"
            "- **Септік жалғаулары автоматты байланысады:** бір адамның түрлі септіктегі атаулары ортақ бір токен алады, ал әртүрлі аттас тұлғалар (`Иванов А.А.` және `Иванов Б.Б.`) бөлек токенделеді.\n"
            "- **Заңды тұлғаның БСН-і:** ЖСН-нен бөлек анықталады және ашық компания деректемесі болғандықтан әдепкі бойынша `keep` күйінде қалады (ҚР Цифрлық кодексі 16, 20-б.)."
        ),
    },
    "en": {
        "operator_label": "👤 Operator (for InfoSec audit)",
        "operator_default": "Operator",
        "sidebar_intro": "**AI Privacy Guard** — a local privacy layer between the user and generative AI (ChatGPT, Claude, etc.).",
        "sidebar_legal_md": """### ⚖️ Legal Compliance (Republic of Kazakhstan):
- **Art. 21 Constitution of the RK** — right to privacy, secrecy of correspondence and telephone conversations.
- **Art. 114 Civil Code of the RK** — protection of private life secrecy.
- **Digital Code of the RK** (Arts. 4, 5, 16, 20, 21, 41, 43):
  - *Art. 21* — protection of digital identification records as intangible benefits
  - *Art. 41* — right to erasure, anonymization and restriction of processing
- **Law of the RK "On Personal Data and Their Protection"**:
  - *Art. 6* — categories of personal identifiers
  - *Art. 7 para. 8* — ban on unauthorized collection of PD for AI model training
  - *Art. 8* — consent and withdrawal procedure
  - *Art. 11* — confidentiality of restricted-access personal data
  - *Art. 16* — ban on cross-border PD transfer without consent
  - *Art. 17* — depersonalization (anonymization) regime
  - *Art. 23-2* — logging incidents in the Personal Data Security Breach Registry
- **Law of the RK "On Artificial Intelligence"**:
  - *Art. 17 para. 2* — classification as a low-autonomy system (Human-in-the-loop)""",
        "sidebar_local_info": "🔒 All documents are processed locally. Original texts and the unmasking mapping remain strictly in your session memory.",
        "app_title": "🛡️ AI Privacy Guard (LawLight)",
        "app_caption": "Preventing unauthorized personal data leakage into external generative AI services",
        "tab_file": "📁 Upload file (PDF / DOCX / TXT / Scan)",
        "tab_paste": "📋 Paste text directly",
        "file_uploader_label": "Choose a document",
        "file_uploader_help": "Supports contracts, claims, DOCX tables, PDFs, and scanned images (with Tesseract OCR)",
        "btn_upload": "🚀 Extract text & run Privacy Analysis",
        "spinner_upload": "Extracting text and running NLP analysis under RK law...",
        "upload_success": "Document processed! Entities detected: {count}",
        "paste_label": "Paste contract or prompt text here:",
        "paste_placeholder": "LLP... BIN... Full Name... IIN...",
        "btn_paste": "🔍 Analyze text",
        "spinner_paste": "Running NLP analysis...",
        "paste_success": "Analysis complete! Entities detected: {count}",
        "paste_empty_warn": "Please enter text to analyze.",
        "ocr_used_info": "🔎 Scanned document detected: text extracted using local Tesseract OCR.",
        "ocr_missing_warning": "The uploaded file is a scan/image without a text layer and Tesseract OCR is not installed in this environment. Please run OCR first or upload DOCX/TXT.",
        "metric_crit": "🔴 Critical Risk (IIN/Passport/Card)",
        "metric_high": "🟠 High Risk (Full Name/Conf.)",
        "metric_med": "🟡 Medium Risk (Phone/Email/Address/IBAN/Plate)",
        "metric_low": "🟢 Low Risk (BIN/Organizations/Cities)",
        "orig_subheader": "📄 Original Document Text",
        "orig_text_label": "Original content",
        "pdl_subheader": "⚖️ Privacy Decision Layer",
        "pdl_desc": "Review detected identifiers and choose the masking action:",
        "no_entities_ok": "✅ No restricted-access personal data detected.",
        "col_num": "#",
        "col_value": "Value",
        "col_category": "Category",
        "col_risk": "Risk Level",
        "col_action": "Action",
        "col_action_help": "mask — replace with a safe token, keep — leave original value",
        "col_legal": "Legal Basis",
        "col_legal_hdr": "Legal Basis (RK Legislation)",
        "col_rec": "Recommendation",
        "manual_expander": "➕ Add entity manually (if missed by NLP)",
        "manual_input": "Exact text fragment to hide",
        "manual_category": "Category",
        "manual_btn": "Add to table",
        "manual_added": "Occurrences added: {count}",
        "manual_not_found": "Fragment not found in text or already included in the table.",
        "btn_mask": "🛡️ Generate Safe Version (Depersonalize)",
        "spinner_mask": "Applying contextual masking...",
        "mask_success": "Safe version is ready to send to AI!",
        "results_header": "✅ Processing Results",
        "safe_text_subheader": "🤖 Safe Text for ChatGPT / Claude",
        "safe_text_label": "Copy this text into your external LLM prompt",
        "btn_dl_txt": "📥 Download safe text (.txt)",
        "btn_dl_docx": "📄 Download masked DOCX",
        "audit_subheader": "📋 Privacy Audit Report",
        "audit_caption": "Compliance report for InfoSec (Arts. 16, 17, 23-2 RK Personal Data Law)",
        "btn_dl_md": "📑 Report (.md)",
        "btn_dl_json": "🧾 Report (.json)",
        "unmask_subheader": "🔄 Reverse Unmasking (ChatGPT / Claude response)",
        "unmask_caption": "Paste an external AI response containing tokens like `[Заказчик_1]`, `[ИИН_1]` — the system restores original data locally in your browser.",
        "mapping_expander": "🔑 Current session token mapping table",
        "col_token": "Token",
        "col_original": "Original Value",
        "llm_input_label": "External AI response with tokens:",
        "llm_input_placeholder": "Example: [Заказчик_1] must notify [Водитель_1] at [Телефон_1]...",
        "btn_unmask": "🔓 Restore original data",
        "unmasked_label": "Restored final text:",
        "btn_dl_unmasked": "📥 Download restored response (.txt)",
        "log_expander": "📜 Audit Log (local history without storing PD)",
        "log_empty": "Audit log is empty. Records appear after your first depersonalization.",
        "log_col_timestamp": "Timestamp",
        "log_col_operator": "Operator",
        "log_col_doc": "Document",
        "log_col_compliant": "Compliant",
        "log_col_total": "Total",
        "log_col_masked": "Masked",
        "log_col_crit_unmasked": "Crit. unmasked",
        "log_col_high_unmasked": "High unmasked",
        "demo_bar_label": "⚡ Quick start — load a sample contract for testing:",
        "btn_demo_ru": "🇷🇺 Demo Contract (RU)",
        "btn_demo_kz": "🇰🇿 Demo Contract (KZ)",
        "btn_demo_en": "🇬🇧 AIFC Contract (EN)",
        "demo_loaded": "Sample contract loaded! Entities detected: {count}",
        "view_highlighted": "🎨 Highlighted PII",
        "view_plain": "📝 Plain Text",
        "legend_crit": "Critical",
        "legend_high": "High",
        "legend_med": "Medium",
        "legend_low": "Low",
        "safe_tab_copy": "📋 Copy in 1 click",
        "safe_tab_edit": "📝 Text view",
        "safe_copy_hint": "Click the copy icon in the top-right corner of the block below:",
        "unmasked_tab_copy": "📋 Copy in 1 click",
        "unmasked_tab_edit": "📝 Text view",
        "main_tab_workspace": "🛡️ Workspace",
        "main_tab_tutorial": "📖 User Guide (Tutorial)",
        "tut_title": "📖 How to Use LawLight — AI Privacy Guard",
        "tut_intro": "A step-by-step guide to safely depersonalizing contracts and legal documents before sending them to ChatGPT, Claude, or other external AI services under Republic of Kazakhstan legislation.",
        "tut_s1_title": "Step 1. Select Language and Load a Document",
        "tut_s1_body": (
            "1. In the sidebar, choose your UI language (**Русский / Қазақша / English**) and optionally enter the operator name for InfoSec audit logs.\n"
            "2. Click any **Quick Start button (Demo Contract RU / KZ / EN)** to test immediately, **or** upload your file (`.pdf`, `.docx`, `.txt`, scanned `.png`/`.jpg`) or paste raw text directly.\n"
            "3. Click **\"Extract text & run Privacy Analysis\"**."
        ),
        "tut_s1_caption": "Main workspace: language switcher, RK legal basis sidebar, quick demo buttons, and document upload",
        "tut_s2_title": "Step 2. Review PII Highlights & Privacy Decision Layer",
        "tut_s2_body": (
            "1. The engine detects 11 data categories (names, IIN/BIN with checksum validation, IDs/passports, Luhn-validated payment cards, RK license plates, IBANs, phones, emails, addresses).\n"
            "2. On the left, your document is shown **with color-coded risk highlights** (red = critical, orange = high, yellow = medium, green = low).\n"
            "3. On the right in **Privacy Decision Layer**, toggle each entity (`mask` vs `keep`) or expand **\"➕ Add entity manually\"** to hide any domain-specific secret."
        ),
        "tut_s2_caption": "Analysis view: risk metrics, color-highlighted document text, and Privacy Decision Layer table",
        "tut_s3_title": "Step 3. Depersonalize and Export the Audit Report",
        "tut_s3_body": (
            "1. Click **\"🛡️ Generate Safe Version (Depersonalize)\"** — sensitive items become contextual roles (`[Заказчик_1]`, `[Водитель_1]`, `[ИИН_1]`) so the LLM preserves legal logic.\n"
            "2. Use the **\"📋 Copy in 1 click\"** tab to copy the safe prompt into ChatGPT/Claude, or download `.txt` / masked `.docx` (tables and formatting preserved!).\n"
            "3. Review the honest **Privacy Audit Report** on the right and download it as `.md` or `.json` for compliance."
        ),
        "tut_s3_caption": "Output view: safe text with 1-click copy, .txt/.docx download, and Privacy Audit Report",
        "tut_s4_title": "Step 4. Restore Real Data in the AI Response (Reverse Unmasking)",
        "tut_s4_body": (
            "1. When ChatGPT or Claude returns legal analysis or edits containing tokens like `[Заказчик_1]` or `[ИИН_1]`, paste the reply into **\"🔄 Reverse Unmasking\"**.\n"
            "2. Click **\"🔓 Restore original data\"** — real names, IINs, and account details are restored locally in your browser.\n"
            "3. Copy the restored answer in 1 click or download it as `.txt`."
        ),
        "tut_s4_caption": "Reverse unmasking: restoring original names and identifiers from the external AI reply",
        "tut_tips_title": "💡 Key Tips & Privacy Guarantees",
        "tut_tips_body": (
            "- **Zero-Trust local session:** the token-to-original mapping table exists solely in your active browser session memory.\n"
            "- **PII-free audit log:** local audit history records only timestamps, document names, and aggregate counts — never raw personal data.\n"
            "- **Smart name coreference:** declined Russian/Kazakh forms of the same person map to one token, while distinct individuals (`Иванов А.А.` vs `Иванов Б.Б.`) stay separate.\n"
            "- **Corporate BIN separation:** business BINs are distinguished mathematically from personal IINs and default to `keep` as public registry data (Arts. 16 & 20 RK Digital Code)."
        ),
    },
}

LEGAL_BASES_I18N = {
    "ru": {
        k: {"ground": v["ground"], "recommendation": v["recommendation"]}
        for k, v in _RU_LEGAL_BASES.items()
    },
    "kk": {
        "IIN": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 6-бабы, ҚР Цифрлық кодексінің 21-бабы: жеке тұлғаның негізгі ұлттық сәйкестендіргіші. Келісімсіз трансшекаралық беруге тыйым салынады (16-бап).",
            "recommendation": "Міндетті түрде иесіздендіру қажет! Профильдеудің сыни тәуекелі.",
        },
        "BIN": {
            "ground": "ҚР Цифрлық кодексінің 16 және 20-баптары: ашық тізілімдерден алынған заңды тұлғаның БСН-і жеке тұлғалардың дербес деректеріне жатпайды.",
            "recommendation": "Мәтінде қалдыруға болады (әдепкі бойынша бүркемеленбейді).",
        },
        "DOC": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 6 және 11-баптары: жеке куәлік/төлқұжат деректемелері (қолжетімділігі шектеулі деректер).",
            "recommendation": "Міндетті түрде иесіздендіру қажет! Құқықтық талдау үшін қажет емес.",
        },
        "FIO": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 6-бабы, ҚР Конституциясының 21-бабы, ҚР АК 114-бабы: жеке бастың тікелей сәйкестендіргіші және жеке өмір құпиясы (8, 16-баптар).",
            "recommendation": "Контекстік рөлді сақтай отырып бүркемелеу ұсынылады.",
        },
        "PHONE": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 11-бабы, ҚР Конституциясының 21-бабы: телефон хабарламаларының құпиясы және субъектінің байланыс деректері.",
            "recommendation": "Байланыс деректерінің таралуын болдырмау үшін жасыру ұсынылады.",
        },
        "EMAIL": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 11-бабы, ҚР Конституциясының 21-бабы: электрондық сәйкестендіргіш және хат жазысу құпиясы.",
            "recommendation": "Бүркемелеу ұсынылады.",
        },
        "IBAN": {
            "ground": "«Қазақстан Республикасындағы банктер және банк қызметі туралы» ҚР Заңының 50-бабы: банктік құпия және шот деректемелері.",
            "recommendation": "Шот нөмірін жасыру ұсынылады.",
        },
        "CARD": {
            "ground": "«Қазақстан Республикасындағы банктер және банк қызметі туралы» ҚР Заңының 50-бабы, «Дербес деректер туралы» ҚР Заңының 11-бабы: банк картасының деректемелері.",
            "recommendation": "Міндетті түрде иесіздендіру қажет! Қаржылық алаяқтықтың жоғары тәуекелі.",
        },
        "CAR_PLATE": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 11-бабы, ҚР Конституциясының 21-бабы: көлік құралының мемлекеттік нөмірі (иесінің жанама сәйкестендіргіші).",
            "recommendation": "Көліктің тіркеу нөмірін жасыру ұсынылады.",
        },
        "ADDRESS": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 11-бабы, ҚР Конституциясының 21-бабы: тұрғылықты/тіркелген жері туралы мәліметтер (жеке өмір құпиясы).",
            "recommendation": "Нақты мекенжай деректерін (көше, үй, пәтер) жасыру ұсынылады.",
        },
        "LOCATION": {
            "ground": "Жалпы географиялық атау (қала/өңір). Көшеге байланбай нақты тұлғаны сәйкестендіруге мүмкіндік бермейді.",
            "recommendation": "Әдетте қалдыру қауіпсіз (әдепкі бойынша бүркемеленбейді).",
        },
        "ORGANIZATION": {
            "ground": "ҚР Цифрлық кодексінің 16 және 20-баптары: ашық тізілімдердегі заңды тұлға атаулары, жеке тұлғалардың ДД-не жатпайды.",
            "recommendation": "Мәтінде қалдыруға болады (әдепкі бойынша бүркемеленбейді).",
        },
        "CUSTOM": {
            "ground": "«Дербес деректер туралы» ҚР Заңының 11-бабы, ҚР АК 126-бабы: оператор қолмен белгілеген қолжетімділігі шектеулі ақпарат немесе коммерциялық құпия.",
            "recommendation": "Оператордың шешімі бойынша бүркемеленеді (Human-in-the-loop).",
        },
    },
    "en": {
        "IIN": {
            "ground": "Art. 6 RK Personal Data Law, Art. 21 RK Digital Code: primary national personal identifier (intangible benefit). Cross-border transfer prohibited without consent (Art. 16).",
            "recommendation": "Must depersonalize! Critical profiling risk.",
        },
        "BIN": {
            "ground": "Arts. 16 & 20 RK Digital Code: business identification number from public registries; not personal data of natural persons.",
            "recommendation": "Safe to keep in text (unmasked by default).",
        },
        "DOC": {
            "ground": "Arts. 6 & 11 RK Personal Data Law: national ID/passport details (restricted-access personal data).",
            "recommendation": "Must depersonalize! Not needed for legal analysis.",
        },
        "FIO": {
            "ground": "Art. 6 RK Personal Data Law, Art. 21 Constitution of the RK, Art. 114 RK Civil Code: direct personal identifier & privacy (Arts. 8 & 16).",
            "recommendation": "Recommended to mask while preserving contextual legal role.",
        },
        "PHONE": {
            "ground": "Art. 11 RK Personal Data Law, Art. 21 Constitution of the RK: secrecy of telephone communications & contact details.",
            "recommendation": "Recommended to hide to prevent contact leakage.",
        },
        "EMAIL": {
            "ground": "Art. 11 RK Personal Data Law, Art. 21 Constitution of the RK: electronic identifier & secrecy of correspondence.",
            "recommendation": "Recommended to mask.",
        },
        "IBAN": {
            "ground": "Art. 50 RK Law on Banks and Banking Activities: banking secrecy and financial account details.",
            "recommendation": "Recommended to hide account number.",
        },
        "CARD": {
            "ground": "Art. 50 RK Law on Banks and Banking Activities, Art. 11 RK Personal Data Law: payment card details.",
            "recommendation": "Must depersonalize! High financial fraud risk.",
        },
        "CAR_PLATE": {
            "ground": "Art. 11 RK Personal Data Law, Art. 21 Constitution of the RK: vehicle license plate (indirect identifier of the owner).",
            "recommendation": "Recommended to hide the vehicle registration number.",
        },
        "ADDRESS": {
            "ground": "Art. 11 RK Personal Data Law, Art. 21 Constitution of the RK: residential/registration address (private life secrecy).",
            "recommendation": "Recommended to hide exact street, building, and apartment details.",
        },
        "LOCATION": {
            "ground": "General geographic name (city/region). Without street details, cannot identify an individual.",
            "recommendation": "Usually safe to keep (unmasked by default).",
        },
        "ORGANIZATION": {
            "ground": "Arts. 16 & 20 RK Digital Code: legal entity names from public registries; not personal data of individuals.",
            "recommendation": "Can be kept in text (unmasked by default).",
        },
        "CUSTOM": {
            "ground": "Art. 11 RK Personal Data Law, Art. 126 RK Civil Code: restricted-access data or trade secret flagged manually by the operator.",
            "recommendation": "Masked by operator decision (Human-in-the-loop).",
        },
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    """Возвращает локализованную строку по коду языка (ru/kk/en) и ключу."""
    bundle = TRANSLATIONS.get(lang, TRANSLATIONS["ru"])
    text = bundle.get(key, TRANSLATIONS["ru"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text


def get_localized_risk(risk_ru: str, lang: str) -> str:
    """Переводит канонический уровень риска для отображения в интерфейсе."""
    return RISK_LABELS.get(lang, RISK_LABELS["ru"]).get(risk_ru, risk_ru)


def get_localized_legal(
    entity_type: str, lang: str, fallback_ground: str = "", fallback_rec: str = ""
) -> Tuple[str, str]:
    """Возвращает (правовое основание, рекомендация) для выбранного языка."""
    lang_map = LEGAL_BASES_I18N.get(lang, LEGAL_BASES_I18N["ru"])
    entry = lang_map.get(entity_type) or LEGAL_BASES_I18N["ru"].get(entity_type)
    if entry:
        return entry["ground"], entry["recommendation"]
    return fallback_ground, fallback_rec


DEMO_CONTRACTS = {
    "ru": (
        "ДОГОВОР ПЕРЕВОЗКИ ГРУЗОВ № 124/2026\n"
        "г. Алматы\n\n"
        "ТОО «ТрансЛогистик KZ» (БИН 050140000011), в лице директора Сыгаева А.А., именуемое в дальнейшем «Исполнитель», "
        "и Заказчик Иманалиев Касым Муратович, ИИН 950101350121, удостоверение личности № 045678912, "
        "проживающий по адресу: г. Алматы, ул. Абая, д. 10, кв. 5, тел.: +7 777 123 45 67, email: k.imanaliev@mail.kz, "
        "заключили настоящий Договор о нижеследующем:\n\n"
        "1. Водитель Ахметов Серик Талгатович на транспортном средстве с госномером 777 KZ 02 обязуется доставить груз в срок.\n"
        "2. Оплата производится Заказчиком Иманалиеву Касыму по реквизитам: IBAN KZ86 125K ZT50 0410 0100 или карта 4400 4301 1234 5670.\n"
        "3. Претензии направляются по контактам представителя Иманалиева К.М. в течение 5 рабочих дней."
    ),
    "kk": (
        "ҚЫЗМЕТ КӨРСЕТУ ШАРТЫ № 45/2026\n"
        "Алматы қаласы\n\n"
        "Тапсырыс беруші Еркин Бексұлтан Нурланұлы, ЖСН 950101350121, жеке куәлік № 045678912, "
        "мекенжайы: Абай даңғылы, 10 үй, 5 пәтер, тел.: +7 701 555 22 11, e-mail: b.yerkin@corp.kz "
        "және Орындаушы «KazDigital» ЖШС, БСН 050140000011, төмендегілер туралы шарт жасасты:\n\n"
        "1. Жүргізуші Әлібеков Арман Маратұлы 123 ABC 01 мемлекеттік нөмірлі автокөлікпен жеткізуді қамтамасыз етеді.\n"
        "2. Төлем шоты: IBAN KZ86 125K ZT50 0410 0100 немесе банк картасы 4400 4301 1234 5670."
    ),
    "en": (
        "AIFC SERVICE AGREEMENT No. 2026-AIFC-09\n"
        "Astana, Republic of Kazakhstan\n\n"
        "This Agreement is entered into between Client John Smith, IIN 950101350121, Passport No. N9876543, "
        "residing at g. Astana, pr. Mangilik El, d. 55, phone: +7 707 987 65 43, email: j.smith@aifc-legal.kz, "
        "and Contractor: Mr. Alexey Petrov representing FinTech Solutions LLP (BIN 050140000011).\n\n"
        "1. Corporate vehicle plate 555 ABC 01 is assigned for courier delivery.\n"
        "2. Settlement account: IBAN KZ86 125K ZT50 0410 0100, corporate card 4400 4301 1234 5670."
    ),
}
