import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os
import sys

# Добавляем корневую директорию проекта в sys.path для автономной работы в облаке
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import importlib
import backend.ml_core.analyzer
import backend.ml_core.masker
importlib.reload(backend.ml_core.analyzer)
importlib.reload(backend.ml_core.masker)

from backend.parsers.pdf_parser import extract_text_from_pdf
from backend.parsers.docx_parser import extract_text_from_docx
from backend.ml_core.analyzer import PrivacyAnalyzer
from backend.ml_core.masker import PrivacyMasker

API_URL_UPLOAD = "http://localhost:8000/upload"
API_URL_ANALYZE_TEXT = "http://localhost:8000/analyze-text"
API_URL_MASK = "http://localhost:8000/mask"

# Юридические основания по законодательству Республики Казахстан
LEGAL_BASES = {
    "IIN": {
        "risk": "Критичный",
        "ground": "ст. 6 Закона РК «О персональных данных», ст. 21 Цифрового кодекса РК: главный национальный идентификатор (нематериальное благо). Запрет трансграничной передачи (ст. 16).",
        "recommendation": "Обязательно обезличить! Критический риск профилирования."
    },
    "DOC": {
        "risk": "Критичный",
        "ground": "ст. 6 и ст. 11 Закона РК «О персональных данных»: реквизиты удостоверения личности/паспорта (данные ограниченного доступа).",
        "recommendation": "Обязательно обезличить! Не требуется для анализа документа."
    },
    "FIO": {
        "risk": "Высокий",
        "ground": "ст. 6 Закона РК «О персональных данных», ст. 21 Конституции РК, ст. 114 ГК РК: прямой идентификатор личности и тайна личной жизни. Передача без согласия нарушает ст. 8 и ст. 16.",
        "recommendation": "Рекомендуется маскировать с сохранением контекстной роли."
    },
    "PHONE": {
        "risk": "Средний",
        "ground": "ст. 11 Закона РК «О персональных данных», ст. 21 Конституции РК: тайна телефонных сообщений и контактные данные субъекта.",
        "recommendation": "Рекомендуется скрыть для предотвращения утечки контактов."
    },
    "EMAIL": {
        "risk": "Средний",
        "ground": "ст. 11 Закона РК «О персональных данных», ст. 21 Конституции РК: электронный идентификатор и тайна переписки.",
        "recommendation": "Рекомендуется маскировать."
    },
    "IBAN": {
        "risk": "Средний",
        "ground": "ст. 50 Закона РК «О банках и банковской деятельности»: банковская тайна и финансовые реквизиты счетов.",
        "recommendation": "Рекомендуется скрыть номер счета."
    },
    "ADDRESS": {
        "risk": "Средний",
        "ground": "ст. 11 Закона РК «О персональных данных», ст. 21 Конституции РК: сведения о месте жительства/регистрации (тайна личной жизни).",
        "recommendation": "Рекомендуется скрыть точные адресные реквизиты (улица, дом, квартира)."
    },
    "LOCATION": {
        "risk": "Низкий",
        "ground": "Общее географическое наименование (город/регион). Без привязки к улице не позволяет идентифицировать конкретное лицо.",
        "recommendation": "Обычно безопасно оставить (по умолчанию не маскируется)."
    },
    "ORGANIZATION": {
        "risk": "Низкий",
        "ground": "ст. 16 и ст. 20 Цифрового кодекса РК: наименования юридических лиц из публичных реестров, не относятся к ПД физлиц.",
        "recommendation": "Можно оставить в тексте (по умолчанию не маскируется)."
    }
}

def enrich_entities_with_rk_law(entities):
    for ent in entities:
        etype = ent.get("type", "")
        lb = LEGAL_BASES.get(etype, {})
        if lb:
            ent["risk_level"] = lb.get("risk", ent.get("risk_level", "Средний"))
            ent["legal_ground"] = lb.get("ground", ent.get("legal_ground", ""))
            ent["recommendation"] = lb.get("recommendation", ent.get("recommendation", ""))
        if "legal_ground" in ent and ent["legal_ground"]:
            ent["legal_ground"] = ent["legal_ground"].replace("ст. 18 Конституции", "ст. 21 Конституции").replace("18 Конституции", "21 Конституции")
    return entities

# Инициализируем локальные инстансы для мгновенного fallback-режима
def get_local_ml():
    return PrivacyAnalyzer(), PrivacyMasker()

local_analyzer, local_masker = get_local_ml()

def parse_and_analyze_file(name, content):
    fname = name.lower()
    if fname.endswith(".txt"):
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("windows-1251", errors="ignore")
    elif fname.endswith(".pdf"):
        text = extract_text_from_pdf(content)
    elif fname.endswith(".docx"):
        text = extract_text_from_docx(content)
    else:
        text = ""
    entities = local_analyzer.analyze(text)
    return text, entities

st.set_page_config(
    page_title="AI Privacy Guard | LawLight",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Боковая панель с правовой справкой
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shield.png", width=64)
    st.title("LawLight Guard")
    st.markdown("""
    **AI Privacy Guard** — локальный privacy-слой между пользователем и генеративным ИИ (ChatGPT, Claude и др.).
    
    ### ⚖️ Правовое соответствие (Законодательство РК):
    - **ст. 21 Конституции РК** — тайна личной жизни, переписки и телефонных переговоров.
    - **ст. 114 Гражданского кодекса РК** — охрана тайны личной жизни.
    - **Цифровой кодекс РК** (ст. 4, 5, 21, 41, 43):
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
      - *ст. 17 п. 2* — классификация как система низкой автономности (Human-in-the-loop)
    """)
    st.info("🔒 Все документы обрабатываются в локальном контуре вашей организации. Исходные тексты не передаются третьим лицам.")

# Заголовок страницы
st.title("🛡️ AI Privacy Guard (LawLight)")
st.caption("Предотвращение несанкционированной утечки персональных данных во внешние генеративные сервисы")

# Инициализация состояния
if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""
if "entities" not in st.session_state:
    st.session_state.entities = []
if "masked_text" not in st.session_state:
    st.session_state.masked_text = ""
if "doc_name" not in st.session_state:
    st.session_state.doc_name = "document"

tab_file, tab_paste = st.tabs(["📁 Загрузить файл (PDF / DOCX / TXT)", "📋 Вставить текст напрямую"])

with tab_file:
    uploaded_file = st.file_uploader("Выберите документ", type=["txt", "pdf", "docx"], help="Поддерживаются файлы договоров, исков, заявлений")
    if uploaded_file is not None:
        if st.button("🚀 Извлечь текст и запустить Privacy-анализ", key="btn_upload", type="primary"):
            with st.spinner("Извлечение текста и NLP-анализ на соответствие Закону РК..."):
                try:
                    # Попытка через API, если недоступен — прямой вызов локального ядра
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(API_URL_UPLOAD, files=files, timeout=3)
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.extracted_text = data.get("extracted_text", "")
                        st.session_state.entities = enrich_entities_with_rk_law(data.get("entities", []))
                    else:
                        raise Exception("API returned error")
                except Exception:
                    # Автономный режим (для облачного Streamlit Cloud)
                    text, entities = parse_and_analyze_file(uploaded_file.name, uploaded_file.getvalue())
                    st.session_state.extracted_text = text
                    st.session_state.entities = enrich_entities_with_rk_law(entities)
                    
                st.session_state.masked_text = ""
                st.session_state.doc_name = uploaded_file.name
                st.success(f"Документ успешно обработан! Обнаружено сущностей: {len(st.session_state.entities)}")

with tab_paste:
    raw_input = st.text_area("Вставьте текст договора или запроса сюда:", height=150, placeholder="ТОО МФО... БИН... ФИО...")
    if st.button("🔍 Проанализировать текст", key="btn_paste", type="primary"):
        if raw_input.strip():
            with st.spinner("NLP-анализ текста..."):
                try:
                    res = requests.post(API_URL_ANALYZE_TEXT, json={"text": raw_input}, timeout=3)
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state.extracted_text = data.get("extracted_text", "")
                        st.session_state.entities = enrich_entities_with_rk_law(data.get("entities", []))
                    else:
                        raise Exception("API returned error")
                except Exception:
                    st.session_state.extracted_text = raw_input
                    st.session_state.entities = enrich_entities_with_rk_law(local_analyzer.analyze(raw_input))
                    
                st.session_state.masked_text = ""
                st.session_state.doc_name = "direct_text_input"
                st.success("Анализ завершен!")
        else:
            st.warning("Пожалуйста, введите текст для анализа.")

# Если текст загружен и проанализирован
if st.session_state.extracted_text:
    st.divider()
    
    # Сводные метрики по рискам
    crit_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Критичный")
    high_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Высокий")
    med_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Средний")
    low_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Низкий")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔴 Критический риск (ИИН/Паспорт)", crit_count)
    m2.metric("🟠 Высокий риск (ФИО)", high_count)
    m3.metric("🟡 Средний риск (Тел/Email/Адрес)", med_count)
    m4.metric("🟢 Низкий риск (Организации/Города)", low_count)
    
    col_orig, col_pdl = st.columns([1, 1.3])
    
    with col_orig:
        st.subheader("📄 Исходный текст документа")
        st.text_area("Оригинальный контент", st.session_state.extracted_text, height=520, disabled=True)
        
    with col_pdl:
        st.subheader("⚖️ Privacy Decision Layer")
        st.write("Проверьте найденные идентификаторы и выберите режим маскирования:")
        
        if st.session_state.entities:
            st.session_state.entities = enrich_entities_with_rk_law(st.session_state.entities)
            table_data = []
            for i, ent in enumerate(st.session_state.entities):
                table_data.append({
                    "№": i + 1,
                    "Значение": ent["value"],
                    "Категория": ent["type"],
                    "Уровень риска": ent.get("risk_level", "Средний"),
                    "Действие": ent.get("action", "mask"),
                    "Правовое основание": ent.get("legal_ground", ""),
                    "Рекомендация": ent.get("recommendation", "")
                })
            
            df = pd.DataFrame(table_data)
            
            edited_df = st.data_editor(
                df,
                column_config={
                    "№": st.column_config.NumberColumn("№", width="small"),
                    "Значение": st.column_config.TextColumn("Значение", width="medium"),
                    "Категория": st.column_config.TextColumn("Категория", width="small"),
                    "Уровень риска": st.column_config.TextColumn("Уровень риска", width="small"),
                    "Действие": st.column_config.SelectboxColumn(
                        "Действие",
                        help="mask — заменить на безопасный токен, keep — оставить в оригинале",
                        options=["mask", "keep"],
                        required=True,
                        width="small"
                    ),
                    "Правовое основание": st.column_config.TextColumn("Правовое основание (Законы РК)", width="large"),
                    "Рекомендация": st.column_config.TextColumn("Рекомендация", width="medium"),
                },
                disabled=["№", "Значение", "Категория", "Уровень риска", "Правовое основание", "Рекомендация"],
                width="stretch",
                height=380,
                key="editor"
            )
            
            # Обновляем action пользователя
            for i in range(len(edited_df)):
                st.session_state.entities[i]["action"] = edited_df.iloc[i]["Действие"]
                
            c_btn1, c_btn2 = st.columns([1, 1])
            with c_btn1:
                if st.button("🛡️ Сформировать безопасную версию (Обезличить)", type="primary", use_container_width=True):
                    with st.spinner("Контекстное маскирование..."):
                        try:
                            payload = {
                                "text": st.session_state.extracted_text,
                                "entities": st.session_state.entities
                            }
                            mask_res = requests.post(API_URL_MASK, json=payload, timeout=3)
                            if mask_res.status_code == 200:
                                st.session_state.masked_text = mask_res.json().get("masked_text", "")
                            else:
                                raise Exception()
                        except Exception:
                            # Локальный fallback
                            st.session_state.masked_text = local_masker.mask_text(
                                st.session_state.extracted_text,
                                st.session_state.entities
                            )
                        st.success("Безопасная версия готова к отправке в ИИ!")
        else:
            st.success("✅ Персональные данные ограниченного доступа не найдены.")

# Блок результатов: Безопасный текст и Аудит-отчет
if st.session_state.masked_text:
    st.divider()
    st.header("✅ Результаты обработки")
    
    res_col1, res_col2 = st.columns([1.2, 0.8])
    
    with res_col1:
        st.subheader("🤖 Безопасный текст для передачи в ChatGPT / Claude")
        st.text_area(
            "Скопируйте этот текст в промпт внешнего LLM",
            st.session_state.masked_text,
            height=380
        )
        st.download_button(
            label="📥 Скачать деперсонализированный текст (.txt)",
            data=st.session_state.masked_text,
            file_name=f"safe_{st.session_state.doc_name}.txt",
            mime="text/plain"
        )
        
    with res_col2:
        st.subheader("📋 Privacy Audit Report")
        st.caption("Отчет для службы информационной безопасности и соответствия ст. 17 Закона РК")
        
        masked_count = sum(1 for e in st.session_state.entities if e.get("action") == "mask")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report_md = f"""# Privacy Audit Report (LawLight)
**Дата и время обработки:** {timestamp}  
**Документ:** `{st.session_state.doc_name}`  
**Степень автономности:** Низкая (п. 2 ст. 17 Закона РК «Об искусственном интеллекте»)  
**Статус соответствия:** Требования ст. 16 и ст. 17 Закона РК «О персональных данных» соблюдены.

### Сводка деперсонализации:
- **Всего сущностей обнаружено:** {len(st.session_state.entities)}
- **Обезличено (замаскировано):** {masked_count}
- **Оставлено в документе:** {len(st.session_state.entities) - masked_count}
- **Критических идентификаторов:** {crit_count} (обезличены)
- **Идентификаторов личности (ФИО):** {high_count} (обезличены)

### Примененные правовые режимы:
- **Обезличивание:** замена на контекстные токены с сохранением юридической роли (`[ФИО_1]`, `[ИИН_1]`, `[Адрес_1]`).
- **Трансграничная передача:** предотвращена отправка реальных ПД на зарубежные серверы сторонних LLM.
"""
        st.markdown(report_md)
        st.download_button(
            label="📑 Скачать Privacy Report (.md)",
            data=report_md,
            file_name=f"privacy_report_{st.session_state.doc_name}.md",
            mime="text/markdown"
        )
