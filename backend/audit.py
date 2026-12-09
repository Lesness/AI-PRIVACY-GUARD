import json
import os
import tempfile
from collections import Counter
from datetime import datetime
from typing import Dict, List, Optional

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_LOG_PATH = os.path.join(ROOT_DIR, "audit_logs.jsonl")


def _resolve_log_path(log_path: Optional[str] = None) -> str:
    if log_path:
        return log_path
    env_path = os.getenv("PRIVACY_GUARD_AUDIT_LOG")
    if env_path:
        return env_path
    return DEFAULT_LOG_PATH


def build_audit_report(doc_name: str, entities: List[dict], operator_name: str = "Оператор") -> Dict[str, object]:
    """
    Формирует честный аудит-отчёт о деперсонализации без сохранения исходных значений ПД.
    Проверяет, не остались ли критические или высокие ПД открытыми (unmasked).
    """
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
        status_text = (
            "Требования ст. 16 и ст. 17 Закона РК «О персональных данных и их защите» соблюдены: "
            "все выявленные критические и высокие идентификаторы обезличены."
        )
    else:
        status_text = (
            f"ВНИМАНИЕ! Риск нарушения ст. 16 Закона РК «О персональных данных и их защите»: "
            f"оставлены необезличенными критических — {crit_unmasked}, высоких (ФИО/конф.) — {high_unmasked}. "
            f"Передача во внешние LLM без согласия субъекта не рекомендуется."
        )

    summary = {
        "timestamp": timestamp,
        "doc_name": doc_name,
        "operator": operator_name.strip() or "Оператор",
        "autonomy_level": "Низкая (п. 2 ст. 17 Закона РК «Об искусственном интеллекте»)",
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
        f"- `{cat}`: всего {st['total']}, обезличено {st['masked']}, оставлено {st['kept']}"
        for cat, st in by_category.items()
    )
    if not cat_lines:
        cat_lines = "- Персональные данные не обнаружены"

    markdown = f"""# Privacy Audit Report (LawLight)
**Дата и время обработки:** {timestamp}  
**Оператор:** `{summary['operator']}`  
**Документ:** `{doc_name}`  
**Степень автономности:** {summary['autonomy_level']}  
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
- **Контроль трансграничной передачи (ст. 16 Закона о ПД):** {'предотвращена отправка критических ПД на зарубежные серверы LLM.' if compliant else 'ВНИМАНИЕ — часть критических/высоких данных оставлена в тексте оператором.'}
"""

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
