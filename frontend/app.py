import os
import re
import sys

import pandas as pd
import requests
import streamlit as st

# Добавляем корневую директорию проекта в sys.path для автономной работы в облаке
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.audit import append_audit_log, build_audit_report, get_recent_audit_logs
from backend.ml_core.analyzer import PrivacyAnalyzer
from backend.ml_core.legal_bases import get_legal_info
from backend.ml_core.masker import PrivacyMasker
from backend.parsers.docx_parser import extract_text_from_docx, mask_docx_bytes
from backend.parsers.pdf_parser import extract_text_from_image_detailed, extract_text_from_pdf_detailed

st.set_page_config(
    page_title="AI Privacy Guard | LawLight",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = os.getenv("PRIVACY_GUARD_API_URL", "").rstrip("/")


@st.cache_resource(show_spinner="Загрузка локальных NLP-моделей...")
def get_local_ml():
    """Загружает Natasha NER и маскер один раз на процесс (экономия RAM в Streamlit Cloud)."""
    return PrivacyAnalyzer(), PrivacyMasker()


local_analyzer, local_masker = get_local_ml()


def parse_and_analyze_file(name: str, content: bytes):
    fname = name.lower()
    metadata = {"is_scanned": False, "ocr_used": False, "warning": None, "pages": 1}

    if fname.endswith(".txt"):
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("windows-1251", errors="ignore")
    elif fname.endswith(".pdf"):
        res = extract_text_from_pdf_detailed(content)
        text = str(res.get("text", ""))
        metadata = res
    elif fname.endswith(".docx"):
        text = extract_text_from_docx(content)
    elif fname.endswith((".png", ".jpg", ".jpeg")):
        res = extract_text_from_image_detailed(content)
        text = str(res.get("text", ""))
        metadata = res
    else:
        text = ""

    entities = local_analyzer.analyze(text)
    return text, entities, metadata


def add_manual_entities(text: str, existing_entities: list, query: str, ent_type: str) -> tuple:
    """Находит все вхождения заданной строки в тексте и добавляет их в список сущностей без пересечений."""
    clean_query = query.strip()
    if not clean_query or not text:
        return existing_entities, 0

    info = get_legal_info(ent_type)
    added = 0
    updated = list(existing_entities)

    for match in re.finditer(re.escape(clean_query), text):
        start, end = match.start(), match.end()
        overlaps = any(not (end <= e["start"] or start >= e["end"]) for e in updated)
        if overlaps:
            continue
        new_ent = {
            "value": match.group(),
            "type": ent_type,
            "start": start,
            "end": end,
            "risk_level": info["risk"],
            "legal_ground": info["ground"],
            "recommendation": info["recommendation"],
            "context_role": "Лицо" if ent_type == "FIO" else None,
            "action": "mask",
        }
        if ent_type == "FIO":
            lemma_surname, initials = local_analyzer._extract_fio_identity(new_ent["value"])
            new_ent["lemma_surname"] = lemma_surname
            new_ent["initials"] = initials
        updated.append(new_ent)
        added += 1

    updated.sort(key=lambda x: (x["start"], -x["end"]))
    return updated, added


# Боковая панель с правовой справкой и настройками оператора
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shield.png", width=64)
    st.title("LawLight Guard")
    operator_name = st.text_input("👤 Оператор (для отчёта ИБ)", value="Оператор")
    st.markdown("""
    **AI Privacy Guard** — локальный privacy-слой между пользователем и генеративным ИИ (ChatGPT, Claude и др.).
    
    ### ⚖️ Правовое соответствие (Законодательство РК):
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
      - *ст. 17 п. 2* — классификация как система низкой автономности (Human-in-the-loop)
    """)
    st.info("🔒 Все документы обрабатываются в локальном контуре. Исходные тексты и таблица демаскирования хранятся только в памяти вашей сессии.")

# Заголовок страницы
st.title("🛡️ AI Privacy Guard (LawLight)")
st.caption("Предотвращение несанкционированной утечки персональных данных во внешние генеративные сервисы")

# Инициализация состояния сессии
defaults = {
    "extracted_text": "",
    "entities": [],
    "masked_text": "",
    "mapping": {},
    "unmasked_text": "",
    "doc_name": "document",
    "upload_meta": {},
    "uploaded_docx_bytes": None,
    "masked_docx_bytes": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

tab_file, tab_paste = st.tabs(["📁 Загрузить файл (PDF / DOCX / TXT / Скан)", "📋 Вставить текст напрямую"])

with tab_file:
    uploaded_file = st.file_uploader(
        "Выберите документ",
        type=["txt", "pdf", "docx", "png", "jpg", "jpeg"],
        help="Поддерживаются договоры, иски, таблицы DOCX, PDF и сканы (при наличии Tesseract OCR)",
    )
    if uploaded_file is not None:
        if st.button("🚀 Извлечь текст и запустить Privacy-анализ", key="btn_upload", type="primary"):
            with st.spinner("Извлечение текста и NLP-анализ на соответствие Закону РК..."):
                raw_bytes = uploaded_file.getvalue()
                used_api = False
                if API_BASE_URL:
                    try:
                        files = {"file": (uploaded_file.name, raw_bytes, uploaded_file.type)}
                        response = requests.post(f"{API_BASE_URL}/upload", files=files, timeout=15)
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.extracted_text = data.get("extracted_text", "")
                            st.session_state.entities = data.get("entities", [])
                            st.session_state.upload_meta = data.get("metadata", {})
                            used_api = True
                    except Exception:
                        used_api = False

                if not used_api:
                    text, entities, meta = parse_and_analyze_file(uploaded_file.name, raw_bytes)
                    st.session_state.extracted_text = text
                    st.session_state.entities = entities
                    st.session_state.upload_meta = meta

                st.session_state.uploaded_docx_bytes = (
                    raw_bytes if uploaded_file.name.lower().endswith(".docx") else None
                )
                st.session_state.masked_text = ""
                st.session_state.mapping = {}
                st.session_state.unmasked_text = ""
                st.session_state.masked_docx_bytes = None
                st.session_state.doc_name = uploaded_file.name

                if st.session_state.extracted_text:
                    st.success(f"Документ обработан! Обнаружено сущностей: {len(st.session_state.entities)}")

with tab_paste:
    raw_input = st.text_area(
        "Вставьте текст договора или запроса сюда:",
        height=150,
        placeholder="ТОО МФО... БИН... ФИО... ИИН...",
    )
    if st.button("🔍 Проанализировать текст", key="btn_paste", type="primary"):
        if raw_input.strip():
            with st.spinner("NLP-анализ текста..."):
                used_api = False
                if API_BASE_URL:
                    try:
                        res = requests.post(f"{API_BASE_URL}/analyze-text", json={"text": raw_input}, timeout=10)
                        if res.status_code == 200:
                            data = res.json()
                            st.session_state.extracted_text = data.get("extracted_text", "")
                            st.session_state.entities = data.get("entities", [])
                            used_api = True
                    except Exception:
                        used_api = False

                if not used_api:
                    st.session_state.extracted_text = raw_input
                    st.session_state.entities = local_analyzer.analyze(raw_input)

                st.session_state.upload_meta = {}
                st.session_state.uploaded_docx_bytes = None
                st.session_state.masked_docx_bytes = None
                st.session_state.masked_text = ""
                st.session_state.mapping = {}
                st.session_state.unmasked_text = ""
                st.session_state.doc_name = "direct_text_input"
                st.success(f"Анализ завершён! Обнаружено сущностей: {len(st.session_state.entities)}")
        else:
            st.warning("Пожалуйста, введите текст для анализа.")

# Предупреждения по OCR / сканам
meta = st.session_state.get("upload_meta") or {}
if meta.get("ocr_used"):
    st.info("🔎 Обнаружен скан-документ: текст извлечён с помощью локального Tesseract OCR.")
if meta.get("warning"):
    st.warning(meta["warning"])

# Если текст загружен и проанализирован
if st.session_state.extracted_text:
    st.divider()

    crit_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Критичный")
    high_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Высокий")
    med_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Средний")
    low_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Низкий")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔴 Критический риск (ИИН/Паспорт)", crit_count)
    m2.metric("🟠 Высокий риск (ФИО/Конф.)", high_count)
    m3.metric("🟡 Средний риск (Тел/Email/Адрес/IBAN)", med_count)
    m4.metric("🟢 Низкий риск (БИН/Организации/Города)", low_count)

    col_orig, col_pdl = st.columns([1, 1.3])

    with col_orig:
        st.subheader("📄 Исходный текст документа")
        st.text_area("Оригинальный контент", st.session_state.extracted_text, height=520, disabled=True)

    with col_pdl:
        st.subheader("⚖️ Privacy Decision Layer")
        st.write("Проверьте найденные идентификаторы и выберите режим маскирования:")

        if st.session_state.entities:
            table_data = []
            for i, ent in enumerate(st.session_state.entities):
                table_data.append({
                    "№": i + 1,
                    "Значение": ent["value"],
                    "Категория": ent["type"],
                    "Уровень риска": ent.get("risk_level", "Средний"),
                    "Действие": ent.get("action", "mask"),
                    "Правовое основание": ent.get("legal_ground", ""),
                    "Рекомендация": ent.get("recommendation", ""),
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
                        width="small",
                    ),
                    "Правовое основание": st.column_config.TextColumn("Правовое основание (Законы РК)", width="large"),
                    "Рекомендация": st.column_config.TextColumn("Рекомендация", width="medium"),
                },
                disabled=["№", "Значение", "Категория", "Уровень риска", "Правовое основание", "Рекомендация"],
                width="stretch",
                height=360,
                key="editor",
            )

            for i in range(len(edited_df)):
                st.session_state.entities[i]["action"] = edited_df.iloc[i]["Действие"]
        else:
            st.success("✅ Персональные данные ограниченного доступа не найдены.")

        # Ручное добавление пропущенных фрагментов (Human-in-the-loop)
        with st.expander("➕ Добавить сущность вручную (если NLP пропустил)"):
            man_col1, man_col2 = st.columns([2, 1])
            with man_col1:
                manual_val = st.text_input("Точный фрагмент текста для скрытия", key="manual_val")
            with man_col2:
                manual_type = st.selectbox(
                    "Категория",
                    ["CUSTOM", "FIO", "IIN", "DOC", "PHONE", "EMAIL", "ADDRESS", "IBAN"],
                    key="manual_type",
                )
            if st.button("Добавить в таблицу", key="btn_add_manual"):
                updated, added_count = add_manual_entities(
                    st.session_state.extracted_text,
                    st.session_state.entities,
                    manual_val,
                    manual_type,
                )
                if added_count > 0:
                    st.session_state.entities = updated
                    st.success(f"Добавлено вхождений: {added_count}")
                    st.rerun()
                else:
                    st.warning("Фрагмент не найден в тексте или уже включён в таблицу.")

        if st.session_state.entities:
            if st.button("🛡️ Сформировать безопасную версию (Обезличить)", type="primary", use_container_width=True):
                with st.spinner("Контекстное маскирование..."):
                    used_api = False
                    if API_BASE_URL:
                        try:
                            payload = {
                                "text": st.session_state.extracted_text,
                                "entities": st.session_state.entities,
                            }
                            mask_res = requests.post(f"{API_BASE_URL}/mask", json=payload, timeout=10)
                            if mask_res.status_code == 200:
                                res_json = mask_res.json()
                                st.session_state.masked_text = res_json.get("masked_text", "")
                                st.session_state.mapping = res_json.get("mapping", {})
                                used_api = True
                        except Exception:
                            used_api = False

                    if not used_api:
                        masked, mapping = local_masker.mask_text_with_mapping(
                            st.session_state.extracted_text,
                            st.session_state.entities,
                        )
                        st.session_state.masked_text = masked
                        st.session_state.mapping = mapping

                    if st.session_state.uploaded_docx_bytes:
                        value_to_tag, _ = local_masker.compute_mappings(st.session_state.entities)
                        st.session_state.masked_docx_bytes = mask_docx_bytes(
                            st.session_state.uploaded_docx_bytes,
                            st.session_state.entities,
                            value_to_tag,
                        )

                    report = build_audit_report(st.session_state.doc_name, st.session_state.entities, operator_name)
                    append_audit_log(report["summary"])
                    st.success("Безопасная версия готова к отправке в ИИ!")

# Блок результатов: Безопасный текст, Аудит-отчет и Обратное демаскирование
if st.session_state.masked_text:
    st.divider()
    st.header("✅ Результаты обработки")

    report = build_audit_report(st.session_state.doc_name, st.session_state.entities, operator_name)
    res_col1, res_col2 = st.columns([1.2, 0.8])

    with res_col1:
        st.subheader("🤖 Безопасный текст для передачи в ChatGPT / Claude")
        st.text_area(
            "Скопируйте этот текст в промпт внешнего LLM",
            st.session_state.masked_text,
            height=380,
        )
        dl_col1, dl_col2 = st.columns(2)
        with dl_col1:
            st.download_button(
                label="📥 Скачать безопасный текст (.txt)",
                data=st.session_state.masked_text,
                file_name=f"safe_{st.session_state.doc_name}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with dl_col2:
            if st.session_state.masked_docx_bytes:
                st.download_button(
                    label="📄 Скачать обезличенный DOCX",
                    data=st.session_state.masked_docx_bytes,
                    file_name=f"safe_{st.session_state.doc_name}",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )

    with res_col2:
        st.subheader("📋 Privacy Audit Report")
        st.caption("Отчет для службы информационной безопасности (ст. 16, 17, 23-2 Закона РК «О ПД»)")
        if report["summary"]["compliant"]:
            st.success(report["summary"]["status"])
        else:
            st.error(report["summary"]["status"])

        st.markdown(report["markdown"])
        r_col1, r_col2 = st.columns(2)
        with r_col1:
            st.download_button(
                label="📑 Отчет (.md)",
                data=report["markdown"],
                file_name=f"privacy_report_{st.session_state.doc_name}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with r_col2:
            st.download_button(
                label="🧾 Отчет (.json)",
                data=report["json_str"],
                file_name=f"privacy_report_{st.session_state.doc_name}.json",
                mime="application/json",
                use_container_width=True,
            )

    # Блок обратного демаскирования (Re-hydration)
    st.divider()
    st.subheader("🔄 Обратное демаскирование (ответ от ChatGPT / Claude)")
    st.caption("Вставьте ответ внешнего ИИ, содержащий токены вида `[Заказчик_1]`, `[ИИН_1]` — система вернёт реальные данные локально в браузере.")

    if st.session_state.mapping:
        with st.expander("🔑 Локальная таблица соответствий текущей сессии"):
            map_df = pd.DataFrame(
                [{"Токен": k, "Исходное значение": v} for k, v in st.session_state.mapping.items()]
            )
            st.dataframe(map_df, use_container_width=True, hide_index=True)

    llm_response = st.text_area(
        "Ответ от внешнего ИИ с токенами:",
        height=160,
        placeholder="Например: [Заказчик_1] обязан уведомить [Водитель_1] по телефону [Телефон_1]...",
        key="llm_response_input",
    )
    if st.button("🔓 Восстановить реальные данные", key="btn_unmask"):
        if llm_response.strip():
            used_api = False
            if API_BASE_URL:
                try:
                    u_res = requests.post(
                        f"{API_BASE_URL}/unmask",
                        json={"text": llm_response, "mapping": st.session_state.mapping},
                        timeout=10,
                    )
                    if u_res.status_code == 200:
                        st.session_state.unmasked_text = u_res.json().get("unmasked_text", "")
                        used_api = True
                except Exception:
                    used_api = False

            if not used_api:
                st.session_state.unmasked_text = local_masker.unmask_text(llm_response, st.session_state.mapping)

    if st.session_state.unmasked_text:
        st.text_area(
            "Восстановленный итоговый текст:",
            st.session_state.unmasked_text,
            height=200,
        )
        st.download_button(
            label="📥 Скачать восстановленный ответ (.txt)",
            data=st.session_state.unmasked_text,
            file_name=f"restored_{st.session_state.doc_name}.txt",
            mime="text/plain",
        )

# Локальный журнал аудита (только метаданные, без ПД)
st.divider()
with st.expander("📜 Журнал аудита (локальная история без сохранения ПД)"):
    logs = get_recent_audit_logs(limit=20)
    if logs:
        st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
    else:
        st.caption("Журнал пока пуст. Записи появятся после первого обезличивания документа.")
