import html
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

try:
    from frontend.i18n import DEMO_CONTRACTS, LANGUAGES, get_localized_legal, get_localized_risk, t
except ImportError:
    from i18n import DEMO_CONTRACTS, LANGUAGES, get_localized_legal, get_localized_risk, t

st.set_page_config(
    page_title="AI Privacy Guard | LawLight",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = os.getenv("PRIVACY_GUARD_API_URL", "").rstrip("/")
TUTORIAL_ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "tutorial")


@st.cache_resource(show_spinner="Loading local NLP models...")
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


_RISK_STYLES = {
    "Критичный": ("rgba(239, 68, 68, 0.22)", "#ef4444", "#dc2626"),
    "Высокий": ("rgba(249, 115, 22, 0.22)", "#f97316", "#ea580c"),
    "Средний": ("rgba(234, 179, 8, 0.22)", "#eab308", "#ca8a04"),
    "Низкий": ("rgba(16, 185, 129, 0.18)", "#10b981", "#059669"),
}


def render_highlighted_html(text: str, entities: list, lang: str) -> str:
    """Рендерит исходный текст с цветной подсветкой найденных ПД и защитой от XSS (html.escape)."""
    if not text:
        return ""

    parts = []
    cursor = 0
    for ent in sorted(entities or [], key=lambda x: (x["start"], -x["end"])):
        start = max(ent.get("start", 0), cursor)
        end = min(ent.get("end", 0), len(text))
        if end <= start:
            continue

        if start > cursor:
            parts.append(html.escape(text[cursor:start]))

        risk_ru = ent.get("risk_level", "Средний")
        bg, border, badge_bg = _RISK_STYLES.get(risk_ru, _RISK_STYLES["Средний"])
        action = ent.get("action", "mask")
        border_style = "dashed" if action == "keep" else "solid"
        opacity = "0.65" if action == "keep" else "1.0"

        etype = html.escape(str(ent.get("type", "")), quote=True)
        loc_risk = get_localized_risk(risk_ru, lang)
        loc_ground, _ = get_localized_legal(
            ent.get("type", ""), lang, ent.get("legal_ground", ""), ent.get("recommendation", "")
        )
        tooltip = html.escape(f"{etype} | {loc_risk} | {action.upper()} — {loc_ground}", quote=True)
        span_html = html.escape(text[start:end])

        parts.append(
            f'<mark title="{tooltip}" style="background:{bg};border:1px {border_style} {border};'
            f'border-radius:4px;padding:1px 4px;color:inherit;opacity:{opacity};">'
            f'{span_html}'
            f'<sup style="background:{badge_bg};color:#ffffff;font-size:0.65em;padding:0 4px;'
            f'border-radius:3px;margin-left:3px;font-weight:600;">{etype}</sup></mark>'
        )
        cursor = end

    if cursor < len(text):
        parts.append(html.escape(text[cursor:]))

    body = "".join(parts)
    return (
        '<div style="height:490px;overflow-y:auto;white-space:pre-wrap;line-height:1.65;'
        'padding:14px;border-radius:8px;border:1px solid rgba(128,128,128,0.28);'
        'font-size:0.93rem;">'
        f"{body}</div>"
    )


def render_tutorial_tab(lang: str) -> None:
    """Отображает пошаговую инструкцию с реальными скриншотами приложения."""
    st.subheader(t(lang, "tut_title"))
    st.write(t(lang, "tut_intro"))
    st.divider()

    steps = [
        ("tut_s1_title", "tut_s1_body", "step1_upload.png", "tut_s1_caption"),
        ("tut_s2_title", "tut_s2_body", "step2_pdl.png", "tut_s2_caption"),
        ("tut_s3_title", "tut_s3_body", "step3_masked.png", "tut_s3_caption"),
        ("tut_s4_title", "tut_s4_body", "step4_unmask.png", "tut_s4_caption"),
    ]

    for title_key, body_key, img_name, cap_key in steps:
        st.markdown(f"### {t(lang, title_key)}")
        st.markdown(t(lang, body_key))
        img_path = os.path.join(TUTORIAL_ASSETS_DIR, img_name)
        if os.path.isfile(img_path):
            st.image(img_path, caption=t(lang, cap_key), use_container_width=True)
        st.divider()

    st.info(f"**{t(lang, 'tut_tips_title')}**\n\n{t(lang, 'tut_tips_body')}")


def render_workspace_tab(lang: str, operator_name: str) -> None:
    """Отображает основную рабочую область анализа, маскирования и демаскирования."""
    # Панель быстрого старта с демо-договорами (RU / KZ / EN)
    st.caption(t(lang, "demo_bar_label"))
    d_col1, d_col2, d_col3 = st.columns(3)
    demo_clicked = None
    with d_col1:
        if st.button(t(lang, "btn_demo_ru"), key="btn_demo_ru", use_container_width=True):
            demo_clicked = "ru"
    with d_col2:
        if st.button(t(lang, "btn_demo_kz"), key="btn_demo_kz", use_container_width=True):
            demo_clicked = "kk"
    with d_col3:
        if st.button(t(lang, "btn_demo_en"), key="btn_demo_en", use_container_width=True):
            demo_clicked = "en"

    if demo_clicked:
        demo_text = DEMO_CONTRACTS[demo_clicked]
        st.session_state.extracted_text = demo_text
        st.session_state.entities = local_analyzer.analyze(demo_text)
        st.session_state.upload_meta = {}
        st.session_state.uploaded_docx_bytes = None
        st.session_state.masked_docx_bytes = None
        st.session_state.masked_text = ""
        st.session_state.mapping = {}
        st.session_state.unmasked_text = ""
        st.session_state.doc_name = f"demo_contract_{demo_clicked}.txt"
        st.success(t(lang, "demo_loaded", count=len(st.session_state.entities)))

    tab_file, tab_paste = st.tabs([t(lang, "tab_file"), t(lang, "tab_paste")])

    with tab_file:
        uploaded_file = st.file_uploader(
            t(lang, "file_uploader_label"),
            type=["txt", "pdf", "docx", "png", "jpg", "jpeg"],
            help=t(lang, "file_uploader_help"),
        )
        if uploaded_file is not None:
            if st.button(t(lang, "btn_upload"), key="btn_upload", type="primary"):
                with st.spinner(t(lang, "spinner_upload")):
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
                        st.success(t(lang, "upload_success", count=len(st.session_state.entities)))

    with tab_paste:
        raw_input = st.text_area(
            t(lang, "paste_label"),
            height=150,
            placeholder=t(lang, "paste_placeholder"),
        )
        if st.button(t(lang, "btn_paste"), key="btn_paste", type="primary"):
            if raw_input.strip():
                with st.spinner(t(lang, "spinner_paste")):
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
                    st.success(t(lang, "paste_success", count=len(st.session_state.entities)))
            else:
                st.warning(t(lang, "paste_empty_warn"))

    # Предупреждения по OCR / сканам
    meta = st.session_state.get("upload_meta") or {}
    if meta.get("ocr_used"):
        st.info(t(lang, "ocr_used_info"))
    if meta.get("is_scanned") and not meta.get("ocr_used"):
        st.warning(t(lang, "ocr_missing_warning"))
    elif meta.get("warning"):
        st.warning(meta["warning"])

    # Если текст загружен и проанализирован
    if st.session_state.extracted_text:
        st.divider()

        crit_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Критичный")
        high_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Высокий")
        med_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Средний")
        low_count = sum(1 for e in st.session_state.entities if e.get("risk_level") == "Низкий")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric(t(lang, "metric_crit"), crit_count)
        m2.metric(t(lang, "metric_high"), high_count)
        m3.metric(t(lang, "metric_med"), med_count)
        m4.metric(t(lang, "metric_low"), low_count)

        col_orig, col_pdl = st.columns([1, 1.3])

        with col_orig:
            st.subheader(t(lang, "orig_subheader"))
            orig_tab_hl, orig_tab_plain = st.tabs([t(lang, "view_highlighted"), t(lang, "view_plain")])
            with orig_tab_hl:
                st.caption(
                    f"🔴 {t(lang, 'legend_crit')}  •  🟠 {t(lang, 'legend_high')}  •  "
                    f"🟡 {t(lang, 'legend_med')}  •  🟢 {t(lang, 'legend_low')}"
                )
                st.markdown(
                    render_highlighted_html(st.session_state.extracted_text, st.session_state.entities, lang),
                    unsafe_allow_html=True,
                )
            with orig_tab_plain:
                st.text_area(t(lang, "orig_text_label"), st.session_state.extracted_text, height=490, disabled=True)

        with col_pdl:
            st.subheader(t(lang, "pdl_subheader"))
            st.write(t(lang, "pdl_desc"))

            if st.session_state.entities:
                col_num = t(lang, "col_num")
                col_value = t(lang, "col_value")
                col_category = t(lang, "col_category")
                col_risk = t(lang, "col_risk")
                col_action = t(lang, "col_action")
                col_legal = t(lang, "col_legal")
                col_rec = t(lang, "col_rec")

                table_data = []
                for i, ent in enumerate(st.session_state.entities):
                    loc_ground, loc_rec = get_localized_legal(
                        ent["type"],
                        lang,
                        ent.get("legal_ground", ""),
                        ent.get("recommendation", ""),
                    )
                    table_data.append({
                        col_num: i + 1,
                        col_value: ent["value"],
                        col_category: ent["type"],
                        col_risk: get_localized_risk(ent.get("risk_level", "Средний"), lang),
                        col_action: ent.get("action", "mask"),
                        col_legal: loc_ground,
                        col_rec: loc_rec,
                    })

                df = pd.DataFrame(table_data)

                edited_df = st.data_editor(
                    df,
                    column_config={
                        col_num: st.column_config.NumberColumn(col_num, width="small"),
                        col_value: st.column_config.TextColumn(col_value, width="medium"),
                        col_category: st.column_config.TextColumn(col_category, width="small"),
                        col_risk: st.column_config.TextColumn(col_risk, width="small"),
                        col_action: st.column_config.SelectboxColumn(
                            col_action,
                            help=t(lang, "col_action_help"),
                            options=["mask", "keep"],
                            required=True,
                            width="small",
                        ),
                        col_legal: st.column_config.TextColumn(t(lang, "col_legal_hdr"), width="large"),
                        col_rec: st.column_config.TextColumn(col_rec, width="medium"),
                    },
                    disabled=[col_num, col_value, col_category, col_risk, col_legal, col_rec],
                    width="stretch",
                    height=360,
                    key=f"editor_{lang}",
                )

                for i in range(len(edited_df)):
                    st.session_state.entities[i]["action"] = edited_df.iloc[i][col_action]
            else:
                st.success(t(lang, "no_entities_ok"))

            # Ручное добавление пропущенных фрагментов (Human-in-the-loop)
            with st.expander(t(lang, "manual_expander")):
                man_col1, man_col2 = st.columns([2, 1])
                with man_col1:
                    manual_val = st.text_input(t(lang, "manual_input"), key="manual_val")
                with man_col2:
                    manual_type = st.selectbox(
                        t(lang, "manual_category"),
                        ["CUSTOM", "FIO", "IIN", "CARD", "DOC", "PHONE", "EMAIL", "ADDRESS", "IBAN", "CAR_PLATE"],
                        key="manual_type",
                    )
                if st.button(t(lang, "manual_btn"), key="btn_add_manual"):
                    updated, added_count = add_manual_entities(
                        st.session_state.extracted_text,
                        st.session_state.entities,
                        manual_val,
                        manual_type,
                    )
                    if added_count > 0:
                        st.session_state.entities = updated
                        st.success(t(lang, "manual_added", count=added_count))
                        st.rerun()
                    else:
                        st.warning(t(lang, "manual_not_found"))

            if st.session_state.entities:
                if st.button(t(lang, "btn_mask"), type="primary", use_container_width=True):
                    with st.spinner(t(lang, "spinner_mask")):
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

                        report = build_audit_report(
                            st.session_state.doc_name, st.session_state.entities, operator_name, lang=lang
                        )
                        append_audit_log(report["summary"])
                        st.success(t(lang, "mask_success"))

    # Блок результатов: Безопасный текст, Аудит-отчет и Обратное демаскирование
    if st.session_state.masked_text:
        st.divider()
        st.header(t(lang, "results_header"))

        report = build_audit_report(
            st.session_state.doc_name, st.session_state.entities, operator_name, lang=lang
        )
        res_col1, res_col2 = st.columns([1.2, 0.8])

        with res_col1:
            st.subheader(t(lang, "safe_text_subheader"))
            safe_tab_cp, safe_tab_ed = st.tabs([t(lang, "safe_tab_copy"), t(lang, "safe_tab_edit")])
            with safe_tab_cp:
                st.caption(t(lang, "safe_copy_hint"))
                st.code(st.session_state.masked_text, language=None)
            with safe_tab_ed:
                st.text_area(
                    t(lang, "safe_text_label"),
                    st.session_state.masked_text,
                    height=380,
                )
            dl_col1, dl_col2 = st.columns(2)
            with dl_col1:
                st.download_button(
                    label=t(lang, "btn_dl_txt"),
                    data=st.session_state.masked_text,
                    file_name=f"safe_{st.session_state.doc_name}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with dl_col2:
                if st.session_state.masked_docx_bytes:
                    st.download_button(
                        label=t(lang, "btn_dl_docx"),
                        data=st.session_state.masked_docx_bytes,
                        file_name=f"safe_{st.session_state.doc_name}",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                    )

        with res_col2:
            st.subheader(t(lang, "audit_subheader"))
            st.caption(t(lang, "audit_caption"))
            if report["summary"]["compliant"]:
                st.success(report["summary"]["status"])
            else:
                st.error(report["summary"]["status"])

            st.markdown(report["markdown"])
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                st.download_button(
                    label=t(lang, "btn_dl_md"),
                    data=report["markdown"],
                    file_name=f"privacy_report_{st.session_state.doc_name}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with r_col2:
                st.download_button(
                    label=t(lang, "btn_dl_json"),
                    data=report["json_str"],
                    file_name=f"privacy_report_{st.session_state.doc_name}.json",
                    mime="application/json",
                    use_container_width=True,
                )

        # Блок обратного демаскирования (Re-hydration)
        st.divider()
        st.subheader(t(lang, "unmask_subheader"))
        st.caption(t(lang, "unmask_caption"))

        if st.session_state.mapping:
            with st.expander(t(lang, "mapping_expander")):
                map_df = pd.DataFrame(
                    [{t(lang, "col_token"): k, t(lang, "col_original"): v} for k, v in st.session_state.mapping.items()]
                )
                st.dataframe(map_df, use_container_width=True, hide_index=True)

        llm_response = st.text_area(
            t(lang, "llm_input_label"),
            height=160,
            placeholder=t(lang, "llm_input_placeholder"),
            key="llm_response_input",
        )
        if st.button(t(lang, "btn_unmask"), key="btn_unmask"):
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
            un_tab_cp, un_tab_ed = st.tabs([t(lang, "unmasked_tab_copy"), t(lang, "unmasked_tab_edit")])
            with un_tab_cp:
                st.caption(t(lang, "safe_copy_hint"))
                st.code(st.session_state.unmasked_text, language=None)
            with un_tab_ed:
                st.text_area(
                    t(lang, "unmasked_label"),
                    st.session_state.unmasked_text,
                    height=200,
                )
            st.download_button(
                label=t(lang, "btn_dl_unmasked"),
                data=st.session_state.unmasked_text,
                file_name=f"restored_{st.session_state.doc_name}.txt",
                mime="text/plain",
            )

    # Локальный журнал аудита (только метаданные, без ПД)
    st.divider()
    with st.expander(t(lang, "log_expander")):
        logs = get_recent_audit_logs(limit=20)
        if logs:
            logs_df = pd.DataFrame(logs).rename(columns={
                "timestamp": t(lang, "log_col_timestamp"),
                "operator": t(lang, "log_col_operator"),
                "doc_name": t(lang, "log_col_doc"),
                "compliant": t(lang, "log_col_compliant"),
                "total": t(lang, "log_col_total"),
                "masked": t(lang, "log_col_masked"),
                "crit_unmasked": t(lang, "log_col_crit_unmasked"),
                "high_unmasked": t(lang, "log_col_high_unmasked"),
            })
            st.dataframe(logs_df, use_container_width=True, hide_index=True)
        else:
            st.caption(t(lang, "log_empty"))


# Боковая панель с выбором языка, оператором и правовой справкой
with st.sidebar:
    lang = st.selectbox(
        "🌐 Язык / Тіл / Language",
        options=list(LANGUAGES.keys()),
        format_func=lambda code: LANGUAGES[code],
        key="ui_lang",
    )
    st.image("https://img.icons8.com/fluency/96/shield.png", width=64)
    st.title("LawLight Guard")
    operator_name = st.text_input(t(lang, "operator_label"), value=t(lang, "operator_default"))
    st.markdown(t(lang, "sidebar_intro"))
    st.markdown(t(lang, "sidebar_legal_md"))
    st.info(t(lang, "sidebar_local_info"))

# Заголовок страницы
st.title(t(lang, "app_title"))
st.caption(t(lang, "app_caption"))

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

# Верхнеуровневые вкладки: Рабочая область и Туториал
main_tab_work, main_tab_tut = st.tabs([t(lang, "main_tab_workspace"), t(lang, "main_tab_tutorial")])

with main_tab_work:
    render_workspace_tab(lang, operator_name)

with main_tab_tut:
    render_tutorial_tab(lang)
