import re
from typing import Dict, List, Tuple


class PrivacyMasker:
    RU_LABELS = {
        "FIO": "ФИО",
        "IIN": "ИИН",
        "BIN": "БИН",
        "PHONE": "Телефон",
        "EMAIL": "Email",
        "ADDRESS": "Адрес",
        "DOC": "Документ",
        "IBAN": "IBAN",
        "CARD": "Карта",
        "CAR_PLATE": "Госномер",
        "LOCATION": "Локация",
        "ORGANIZATION": "Организация",
        "CUSTOM": "Конфиденциально",
    }

    def __init__(self):
        pass

    @staticmethod
    def _initials_compatible(init_a: str, init_b: str) -> bool:
        """Проверяет совместимость инициалов при связывании упоминаний одного лица."""
        if not init_a or not init_b:
            return True
        return init_a.startswith(init_b) or init_b.startswith(init_a)

    @staticmethod
    def _fallback_fio_identity(value: str) -> Tuple[str, str]:
        """Запасное извлечение (фамилия, инициалы), если сущность передана без поля lemma_surname."""
        clean = " ".join(value.strip().split())
        m_rev = re.match(r'^([А-ЯЁӘІҢҒҮҰҚӨ])\.(?:\s*([А-ЯЁӘІҢҒҮҰҚӨ])\.)?\s+([А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+)$', clean)
        if m_rev:
            return m_rev.group(3).lower(), (m_rev.group(1) + (m_rev.group(2) or "")).lower()
        parts = [p for p in re.split(r'[\s\.]+', clean) if p]
        if not parts:
            return "", ""
        surname = parts[0].lower()
        initials = "".join(p[0].lower() for p in parts[1:3] if p)
        return surname, initials

    def compute_mappings(
        self, entities: List[dict], use_context_roles: bool = True
    ) -> Tuple[Dict[Tuple[str, str], str], Dict[str, str]]:
        """
        Вычисляет таблицу замены (entity_type, value) -> [Тег_N]
        и обратную таблицу [Тег_N] -> наиболее полное оригинальное значение.
        """
        counters: Dict[str, int] = {}
        value_mapping: Dict[Tuple[str, str], str] = {}
        tag_to_original: Dict[str, str] = {}
        # surname_lemma -> list of [initials, tag]
        surname_records: Dict[str, List[List[str]]] = {}

        for ent in sorted(entities, key=lambda x: x["start"]):
            if ent.get("action") != "mask":
                continue

            val = ent["value"]
            t = ent["type"]
            role = ent.get("context_role")
            key = (t, val)

            if key in value_mapping:
                continue

            if t == "FIO":
                lemma_surname = ent.get("lemma_surname", "")
                initials = ent.get("initials", "")
                if not lemma_surname:
                    lemma_surname, initials = self._fallback_fio_identity(val)

                matched_tag = None
                if len(lemma_surname) > 2 and lemma_surname in surname_records:
                    # Сначала ищем точное совпадение инициалов, затем префиксную совместимость
                    records = surname_records[lemma_surname]
                    for rec in records:
                        if rec[0] and initials and rec[0] == initials:
                            matched_tag = rec[1]
                            break
                    if not matched_tag:
                        for rec in records:
                            if self._initials_compatible(rec[0], initials):
                                matched_tag = rec[1]
                                if not rec[0] and initials:
                                    rec[0] = initials
                                break

                if matched_tag:
                    value_mapping[key] = matched_tag
                    if len(val) > len(tag_to_original.get(matched_tag, "")):
                        tag_to_original[matched_tag] = val
                    continue

            tag_label = self.RU_LABELS.get(t, t)
            if use_context_roles and t == "FIO" and role and role != "Лицо":
                tag_label = role

            if tag_label not in counters:
                counters[tag_label] = 1

            tag = f"[{tag_label}_{counters[tag_label]}]"
            counters[tag_label] += 1
            value_mapping[key] = tag
            tag_to_original[tag] = val

            if t == "FIO":
                lemma_surname = ent.get("lemma_surname", "")
                initials = ent.get("initials", "")
                if not lemma_surname:
                    lemma_surname, initials = self._fallback_fio_identity(val)
                if len(lemma_surname) > 2:
                    surname_records.setdefault(lemma_surname, []).append([initials, tag])

        return value_mapping, tag_to_original

    def mask_text_with_mapping(
        self, text: str, entities: List[dict], use_context_roles: bool = True
    ) -> Tuple[str, Dict[str, str]]:
        """
        Заменяет найденные сущности на контекстные токены ([Водитель_1], [ИИН_1], [Адрес_1])
        и возвращает (обезличенный_текст, словарь_обратного_демаскирования).
        """
        if not entities:
            return text, {}

        value_mapping, tag_to_original = self.compute_mappings(entities, use_context_roles=use_context_roles)

        masked_text = text
        # Замена с конца к началу, чтобы смещение индексов не ломало оставшиеся
        for ent in sorted(entities, key=lambda x: x["start"], reverse=True):
            if ent.get("action") != "mask":
                continue

            start = ent["start"]
            end = ent["end"]
            replacement = value_mapping.get((ent["type"], ent["value"]))
            if replacement:
                masked_text = masked_text[:start] + replacement + masked_text[end:]

        return masked_text, tag_to_original

    def mask_text(self, text: str, entities: List[dict], use_context_roles: bool = True) -> str:
        """Обратно совместимая обёртка: возвращает только обезличенный текст."""
        masked_text, _ = self.mask_text_with_mapping(text, entities, use_context_roles=use_context_roles)
        return masked_text

    def unmask_text(self, text: str, mapping: Dict[str, str]) -> str:
        """
        Выполняет обратную подстановку (Re-hydration) токенов вида [Заказчик_1]
        на оригинальные данные в ответе от внешнего LLM.
        """
        if not text or not mapping:
            return text

        unmasked = text
        # Сортируем теги по убыванию длины, чтобы [ФИО_10] не заменился частично через [ФИО_1]
        for tag in sorted(mapping.keys(), key=len, reverse=True):
            original = mapping[tag]
            if tag and tag in unmasked:
                unmasked = unmasked.replace(tag, original)
        return unmasked
