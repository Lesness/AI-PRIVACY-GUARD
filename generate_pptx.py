import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # blank layout

    # Color palette
    BG_COLOR = RGBColor(15, 23, 42)      # Slate 900
    CARD_BG = RGBColor(30, 41, 59)      # Slate 800
    CARD_BORDER = RGBColor(51, 65, 85)  # Slate 700
    WHITE = RGBColor(255, 255, 255)
    MUTED = RGBColor(148, 163, 184)     # Slate 400
    INDIGO = RGBColor(99, 102, 241)     # Indigo 500
    CYAN = RGBColor(56, 189, 248)       # Sky 400
    EMERALD = RGBColor(52, 211, 153)    # Emerald 400
    ROSE = RGBColor(251, 113, 133)      # Rose 400
    AMBER = RGBColor(251, 191, 36)      # Amber 400

    def apply_slide_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.color.rgb = BG_COLOR
        return bg

    def add_header(slide, badge_text, title_text):
        # Badge
        badge = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8), Inches(0.4))
        tf = badge.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = badge_text.upper()
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = CYAN
        p.font.name = "Segoe UI"

        # Title
        title = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
        tf2 = title.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = title_text
        p2.font.size = Pt(28)
        p2.font.bold = True
        p2.font.color.rgb = WHITE
        p2.font.name = "Segoe UI"

    # -------------------------------------------------------------
    # SLIDE 1: Title
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s1)

    t_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.3), Inches(2.8))
    tf = t_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "PRIVACY LEGATHON 2026 • NARXOZ UNIVERSITY"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.font.name = "Segoe UI"
    p.space_after = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "LawLight: AI Privacy Guard"
    p2.font.size = Pt(44)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.font.name = "Segoe UI"
    p2.space_after = Pt(14)

    p3 = tf.add_paragraph()
    p3.text = "Локальный privacy-слой для безопасного использования генеративного ИИ в Казахстане"
    p3.font.size = Pt(20)
    p3.font.color.rgb = MUTED
    p3.font.name = "Segoe UI"

    # Team cards
    members = [
        ("Абдрахманов Аслан", "Правовое обоснование,\nразработчик идеи"),
        ("Владимирова Нурай", "Правовое обоснование,\nредактор"),
        ("Еркин Бексұлтан", "Техническая часть,\nсоредактор идеи"),
        ("Майсар Медина", "Правовое обоснование,\nсоредактор")
    ]
    card_w = Inches(2.6)
    card_gap = Inches(0.3)
    start_x = Inches(1.0)
    start_y = Inches(4.5)

    for i, (name, role) in enumerate(members):
        x = start_x + i * (card_w + card_gap)
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, start_y, card_w, Inches(1.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        
        ctf = card.text_frame
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = ctf.paragraphs[0]
        cp.text = name
        cp.font.size = Pt(14)
        cp.font.bold = True
        cp.font.color.rgb = WHITE
        cp.font.name = "Segoe UI"
        cp.alignment = PP_ALIGN.CENTER
        cp.space_after = Pt(6)

        cp2 = ctf.add_paragraph()
        cp2.text = role
        cp2.font.size = Pt(11)
        cp2.font.color.rgb = MUTED
        cp2.font.name = "Segoe UI"
        cp2.alignment = PP_ALIGN.CENTER

    # Footer
    f_box = s1.shapes.add_textbox(Inches(1.0), Inches(6.6), Inches(11.3), Inches(0.4))
    fp = f_box.text_frame.paragraphs[0]
    fp.text = "Алматы, 2026"
    fp.font.size = Pt(12)
    fp.font.color.rgb = MUTED
    fp.alignment = PP_ALIGN.CENTER

    # -------------------------------------------------------------
    # SLIDE 2: Problem
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s2)
    add_header(s2, "Проблема и риски", "Генеративный ИИ vs Конфиденциальность данных")

    problems = [
        ("📈 Массовое внедрение", "Юристы и бизнес ежедневно используют ChatGPT и Claude для правового анализа, загружая чувствительные документы."),
        ("⚠️ Кейс Project Lily (OpenAI)", "Внешние подрядчики просматривают реальные диалоги пользователей. Автофильтры признаны самой OpenAI ненадежными."),
        ("🚫 Неэффективность запретов", "Сотрудники обходят корпоративные запреты через личные смартфоны и аккаунты, создавая неконтролируемые утечки."),
        ("⚖️ Риск колоссальных штрафов", "Передача договоров во внешние LLM нарушает нормы РК о тайне переписки и трансграничной передаче данных.")
    ]
    for i, (title, desc) in enumerate(problems):
        row = i // 2
        col = i % 2
        x = Inches(0.8) + col * Inches(5.9)
        y = Inches(1.8) + row * Inches(2.5)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.2)
        ctf.margin_left = Inches(0.3)
        ctf.margin_right = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE if i != 1 else ROSE
        p.space_after = Pt(8)
        p2 = ctf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(13)
        p2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 3: Legal Basis RK
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s3)
    add_header(s3, "Законодательство Республики Казахстан", "Правовой ландшафт и регуляторные требования")

    laws = [
        ("ст. 21 Конституции РК & ст. 114 ГК РК", "Тайна личной жизни и переписки", "Просмотр промптов третьими лицами и модераторами LLM квалифицируется как прямое нарушение тайны переписки."),
        ("ст. 16 Закона о персональных данных", "Трансграничная передача данных", "Строгий запрет передачи персональных данных на серверы США/ЕС без прямого согласия субъекта."),
        ("ст. 7 п. 8 Закона о персональных данных", "Запрет несанкционированного обучения", "Запрет сбора и обработки ПД из общедоступных источников для дообучения (Fine-tuning) моделей ИИ."),
        ("Цифровой кодекс РК (ст. 4, 5, 21, 41)", "Обезличивание как нематериальное благо", "Идентификационные записи защищаются законом. Субъект имеет право на их удаление и анонимизацию.")
    ]
    for i, (art, title, desc) in enumerate(laws):
        row = i // 2
        col = i % 2
        x = Inches(0.8) + col * Inches(5.9)
        y = Inches(1.8) + row * Inches(2.5)
        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.2)
        ctf.margin_left = Inches(0.3)
        ctf.margin_right = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = art
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = CYAN
        p2 = ctf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(16)
        p2.font.bold = True
        p2.font.color.rgb = WHITE
        p2.space_after = Pt(6)
        p3 = ctf.add_paragraph()
        p3.text = desc
        p3.font.size = Pt(12)
        p3.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 4: Solution
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s4)
    add_header(s4, "Наше решение", "AI Privacy Guard: Локальный периметр безопасности")

    banner = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(1.5))
    banner.fill.solid()
    banner.fill.fore_color.rgb = CARD_BG
    banner.line.color.rgb = INDIGO
    btf = banner.text_frame
    btf.margin_left = Inches(0.4)
    bp = btf.paragraphs[0]
    bp.text = "🛡️ Принцип Zero-Trust к внешним серверам"
    bp.font.size = Pt(20)
    bp.font.bold = True
    bp.font.color.rgb = WHITE
    bp.space_after = Pt(6)
    bp2 = btf.add_paragraph()
    bp2.text = "Все документы обрабатываются исключительно в локальном контуре организации. Исходный текст документа физически не может покинуть локальную среду."
    bp2.font.size = Pt(14)
    bp2.font.color.rgb = MUTED

    steps = [
        ("1. Загрузка", "DOCX, PDF с текстовым слоем, TXT или прямая вставка из буфера."),
        ("2. Локальный анализ", "NER-движок выявляет все 7 категорий ПД за миллисекунды."),
        ("3. Контекстное маскирование", "ПД заменяются на правовые роли, сохраняя смысл для LLM.")
    ]
    for i, (title, desc) in enumerate(steps):
        x = Inches(0.8) + i * Inches(4.0)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.7), Inches(3.7), Inches(2.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.3)
        ctf.margin_left = Inches(0.3)
        ctf.margin_right = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = EMERALD
        p.space_after = Pt(10)
        p2 = ctf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(14)
        p2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 5: Data Flow
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s5)
    add_header(s5, "Технологический процесс", "Архитектура и движение данных (Data Flow)")

    blocks = [
        ("Документ", "PDF / DOCX / Текст", WHITE),
        ("Локальный парсер", "pdfplumber, docx", CYAN),
        ("NLP & Regex Engine", "Natasha + Кастомные правила", INDIGO),
        ("Privacy Decision Layer", "Оценка рисков по закону", AMBER),
        ("Контекстное маскирование", "Замена на роли", EMERALD),
        ("ChatGPT / Claude", "Безопасный промпт", WHITE)
    ]
    for i, (title, sub, col_theme) in enumerate(blocks):
        x = Inches(0.8) + (i % 3) * Inches(4.0)
        y = Inches(1.8) + (i // 3) * Inches(2.5)
        card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.7), Inches(2.1))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.3)
        ctf.margin_left = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = f"Шаг {i+1}"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = col_theme
        p2 = ctf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(16)
        p2.font.bold = True
        p2.font.color.rgb = WHITE
        p2.space_after = Pt(4)
        p3 = ctf.add_paragraph()
        p3.text = sub
        p3.font.size = Pt(12)
        p3.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 6: Contextual Masking
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s6)
    add_header(s6, "Ключевая инновация (Killer-Feature)", "Контекстное обезличивание вместо грубого удаления")

    # Left: Bad approach
    b1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8))
    b1.fill.solid()
    b1.fill.fore_color.rgb = CARD_BG
    b1.line.color.rgb = ROSE
    tf1 = b1.text_frame
    tf1.margin_left = Inches(0.3)
    tf1.margin_right = Inches(0.3)
    p = tf1.paragraphs[0]
    p.text = "❌ Обычное удаление (Теряет смысл):"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ROSE
    p.space_after = Pt(10)
    p2 = tf1.add_paragraph()
    p2.text = "«Договор между *** и ***. В случае простоя транспорта *** выплачивает *** штраф... От ***: г. ***, ул. ***, д. ***»"
    p2.font.size = Pt(13)
    p2.font.color.rgb = MUTED
    p2.space_after = Pt(14)
    p3 = tf1.add_paragraph()
    p3.text = "Проблема:\n• LLM теряет юридические роли и стороны сделки.\n• Невозможно проанализировать взаимные обязательства.\n• ИИ дает бесполезные и ложные юридические выводы."
    p3.font.size = Pt(13)
    p3.font.color.rgb = MUTED

    # Right: Our approach
    b2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8))
    b2.fill.solid()
    b2.fill.fore_color.rgb = CARD_BG
    b2.line.color.rgb = EMERALD
    tf2 = b2.text_frame
    tf2.margin_left = Inches(0.3)
    tf2.margin_right = Inches(0.3)
    p = tf2.paragraphs[0]
    p.text = "✅ LawLight AI Guard (Сохраняет смысл):"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = EMERALD
    p.space_after = Pt(10)
    p2 = tf2.add_paragraph()
    p2.text = "«Договор между [Заказчик_1] и [Исполнитель_1]. В случае простоя [Водитель_1] выплачивает... От [Заявитель_1]: [Адрес_1]»"
    p2.font.size = Pt(13)
    p2.font.color.rgb = EMERALD
    p2.space_after = Pt(14)
    p3 = tf2.add_paragraph()
    p3.text = "Преимущества:\n• LLM четко понимает предмет договора и ответственности.\n• Повторные упоминания одного лица связываются ([ФИО_1]).\n• 100% защита реальных персональных данных гражданина."
    p3.font.size = Pt(13)
    p3.font.color.rgb = WHITE

    # -------------------------------------------------------------
    # SLIDE 7: Privacy Decision Layer
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s7)
    add_header(s7, "Человек в контуре управления", "Privacy Decision Layer (Human-in-the-loop)")

    desc = s7.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(0.6))
    dp = desc.text_frame.paragraphs[0]
    dp.text = "В силу п. 2 ст. 17 Закона РК «Об искусственном интеллекте», сервис является системой низкой автономности: решение принимает человек."
    dp.font.size = Pt(14)
    dp.font.color.rgb = MUTED

    # Table simulation
    rows = [
        ("970106300295", "ИИН", "Критичный", "ст. 6 Закона РК о ПД (уникальный идентификатор)", "mask"),
        ("Иманалиев К.М.", "ФИО", "Высокий", "ст. 21 Конституции РК, ст. 114 ГК РК (тайна личной жизни)", "mask"),
        ("ул. Акынова, 11/17", "Адрес", "Средний", "ст. 11 Закона РК о ПД (место жительства/регистрации)", "mask"),
        ("ТОО «KLC-DUO»", "Организация", "Низкий", "ст. 16 Цифрового кодекса (публичный реестр ЮЛ)", "keep")
    ]
    y_start = Inches(2.3)
    row_h = Inches(1.1)

    for i, (val, cat, risk, ground, act) in enumerate(rows):
        y = y_start + i * row_h
        r_card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), y, Inches(11.7), Inches(0.95))
        r_card.fill.solid()
        r_card.fill.fore_color.rgb = CARD_BG
        r_card.line.color.rgb = CARD_BORDER
        rtf = r_card.text_frame
        rtf.margin_left = Inches(0.3)
        rtf.margin_top = Inches(0.15)
        rp = rtf.paragraphs[0]
        rp.text = f"{val}  •  {cat}  •  Риск: {risk}  •  Действие: [{act.upper()}]"
        rp.font.size = Pt(14)
        rp.font.bold = True
        rp.font.color.rgb = WHITE if risk != "Критичный" else ROSE
        rp2 = rtf.add_paragraph()
        rp2.text = f"Правовое основание: {ground}"
        rp2.font.size = Pt(11)
        rp2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 8: 7 Categories in MVP
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s8)
    add_header(s8, "Функционал MVP", "7 категорий защищаемых данных")

    cats = [
        ("👤 ФИО", "Склонения, казахские фамилии и имена, инициалы подписантов"),
        ("🔢 ИИН / БИН / ПИН", "12-значные идентификаторы РК и 14-значные ПИН стран СНГ"),
        ("🪪 Удостоверения", "Номера удостоверений личности и паспортов граждан"),
        ("📞 Телефоны", "Мобильные и городские телефоны (+7, +996, 8)"),
        ("✉️ E-mail", "Личные и корпоративные адреса электронной почты"),
        ("📍 Точные адреса", "Города, микрорайоны, улицы, номера домов и квартир"),
        ("💳 IBAN счета", "Банковские реквизиты и 20-значные номера счетов"),
        ("📑 Документы", "Поддержка форматов PDF, DOCX, TXT и буфера обмена")
    ]
    for i, (title, desc) in enumerate(cats):
        row = i // 4
        col = i % 4
        x = Inches(0.8) + col * Inches(2.95)
        y = Inches(1.8) + row * Inches(2.5)
        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(2.8), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.2)
        ctf.margin_left = Inches(0.2)
        ctf.margin_right = Inches(0.2)
        p = ctf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.space_after = Pt(6)
        p2 = ctf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(12)
        p2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 9: Privacy Audit Report
    # -------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s9)
    add_header(s9, "Документирование комплаенса", "Privacy Audit Report (Отчет для службы ИБ)")

    report_card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.8))
    report_card.fill.solid()
    report_card.fill.fore_color.rgb = CARD_BG
    report_card.line.color.rgb = EMERALD
    rtf = report_card.text_frame
    rtf.margin_left = Inches(0.4)
    rtf.margin_top = Inches(0.3)
    p = rtf.paragraphs[0]
    p.text = "📋 Соответствие ст. 17 Закона РК «О персональных данных и их защите»"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = EMERALD
    p.space_after = Pt(14)

    bullets = [
        "• Фиксация факта деперсонализации: Отчет фиксирует дату, время и наименование документа.",
        "• Прозрачность метрик: Детализация по 7 категориям (сколько ФИО, ИИН, счетов было скрыто).",
        "• Защита от Реестра нарушений: Подтверждение отсутствия несанкционированной трансграничной передачи.",
        "• Экспорт в 1 клик: Формирование отчета в формате Markdown/JSON для внутреннего аудита ИБ."
    ]
    for b in bullets:
        bp = rtf.add_paragraph()
        bp.text = b
        bp.font.size = Pt(14)
        bp.font.color.rgb = WHITE
        bp.space_after = Pt(10)

    # -------------------------------------------------------------
    # SLIDE 10: Value & B2B
    # -------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s10)
    add_header(s10, "Ценность для рынка", "Кому и зачем нужен AI Privacy Guard")

    beneficiaries = [
        ("Для сотрудников", "Мгновенная проверка за секунды. Снятие страха юридической ответственности при работе с ChatGPT/Claude.", CYAN),
        ("Для бизнеса (B2B)", "Переход от неработающих тотальных запретов к управляемому использованию ИИ. Защита от штрафов и утечек.", EMERALD),
        ("Для регулятора", "Соблюдение требований Цифрового кодекса РК и Закона о ПД при внедрении генеративных сервисов.", AMBER)
    ]
    for i, (title, desc, col_theme) in enumerate(beneficiaries):
        x = Inches(0.8) + i * Inches(4.0)
        card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(3.7), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.4)
        ctf.margin_left = Inches(0.3)
        ctf.margin_right = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = title
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = col_theme
        p.space_after = Pt(14)
        p2 = ctf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(14)
        p2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 11: Roadmap
    # -------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s11)
    add_header(s11, "Валидация и масштабирование", "Дорожная карта развития (Roadmap)")

    roadmap = [
        ("Этап 1: Пилотное тестирование", "10 пользователей по 10 документов. Слепая сверка эталонной разметки коллегией из трех независимых юристов."),
        ("Этап 2: OCR и Казахский язык", "Распознавание сканированных документов и интеграция моделей Национальной платформы ИИ (ст. 25-26 Закона об ИИ)."),
        ("Этап 3: Корпоративный Reverse-Proxy", "Сетевой шлюз и плагин для браузера, автоматически очищающий промпты сотрудников на уровне инфраструктуры.")
    ]
    for i, (title, desc) in enumerate(roadmap):
        card = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8) + i * Inches(1.6), Inches(11.7), Inches(1.3))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        ctf = card.text_frame
        ctf.margin_top = Inches(0.2)
        ctf.margin_left = Inches(0.3)
        p = ctf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.space_after = Pt(4)
        p2 = ctf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(13)
        p2.font.color.rgb = MUTED

    # -------------------------------------------------------------
    # SLIDE 12: Final
    # -------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(s12)

    box = s12.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.5))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "🛡️ LawLight: AI Privacy Guard"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "Технологии на службе права. Инновации без компромиссов с безопасностью."
    p2.font.size = Pt(22)
    p2.font.color.rgb = CYAN
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(24)

    p3 = tf.add_paragraph()
    p3.text = "Спасибо за внимание! Готовы ответить на ваши вопросы."
    p3.font.size = Pt(16)
    p3.font.color.rgb = MUTED
    p3.alignment = PP_ALIGN.CENTER

    try:
        prs.save(output_path)
        print(f"Presentation saved successfully to: {output_path}")
    except PermissionError:
        alt_path = output_path.replace(".pptx", "_updated.pptx")
        prs.save(alt_path)
        print(f"File was locked by PowerPoint. Saved updated version to: {alt_path}")

if __name__ == "__main__":
    downloads_path = os.path.join(os.path.expanduser("~"), "Downloads", "LawLight_AI_Privacy_Guard.pptx")
    create_deck(downloads_path)
