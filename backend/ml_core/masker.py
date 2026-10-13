import re

class PrivacyMasker:
    RU_LABELS = {
        "FIO": "ФИО",
        "IIN": "ИИН",
        "PHONE": "Телефон",
        "EMAIL": "Email",
        "ADDRESS": "Адрес",
        "DOC": "Документ",
        "IBAN": "IBAN",
        "ORGANIZATION": "Организация"
    }

    def __init__(self):
        pass

    def mask_text(self, text: str, entities: list, use_context_roles: bool = True) -> str:
        """
        Заменяет найденные сущности на контекстные маски, сохраняющие смысл для LLM.
        Пример: [Водитель_1], [ИИН_1], [Адрес_1].
        """
        if not entities:
            return text
            
        # Сортируем сущности с конца в начало, чтобы смещение индексов при замене не ломало оставшиеся
        sorted_entities = sorted(entities, key=lambda x: x["start"], reverse=True)
        
        masked_text = text
        counters = {}
        value_mapping = {}
        surname_to_tag = {}

        for ent in sorted(entities, key=lambda x: x["start"]):
            if ent.get("action") != "mask":
                continue
                
            val = ent["value"]
            t = ent["type"]
            role = ent.get("context_role")
            
            # Определяем метку токена
            tag_label = self.RU_LABELS.get(t, t)
            if use_context_roles and t == "FIO" and role and role != "Лицо":
                tag_label = role
                
            if val in value_mapping:
                continue

            # Связываем упоминания одного и того же человека по фамилии (Иманалиев К.М. -> тот же тег)
            if t == "FIO":
                surname = re.split(r'[\s\.]+', val)[0].strip()
                if len(surname) > 3 and surname in surname_to_tag:
                    value_mapping[val] = surname_to_tag[surname]
                    continue

            if tag_label not in counters:
                counters[tag_label] = 1

            tag = f"[{tag_label}_{counters[tag_label]}]"
            counters[tag_label] += 1
            value_mapping[val] = tag
            
            if t == "FIO":
                surname = re.split(r'[\s\.]+', val)[0].strip()
                if len(surname) > 3:
                    surname_to_tag[surname] = tag
                    
        # Замена с конца к началу
        for ent in sorted_entities:
            if ent.get("action") != "mask":
                continue
                
            start = ent["start"]
            end = ent["end"]
            replacement = value_mapping.get(ent["value"])
            if replacement:
                masked_text = masked_text[:start] + replacement + masked_text[end:]
                
        return masked_text
