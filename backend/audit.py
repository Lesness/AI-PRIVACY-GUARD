import json
import os
import tempfile
from collections import Counter
from datetime import datetime
from typing import Dict, List, Optional

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_LOG_PATH = os.path.join(ROOT_DIR, "audit_logs.jsonl")

_REPORT_TEXTS = {
    "ru": {
        "autonomy": "Низкая (п. 2 ст. 17 Закона РК «Об искусственном интеллекте»)",
        "ok_status": (
            "Требования ст. 16 и ст. 17 Закона РК «О персональных данных и их защите» соблюдены: "
            "все выявленные критические и высокие идентификаторы обезличены."
        ),
        "warn_status": (
            "ВНИМАНИЕ! Риск нарушения ст. 16 Закона РК «О персональных данных и их защите»: "
            "оставлены необезличенными критических — {crit_unmasked}, высоких (ФИО/конф.) — {high_unmasked}. "
            "Передача во внешние LLM без согласия субъекта не рекомендуется."
        ),
        "no_pd": "- Персональные данные не обнаружены",
        "cat_line": "- `{cat}`: всего {total}, обезличено {masked}, оставлено {kept}",
        "cross_ok": "предотвращена отправка критических ПД на зарубежные серверы LLM.",
        "cross_warn": "ВНИМАНИЕ — часть критических/высоких данных оставлена в тексте оператором.",
        "md_template": """# Privacy Audit Report (LawLight)
**Дата и время обработки:** {timestamp}  
**Оператор:** `{operator}`  
**Документ:** `{doc_name}`  
**Степень автономности:** {autonomy}  
**Статус соответствия:** {status_text}

### Сводка деперсонализации:
- **Всего сущностей обнаружено:** {total}
- **Обезличено (замаскировано):** {masked}
- **Оставлено в документе:** {kept}
- **Критических идентификаторов:** {crit_masked} из {crit_total} обезличено (незамаскировано: {crit_unmasked})
- **Идентификаторов высокого риска (ФИО/конф.):** {high_masked} из {high_total} обезличено (незамаскировано: {high_unmasked})
- **Данных среднего риска (Тел/Email/Адрес/IBAN):** {med_masked} из {med_total} обезличено
- **Данных низкого риска (БИН/Орг/Локации):** {low_masked} из {low_total} обезличено

### Разбивка по категориям:
{cat_lines}

### Примененные правовые режимы (РК):
- **Обезличивание (ст. 17 Закона о ПД):** контекстная замена на ролевые токены (`[Заказчик_1]`, `[ИИН_1]`, `[Адрес_1]`).
- **Контроль трансграничной передачи (ст. 16 Закона о ПД):** {cross_border}
""",
    },
    "kk": {
        "autonomy": "Төмен («Жасанды интеллект туралы» ҚР Заңы 17-бап 2-т.)",
        "ok_status": (
            "«Дербес деректер және оларды қорғау туралы» ҚР Заңының 16 және 17-баптарының талаптары сақталды: "
            "анықталған барлық сыни және жоғары тәуекелді сәйкестендіргіштер иесіздендірілді."
        ),
        "warn_status": (
            "НАЗАР АУДАРЫҢЫЗ! «Дербес деректер және оларды қорғау туралы» ҚР Заңының 16-бабын бұзу тәуекелі: "
            "иесіздендірілмеген сыни деректер — {crit_unmasked}, жоғары тәуекелді (Аты-жөні/құпия) — {high_unmasked}. "
            "Субъектінің келісімінсіз сыртқы LLM-ге жіберу ұсынылмайды."
        ),
        "no_pd": "- Дербес деректер табылған жоқ",
        "cat_line": "- `{cat}`: барлығы {total}, иесіздендірілді {masked}, қалдырылды {kept}",
        "cross_ok": "сыни дербес деректерді шетелдік LLM серверлеріне жіберу болдырылмады.",
        "cross_warn": "НАЗАР АУДАРЫҢЫЗ — сыни/жоғары деректердің бір бөлігін оператор мәтінде ашық қалдырды.",
        "md_template": """# Privacy Audit Report (LawLight)
**Өңдеу күні мен уақыты:** {timestamp}  
**Оператор:** `{operator}`  
**Құжат:** `{doc_name}`  
**Дербестік деңгейі:** {autonomy}  
**Сәйкестік мәртебесі:** {status_text}

### Иесіздендіру жиынтығы:
- **Барлық анықталған нысандар:** {total}
- **Иесіздендірілген (бүркемеленген):** {masked}
- **Құжатта қалдырылған:** {kept}
- **Сыни сәйкестендіргіштер:** {crit_total} ішінен {crit_masked} иесіздендірілді (ашық қалғаны: {crit_unmasked})
- **Жоғары тәуекелді деректер (Аты-жөні/құпия):** {high_total} ішінен {high_masked} иесіздендірілді (ашық қалғаны: {high_unmasked})
- **Орташа тәуекелді деректер (Тел/Email/Мекенжай/IBAN):** {med_total} ішінен {med_masked} иесіздендірілді
- **Төмен тәуекелді деректер (БСН/Ұйымдар/Қалалар):** {low_total} ішінен {low_masked} иесіздендірілді

### Санаттар бойынша бөлу:
{cat_lines}

### Қолданылған құқықтық режимдер (ҚР):
- **Иесіздендіру (ДД туралы Заңның 17-бабы):** рөлдік токендерге контекстік ауыстыру (`[Заказчик_1]`, `[ИИН_1]`, `[Адрес_1]`).
- **Трансшекаралық беруді бақылау (ДД туралы Заңның 16-бабы):** {cross_border}
""",
    },
    "en": {
        "autonomy": 'Low (Art. 17 para. 2 RK Law "On Artificial Intelligence")',
        "ok_status": (
            'Requirements of Arts. 16 & 17 of the RK Law "On Personal Data and Their Protection" met: '
            "all detected critical and high-risk identifiers are depersonalized."
        ),
        "warn_status": (
            'WARNING! Risk of violating Art. 16 of the RK Law "On Personal Data and Their Protection": '
            "left unmasked critical — {crit_unmasked}, high-risk (Name/Conf.) — {high_unmasked}. "
            "Sending to external LLMs without subject consent is not recommended."
        ),
        "no_pd": "- No personal data detected",
        "cat_line": "- `{cat}`: total {total}, masked {masked}, kept {kept}",
        "cross_ok": "sending critical personal data to foreign LLM servers was prevented.",
        "cross_warn": "WARNING — some critical/high-risk data was intentionally kept unmasked by the operator.",
        "md_template": """# Privacy Audit Report (LawLight)
**Timestamp:** {timestamp}  
**Operator:** `{operator}`  
**Document:** `{doc_name}`  
**Autonomy Level:** {autonomy}  
**Compliance Status:** {status_text}

### Depersonalization Summary:
- **Total entities detected:** {total}
- **Depersonalized (masked):** {masked}
- **Retained in document:** {kept}
- **Critical identifiers:** {crit_masked} of {crit_total} masked (unmasked: {crit_unmasked})
- **High-risk identifiers (Full Name/Conf.):** {high_masked} of {high_total} masked (unmasked: {high_unmasked})
- **Medium-risk data (Phone/Email/Address/IBAN):** {med_masked} of {med_total} masked
- **Low-risk data (BIN/Org/Locations):** {low_masked} of {low_total} masked

### Breakdown by Category:
{cat_lines}

### Applied Legal Safeguards (RK Law):
- **Depersonalization (Art. 17 Personal Data Law):** contextual role-preserving replacement (`[Заказчик_1]`, `[ИИН_1]`, `[Адрес_1]`).
- **Cross-border transfer control (Art. 16 Personal Data Law):** {cross_border}
""",
    },
}


def _resolve_log_path(log_path: Optional[str] = None) -> str:
    if log_path:
        return log_path
    env_path = os.getenv("PRIVACY_GUARD_AUDIT_LOG")
    if env_path:
        return env_path
    return DEFAULT_LOG_PATH


def build_audit_report(
    doc_name: str,
    entities: List[dict],
    operator_name: str = "Оператор",
    lang: str = "ru",
) -> Dict[str, object]:
    """
    Формирует честный аудит-отчёт о деперсонализации без сохранения исходных значений ПД.
    Поддерживает локализацию на ru, kk и en.
    """
    texts = _REPORT_TEXTS.get(lang, _REPORT_TEXTS["ru"])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(entities)
    masked = sum(1 for e in entities if e.get("action") == "mask")
    kept = total - masked

    def _stats_for_risk(risk_name: str):
        items = [e for e in entities if e.get("risk_level") == risk_name]
        m = sum(1 for e in items if e.get("action") == "mask")
        return len(items), m, len(items) - m

    crit_total, crit_masked, crit_unmasked = _stats_for_risk("Критичный")
    high_total, high_masked, high_unmasked = _stats_for_risk("Высокий")
    med_total, med_masked, med_unmasked = _stats_for_risk("Средний")
    low_total, low_masked, low_unmasked = _stats_for_risk("Низкий")

    compliant = (crit_unmasked == 0 and high_unmasked == 0)

    by_category: Dict[str, Dict[str, int]] = {}
    cat_counts = Counter(e.get("type", "UNKNOWN") for e in entities)
    for cat in sorted(cat_counts.keys()):
        cat_items = [e for e in entities if e.get("type") == cat]
        cat_m = sum(1 for e in cat_items if e.get("action") == "mask")
        by_category[cat] = {"total": len(cat_items), "masked": cat_m, "kept": len(cat_items) - cat_m}

    if compliant:
        status_text = texts["ok_status"]
    else:
        status_text = texts["warn_status"].format(
            crit_unmasked=crit_unmasked,
            high_unmasked=high_unmasked,
        )

    summary = {
        "timestamp": timestamp,
        "doc_name": doc_name,
        "operator": operator_name.strip() or "Оператор",
        "lang": lang if lang in _REPORT_TEXTS else "ru",
        "autonomy_level": texts["autonomy"],
        "compliant": compliant,
        "status": status_text,
        "counts": {
            "total": total,
            "masked": masked,
            "kept": kept,
            "critical": {"total": crit_total, "masked": crit_masked, "unmasked": crit_unmasked},
            "high": {"total": high_total, "masked": high_masked, "unmasked": high_unmasked},
            "medium": {"total": med_total, "masked": med_masked, "unmasked": med_unmasked},
            "low": {"total": low_total, "masked": low_masked, "unmasked": low_unmasked},
        },
        "by_category": by_category,
    }

    cat_lines = "\n".join(
        texts["cat_line"].format(cat=cat, total=st["total"], masked=st["masked"], kept=st["kept"])
        for cat, st in by_category.items()
    )
    if not cat_lines:
        cat_lines = texts["no_pd"]

    markdown = texts["md_template"].format(
        timestamp=timestamp,
        operator=summary["operator"],
        doc_name=doc_name,
        autonomy=texts["autonomy"],
        status_text=status_text,
        total=total,
        masked=masked,
        kept=kept,
        crit_masked=crit_masked,
        crit_total=crit_total,
        crit_unmasked=crit_unmasked,
        high_masked=high_masked,
        high_total=high_total,
        high_unmasked=high_unmasked,
        med_masked=med_masked,
        med_total=med_total,
        low_masked=low_masked,
        low_total=low_total,
        cat_lines=cat_lines,
        cross_border=texts["cross_ok"] if compliant else texts["cross_warn"],
    )

    return {
        "summary": summary,
        "markdown": markdown,
        "json_str": json.dumps(summary, ensure_ascii=False, indent=2),
    }


def append_audit_log(summary: dict, log_path: Optional[str] = None) -> str:
    """Дописывает метаданные обработки (без ПД) в локальный JSONL-журнал."""
    target = _resolve_log_path(log_path)
    record = {
        "timestamp": summary.get("timestamp"),
        "operator": summary.get("operator"),
        "doc_name": summary.get("doc_name"),
        "compliant": summary.get("compliant"),
        "total": summary.get("counts", {}).get("total", 0),
        "masked": summary.get("counts", {}).get("masked", 0),
        "crit_unmasked": summary.get("counts", {}).get("critical", {}).get("unmasked", 0),
        "high_unmasked": summary.get("counts", {}).get("high", {}).get("unmasked", 0),
    }
    line = json.dumps(record, ensure_ascii=False) + "\n"
    try:
        parent = os.path.dirname(target)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(target, "a", encoding="utf-8") as f:
            f.write(line)
        return target
    except OSError:
        fallback = os.path.join(tempfile.gettempdir(), "lawlight_audit_logs.jsonl")
        with open(fallback, "a", encoding="utf-8") as f:
            f.write(line)
        return fallback


def get_recent_audit_logs(limit: int = 20, log_path: Optional[str] = None) -> List[dict]:
    """Читает последние записи из локального JSONL-журнала аудита."""
    candidates = [_resolve_log_path(log_path), os.path.join(tempfile.gettempdir(), "lawlight_audit_logs.jsonl")]
    target = next((p for p in candidates if p and os.path.isfile(p)), None)
    if not target:
        return []

    records: List[dict] = []
    try:
        with open(target, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []

    return list(reversed(records[-limit:]))
