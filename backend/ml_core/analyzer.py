import re
from natasha import Segmenter, MorphVocab, NewsEmbedding, NewsNERTagger, Doc

class PrivacyAnalyzer:
    def __init__(self):
        # Инициализация Natasha NLP
        self.segmenter = Segmenter()
        self.morph_vocab = MorphVocab()
        self.emb = NewsEmbedding()
        self.ner_tagger = NewsNERTagger(self.emb)
        
        # Стоп-слова для юридических ролей и служебных слов (не должны маскироваться как ФИО)
        self.excluded_names = {
            'заказчик', 'заказчику', 'заказчика', 'заказчиком', 'заказчики',
            'исполнитель', 'исполнителю', 'исполнителя', 'исполнителем', 'исполнители',
            'перевозчик', 'перевозчику', 'перевозчика', 'перевозчиком', 'перевозчики',
            'грузоотправитель', 'грузоотправителю', 'грузоотправителя', 'грузоотправителем',
            'грузополучатель', 'грузополучателю', 'грузополучателя', 'грузополучателем',
            'водитель', 'водителю', 'водителя', 'водителем',
            'сторона', 'стороны', 'стороне', 'стороной', 'сторон',
            'юр', 'юр.адрес', 'адрес', 'суд', 'суда', 'суду', 'судом',
            'банк', 'банка', 'банку', 'банком', 'бик', 'иик', 'кбе', 'бин', 'иин',
            'договор', 'договора', 'договору', 'договором', 'заявка', 'заявки', 'заявке',
            'тс', 'снг', 'гражданство', 'паспорт', 'удостоверение', 'дата', 'номер',
            'акт', 'расписка', 'решение', 'определение', 'план', 'запрос', 'погрузка', 'разгрузка'
        }
        
        # Стоп-слова для стран и общих понятий (не являются персональными адресами)
        self.excluded_locations = {
            'рк', 'кнр', 'рф', 'сша', 'снг',
            'казахстан', 'кыргызстан', 'россия', 'китай', 'беларусь',
            'европейский союз', 'каспий', 'нуржолы', 'нур-жол'
        }
        
        # Юридические обоснования по законодательству Республики Казахстан
        self.legal_bases = {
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
        
        # Компоненты адреса (только горизонтальные пробелы, без случайных переносов строк!)
        h_ws = r'[^\S\r\n]'
        addr_prefix = rf'(?:г\.\s*|город\s+|обл\.\s*|область\s+|р-н\s*|район\s+|село\s+|с\.\s*|пос\.\s*|поселок\s+|мкр\.\s*|микрорайон\s+|ул\.\s*|улица\s+|ул{h_ws}+|пр\.\s*|проспект\s+)'
        word = r'[А-ЯЁӘІҢҒҮҰҚӨа-яёәіңғүұқөA-Za-z0-9\-]+'
        house_part = r'(?:[,\s]+(?:д\.|дом|зд\.|здание|кв\.|квартира|строение|стр\.|офис|оф\.)\s*\d+[\w/]*|[,\s]+\d+[\w/]*)'
        
        addr_chunk = rf'(?:{addr_prefix}{word}(?:{h_ws}+(?![дзксо]\.){word})*(?:{house_part})*|{word}{h_ws}+(?:обл\.?|область|р-н|район))'
        
        self.patterns = {
            # ИИН РК (12 цифр) или ПИН КР (14 цифр)
            "IIN": re.compile(r'\b\d{12,14}\b'),
            # Номера телефонов (международные форматы +7, +996, 8 и др.)
            "PHONE": re.compile(r'(?:\+\d{1,3}[\s\-\(]*\d{2,4}[\s\-\)]*[\s\-]?\d{2,4}[\s\-]?\d{2,4}(?:[\s\-]?\d{2,4})?|\b8[\s\-\(]?\d{3}[\s\-\)]?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}\b)'),
            # Email
            "EMAIL": re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
            # IBAN (KZ... или другой страны)
            "IBAN": re.compile(r'\b[A-Z]{2}\d{2}[A-Z0-9]{16}\b'),
            # Номера документов и паспортов (№ 0169294 или паспорт/удостоверение)
            "DOC": re.compile(r'(?:№\s*|удостоверени[а-я\s]*:\s*|паспорт[а-я\s]*:\s*)([A-Za-z0-9]{6,12})\b', re.IGNORECASE),
            # ФИО с инициалами (например: Иманалиев.К.М или Сыгаев А.А. или Дюсенова М.С)
            "FIO": re.compile(r'\b[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+(?:\.|\s+)[А-ЯЁӘІҢҒҮҰҚӨ]\.(?:\s*)?[А-ЯЁӘІҢҒҮҰҚӨ]?\.?'),
            # Полные адреса и фрагменты улиц
            "ADDRESS": re.compile(rf'\b{addr_chunk}\b', re.IGNORECASE)
        }

    def _determine_contextual_role(self, text: str, start: int) -> str:
        """Определяет юридическую роль лица по предшествующему тексту."""
        prefix = text[max(0, start - 50):start].lower()
        if "водитель" in prefix:
            return "Водитель"
        elif "заказчик" in prefix:
            return "Заказчик"
        elif "исполнитель" in prefix:
            return "Исполнитель"
        elif "перевозчик" in prefix:
            return "Перевозчик"
        elif "грузоотправител" in prefix:
            return "Грузоотправитель"
        elif "грузополучател" in prefix:
            return "Грузополучатель"
        elif "представител" in prefix:
            return "Представитель"
        elif "истец" in prefix:
            return "Истец"
        elif "ответчик" in prefix:
            return "Ответчик"
        elif "должник" in prefix:
            return "Должник"
        elif "кредитор" in prefix:
            return "Кредитор"
        elif "от " in prefix:
            return "Заявитель"
        return "Лицо"

    def analyze(self, text: str):
        raw_entities = []
        
        # 1. Поиск по строгим регулярным выражениям
        for label, pattern in self.patterns.items():
            for match in pattern.finditer(text):
                if match.lastindex and label == "DOC":
                    start = match.start(1)
                    end = match.end(1)
                    val = match.group(1)
                else:
                    start = match.start()
                    end = match.end()
                    val = match.group()
                    
                val_clean = val.strip().lower()
                if label == "FIO" and val_clean in self.excluded_names:
                    continue
                if label == "ADDRESS" and val_clean in self.excluded_locations:
                    continue
                
                info = self.legal_bases.get(label, {"risk": "Средний", "ground": "", "recommendation": ""})
                context_role = self._determine_contextual_role(text, start) if label == "FIO" else None
                
                raw_entities.append({
                    "value": val,
                    "type": label,
                    "start": start,
                    "end": end,
                    "risk_level": info["risk"],
                    "legal_ground": info["ground"],
                    "recommendation": info["recommendation"],
                    "context_role": context_role,
                    "action": "mask"
                })
                
        # 2. Поиск именованных сущностей через Natasha
        doc = Doc(text)
        doc.segment(self.segmenter)
        doc.tag_ner(self.ner_tagger)
        
        for span in doc.spans:
            raw_span_text = span.text.strip()
            
            if span.type == 'PER':
                # Очищаем span от переносов строк и не-имен
                lines = raw_span_text.split('\n')
                offset = 0
                for line in lines:
                    line_clean = line.strip(' :;,.')
                    if line_clean:
                        line_start = span.start + offset + line.find(line_clean)
                        line_end = line_start + len(line_clean)
                        words = [w for w in re.split(r'[\s\-]+', line_clean) if w]
                        
                        # Проверяем, что это имя (слова с заглавной, нет в стоп-словах)
                        is_valid = (
                            len(words) >= 1 and
                            all(len(w) > 1 and w[0].isupper() for w in words) and
                            not any(w.lower() in self.excluded_names or w.lower() in self.excluded_locations for w in words)
                        )
                        if is_valid:
                            info = self.legal_bases["FIO"]
                            role = self._determine_contextual_role(text, line_start)
                            raw_entities.append({
                                "value": line_clean,
                                "type": "FIO",
                                "start": line_start,
                                "end": line_end,
                                "risk_level": info["risk"],
                                "legal_ground": info["ground"],
                                "recommendation": info["recommendation"],
                                "context_role": role,
                                "action": "mask"
                            })
                    offset += len(line) + 1
                    
            elif span.type == 'LOC':
                loc_clean = re.sub(r'\s+', ' ', raw_span_text.lower()).strip()
                # Исключаем страны, союзы и строки, содержащие стоп-слова
                if (any(ex in loc_clean for ex in self.excluded_locations) or 
                    any(name in loc_clean.split() for name in self.excluded_names) or 
                    len(raw_span_text) <= 2):
                    continue
                    
                info = self.legal_bases["LOCATION"]
                raw_entities.append({
                    "value": raw_span_text,
                    "type": "LOCATION",
                    "start": span.start,
                    "end": span.stop,
                    "risk_level": info["risk"],
                    "legal_ground": info["ground"],
                    "recommendation": info["recommendation"],
                    "context_role": None,
                    "action": "keep"  # Общие города по умолчанию оставляем
                })
                
            elif span.type == 'ORG':
                org_clean = raw_span_text.lower()
                # Исключаем ложные срабатывания (ДОГОВОР, ТС, СНГ, Заказчик и т.д.)
                if (org_clean in self.excluded_names or 
                    org_clean in self.excluded_locations or 
                    len(raw_span_text) <= 2):
                    continue
                info = self.legal_bases["ORGANIZATION"]
                raw_entities.append({
                    "value": raw_span_text,
                    "type": "ORGANIZATION",
                    "start": span.start,
                    "end": span.stop,
                    "risk_level": info["risk"],
                    "legal_ground": info["ground"],
                    "recommendation": info["recommendation"],
                    "context_role": None,
                    "action": "keep"  # Организации по умолчанию оставляем
                })
                
        # 3. Сортировка по началу
        raw_entities.sort(key=lambda x: (x["start"], -x["end"]))
        
        # 4. Приоритетное разрешение пересечений и слияние адресов
        # Приоритет типов: IIN/DOC/PHONE/EMAIL/IBAN > FIO > ADDRESS > LOCATION > ORGANIZATION
        priority = {
            "IIN": 6, "DOC": 6, "PHONE": 6, "EMAIL": 6, "IBAN": 6,
            "FIO": 5, "ADDRESS": 4, "LOCATION": 2, "ORGANIZATION": 1
        }
        
        resolved = []
        for e in raw_entities:
            if not resolved:
                resolved.append(e)
                continue
                
            last = resolved[-1]
            
            # Есть ли пересечение
            if e["start"] < last["end"]:
                # Если у текущей сущности приоритет выше — заменяем
                if priority.get(e["type"], 0) > priority.get(last["type"], 0):
                    resolved[-1] = e
                elif priority.get(e["type"], 0) == priority.get(last["type"], 0):
                    # Если оба адреса — сливаем
                    if last["type"] == "ADDRESS" and e["type"] == "ADDRESS":
                        last["end"] = max(last["end"], e["end"])
                        last["value"] = text[last["start"]:last["end"]]
                    elif (e["end"] - e["start"]) > (last["end"] - last["start"]):
                        resolved[-1] = e
            else:
                # Нет пересечения — проверяем слияние соседних фрагментов адреса
                if last["type"] == "ADDRESS" and e["type"] == "ADDRESS":
                    gap = text[last["end"]:e["start"]]
                    # Сливаем, только если между ними запятые/пробелы (без двойного переноса строк)
                    if re.fullmatch(r'[^\S\r\n]*(?:,\s*)?', gap):
                        last["end"] = e["end"]
                        last["value"] = text[last["start"]:last["end"]]
                        continue
                resolved.append(e)
                
        return resolved
