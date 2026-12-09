import re
from typing import List, Optional, Tuple
from natasha import Segmenter, MorphVocab, NewsEmbedding, NewsNERTagger, Doc

try:
    from backend.ml_core.legal_bases import get_legal_info
except ImportError:
    from ml_core.legal_bases import get_legal_info


class PrivacyAnalyzer:
    """Гибридный анализатор персональных данных (Natasha NER + валидируемые правила РК)."""

    _INIT_FIRST_RE = re.compile(
        r'^([А-ЯЁӘІҢҒҮҰҚӨ])\.(?:[^\S\r\n]*([А-ЯЁӘІҢҒҮҰҚӨ])\.)?[^\S\r\n]+([А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+)$'
    )
    _SURNAME_INIT_RE = re.compile(
        r'^([А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+)(?:\.|[^\S\r\n]+)([А-ЯЁӘІҢҒҮҰҚӨ])\.(?:[^\S\r\n]*([А-ЯЁӘІҢҒҮҰҚӨ])\.?)?$'
    )

    def __init__(self):
        # Инициализация Natasha NLP
        self.segmenter = Segmenter()
        self.morph_vocab = MorphVocab()
        self.emb = NewsEmbedding()
        self.ner_tagger = NewsNERTagger(self.emb)

        # Стоп-слова для юридических ролей и служебных слов (RU + KZ)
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
            'акт', 'расписка', 'решение', 'определение', 'план', 'запрос', 'погрузка', 'разгрузка',
            # Казахские служебные слова и роли
            'шарт', 'қосымша', 'тараптар', 'мекенжайы', 'мекенжай', 'жсн', 'бсн',
            'тапсырыс', 'тапсырыс беруші', 'орындаушы', 'жүргізуші', 'тасымалдаушы',
            'талапкер', 'жауапкер', 'жүк жөнелтуші', 'жүк алушы',
            'өтініш беруші', 'арыз беруші', 'несие беруші',
            'шоты', 'нөмірі', 'күні', 'азаматтығы', 'төлқұжат', 'куәлік',
        }

        # Стоп-слова для стран и общих понятий (не являются персональными адресами)
        self.excluded_locations = {
            'рк', 'кнр', 'рф', 'сша', 'снг',
            'казахстан', 'кыргызстан', 'россия', 'китай', 'беларусь',
            'қазақстан', 'республикасы', 'республика',
            'европейский союз', 'каспий', 'нуржолы', 'нур-жол',
        }

        # Компоненты адреса (только горизонтальные пробелы, без случайных переносов строк)
        h_ws = r'[^\S\r\n]'
        word = r'[А-ЯЁӘІҢҒҮҰҚӨа-яёәіңғүұқөA-Za-z0-9\-]+'

        addr_prefix_ru = rf'(?:г\.\s*|город{h_ws}+|обл\.\s*|область{h_ws}+|р-н{h_ws}+|район{h_ws}+|село{h_ws}+|с\.\s*|пос\.\s*|поселок{h_ws}+|мкр\.\s*|микрорайон{h_ws}+|ул\.\s*|улица{h_ws}+|ул{h_ws}+|пр\.\s*|проспект{h_ws}+)'
        addr_prefix_kz = rf'(?:қ\.\s*|көш\.\s*|ш/а{h_ws}+|ауыл{h_ws}+|ауылы{h_ws}+|кент{h_ws}+|даңғ\.\s*)'
        addr_prefix = rf'(?:{addr_prefix_ru}|{addr_prefix_kz})'

        house_part_ru = r'(?:[,\s]+(?:д\.|дом|зд\.|здание|кв\.|квартира|строение|стр\.|офис|оф\.)\s*\d+[\w/]*|[,\s]+\d+[\w/]*)'
        house_part_kz = rf'(?:[,\s]+\d+[\w/]*{h_ws}*(?:үй|пәтер|кеңсе|ғимарат)(?:[,\s]+\d+[\w/]*{h_ws}*(?:үй|пәтер|кеңсе|ғимарат))?)'
        house_part = rf'(?:{house_part_kz}|{house_part_ru})'

        kz_suffix = r'(?:қаласы|қ-сы|облысы|ауданы|көшесі|к-сі|даңғылы|шағын\s+ауданы|ауылы)'
        addr_chunk_ru = rf'(?:{addr_prefix}{word}(?:{h_ws}+(?![дзксо]\.){word})*(?:{house_part})*|{word}{h_ws}+(?:обл\.?|область|р-н|район))'
        addr_chunk_kz = rf'(?:{word}(?:{h_ws}+{word}){{0,2}}{h_ws}+{kz_suffix}(?:{house_part})*)'
        addr_chunk = rf'(?:{addr_chunk_kz}|{addr_chunk_ru})'

        self.patterns = {
            # ИИН/БИН РК (12 цифр) или ПИН КР (14 цифр) — фильтруется через _classify_id_number
            "ID_NUM": re.compile(r'\b(?:\d{12}|\d{14})\b'),
            # Банковские карты (16 цифр с проверкой по алгоритму Луна)
            "CARD": re.compile(r'\b(?:\d{4}[ \t\-]?){3}\d{4}\b'),
            # Госномера авто РК (например: 123 ABC 02, 777 KZ 01)
            "CAR_PLATE": re.compile(r'\b\d{3}[ \t]?[A-Z]{2,3}[ \t]?(?:0[1-9]|1[0-9]|20)\b'),
            # Номера телефонов (международные форматы +7, +996, 8 и др.)
            "PHONE": re.compile(r'(?:\+\d{1,3}[\s\-\(]*\d{2,4}[\s\-\)]*[\s\-]?\d{2,4}[\s\-]?\d{2,4}(?:[\s\-]?\d{2,4})?|\b8[\s\-\(]?\d{3}[\s\-\)]?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}\b)'),
            # Email
            "EMAIL": re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
            # IBAN (KZ... с пробелами или без, ровно 20 значащих символов)
            "IBAN": re.compile(r'\b[A-Z]{2}\d{2}(?:[^\S\r\n]?[A-Z0-9]){16}\b'),
            # Номера документов и паспортов (RU/KZ/EN, обязателен контекст документа!)
            "DOC": re.compile(
                r'(?:удостоверени[а-яё\s]*|у/л|паспорт[а-яё\s]*|жеке\s+куәлі[а-яәіңғүұқө\s]*|төлқұжат[а-яәіңғүұқө\s]*|\bpassport\s*(?:no\.?|number|#|:)?|\bid\s*(?:no\.?|number|#|:))(?:№\s*|:\s*|\s+№\s*|\s+)([A-Za-z0-9]{6,12})\b',
                re.IGNORECASE,
            ),
            # ФИО с инициалами: Фамилия И.О.
            "FIO": re.compile(r'\b[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+(?:\.|[^\S\r\n]+)[А-ЯЁӘІҢҒҮҰҚӨ]\.(?:[^\S\r\n]*[А-ЯЁӘІҢҒҮҰҚӨ]\.?)?'),
            # ФИО с инициалами в начале: И.О. Фамилия
            "FIO_REV": re.compile(r'(?<!\w)[А-ЯЁӘІҢҒҮҰҚӨ]\.[^\S\r\n]*[А-ЯЁӘІҢҒҮҰҚӨ]\.[^\S\r\n]*[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]{2,}\b'),
            # Полные казахские ФИО с окончаниями -ұлы / -қызы / -тегі
            "FIO_KZ": re.compile(
                r'\b[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+(?:[^\S\r\n]+[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+)?[^\S\r\n]+[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]+(?:ұлы|қызы|тегі|улы|кызы|теги)\b'
            ),
            # Английские ФИО в контексте контрактов (AIFC / МФЦА)
            "FIO_EN": re.compile(
                r'\b(?:Mr\.|Mrs\.|Ms\.|Dr\.|Client|Customer|Contractor|Director|Driver|Applicant|Citizen|Representative|Plaintiff|Defendant)[:, \t]+([A-Z][a-z]{1,20}(?:[ \t]+[A-Z][a-z]{1,20}){1,2})\b'
            ),
            # Контекстные русские ФИО после юридической роли (устойчиво к падежам на коротких фразах)
            "FIO_ROLE_CYR": re.compile(
                r'\b(?:Заказчик(?:а|у|ом|е)?|Исполнител(?:я|ю|ем|е)?|Водител(?:я|ю|ем|е)?|Перевозчик(?:а|у|ом|е)?|Представител(?:я|ю|ем|е)?|Истец|Истц(?:а|у|ом|е)?|Ответчик(?:а|у|ом|е)?|Должник(?:а|у|ом|е)?|Кредитор(?:а|у|ом|е)?|Заявител(?:я|ю|ем|е)?|гражданин(?:а|у|ом|е)?|гр\.?)[:, \t]+([А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]{2,}(?:[^\S\r\n]+[А-ЯЁӘІҢҒҮҰҚӨ][а-яёәіңғүұқө]{2,}){1,2})\b'
            ),
            # Полные адреса и фрагменты улиц (RU + KZ)
            "ADDRESS": re.compile(rf'\b{addr_chunk}(?=\s|,|;|\.|$)', re.IGNORECASE),
        }

    def lemmatize_word(self, word: str) -> str:
        """Приводит фамилию к нормальной форме через MorphVocab (с приоритетом тега Surn)."""
        clean = word.strip(".,:;\"'«»()[]")
        if not clean:
            return ""
        try:
            parses = self.morph_vocab(clean)
            if parses:
                for p in parses:
                    if "Surn" in str(getattr(p, "tag", "")):
                        return p.normal.lower()
                # Если морфология не распознала слово как фамилию (например, казахские фамилии),
                # оставляем в исходном виде в нижнем регистре, чтобы не исказить основу.
                return clean.lower()
        except Exception:
            pass
        return clean.lower()

    def _extract_fio_identity(self, value: str) -> Tuple[str, str]:
        """Извлекает (лемматизированная_фамилия, строка_инициалов) для связывания упоминаний."""
        val = " ".join(value.strip().split())
        if not val:
            return "", ""

        m_rev = self._INIT_FIRST_RE.match(val)
        if m_rev:
            i1 = m_rev.group(1).lower()
            i2 = (m_rev.group(2) or "").lower()
            surname = self.lemmatize_word(m_rev.group(3))
            return surname, i1 + i2

        m_surn = self._SURNAME_INIT_RE.match(val)
        if m_surn:
            surname = self.lemmatize_word(m_surn.group(1))
            i1 = m_surn.group(2).lower()
            i2 = (m_surn.group(3) or "").lower()
            return surname, i1 + i2

        parts = [p for p in re.split(r'[\s\.]+', val) if p]
        if not parts:
            return "", ""
        # Для латинских имён (John Smith) фамилия — последнее слово
        alpha_chars = [ch for ch in val if ch.isalpha()]
        if alpha_chars and all(ord(ch) < 128 for ch in alpha_chars) and len(parts) >= 2:
            surname = parts[-1].lower()
            initials = "".join(p[0].lower() for p in parts[:-1] if p)
            return surname, initials
        surname = self.lemmatize_word(parts[0])
        initials = "".join(p[0].lower() for p in parts[1:3] if p)
        return surname, initials

    @staticmethod
    def _is_valid_luhn(digits: str) -> bool:
        """Проверяет 16-значный номер банковской карты по алгоритму Луна."""
        if len(digits) != 16 or not digits.isdigit():
            return False
        if digits[0] not in ("2", "3", "4", "5", "6") or len(set(digits)) == 1:
            return False
        total = 0
        for idx, ch in enumerate(reversed(digits)):
            n = int(ch)
            if idx % 2 == 1:
                n *= 2
                if n > 9:
                    n -= 9
            total += n
        return total % 10 == 0

    @staticmethod
    def _is_valid_rk_checksum(digits: str) -> bool:
        """Проверяет 12-й контрольный разряд ИИН/БИН по государственному алгоритму РК."""
        if len(digits) != 12 or not digits.isdigit():
            return False
        nums = [int(c) for c in digits]
        w1 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
        s = sum(n * w for n, w in zip(nums[:11], w1)) % 11
        if s == 10:
            w2 = [3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2]
            s = sum(n * w for n, w in zip(nums[:11], w2)) % 11
        return s < 10 and s == nums[11]

    def _classify_id_number(self, digits: str, prefix: str) -> Optional[str]:
        """Различает ИИН, БИН, ПИН КР и отсеивает случайные 12-значные числа."""
        pref = prefix.lower()
        has_bin_marker = bool(re.search(r'(?:бин|бсн|\bbin\b)', pref))
        has_iin_marker = bool(re.search(r'(?:иин|жсн|пин|инн|\biin\b|\bpin\b)', pref))

        if len(digits) == 14:
            if has_iin_marker:
                return "IIN"
            day, month, year = int(digits[1:3]), int(digits[3:5]), int(digits[5:9])
            if digits[0] in ("1", "2") and 1 <= day <= 31 and 1 <= month <= 12 and 1900 <= year <= 2099:
                return "IIN"
            return None

        if len(digits) != 12:
            return None

        checksum_ok = self._is_valid_rk_checksum(digits)
        month = int(digits[2:4])
        day_or_type = int(digits[4:6])

        if checksum_ok:
            if has_bin_marker and not has_iin_marker:
                return "BIN"
            if has_iin_marker and not has_bin_marker:
                return "IIN"
            # В БИН 5-я цифра (индекс 4) равна 4, 5 или 6
            if digits[4] in ("4", "5", "6") and 1 <= month <= 12:
                return "BIN"
            # В ИИН: YYMMDD и 7-я цифра (индекс 6) — век/пол (1..6)
            if 1 <= month <= 12 and 1 <= day_or_type <= 31 and digits[6] in ("1", "2", "3", "4", "5", "6"):
                return "IIN"
            return "IIN"

        # Если контрольный разряд не сошёлся (например, выдуманный тестовый номер) —
        # принимаем только при явном текстовом маркере рядом
        if has_bin_marker and not has_iin_marker:
            return "BIN"
        if has_iin_marker:
            return "IIN"
        return None

    def _determine_contextual_role(self, text: str, start: int) -> str:
        """Определяет юридическую роль лица по предшествующему тексту (RU + KZ + EN)."""
        prefix = text[max(0, start - 60):start].lower()
        roles = [
            (("водитель", "жүргізуші", "driver"), "Водитель"),
            (("заказчик", "тапсырыс беруші", "client", "customer"), "Заказчик"),
            (("исполнитель", "орындаушы", "contractor", "supplier", "executor"), "Исполнитель"),
            (("перевозчик", "тасымалдаушы", "carrier"), "Перевозчик"),
            (("грузоотправител", "жүк жөнелтуші", "shipper", "consignor"), "Грузоотправитель"),
            (("грузополучател", "жүк алушы", "consignee"), "Грузополучатель"),
            (("представител", "өкіл", "representative", "director"), "Представитель"),
            (("истец", "истц", "талапкер", "plaintiff", "claimant"), "Истец"),
            (("ответчик", "жауапкер", "defendant", "respondent"), "Ответчик"),
            (("должник", "борышкер", "debtor"), "Должник"),
            (("кредитор", "несие беруші", "creditor"), "Кредитор"),
            (("заявител", "өтініш беруші", "арыз беруші", "applicant"), "Заявитель"),
        ]
        for keywords, role_name in roles:
            if any(kw in prefix for kw in keywords):
                return role_name
        if "от " in prefix or prefix.rstrip().endswith("от"):
            return "Заявитель"
        return "Лицо"

    def _make_entity(self, value: str, ent_type: str, start: int, end: int, text: str, action_override: Optional[str] = None) -> dict:
        info = get_legal_info(ent_type)
        role = self._determine_contextual_role(text, start) if ent_type == "FIO" else None
        entity = {
            "value": value,
            "type": ent_type,
            "start": start,
            "end": end,
            "risk_level": info["risk"],
            "legal_ground": info["ground"],
            "recommendation": info["recommendation"],
            "context_role": role,
            "action": action_override if action_override is not None else info["default_action"],
        }
        if ent_type == "FIO":
            lemma_surname, initials = self._extract_fio_identity(value)
            entity["lemma_surname"] = lemma_surname
            entity["initials"] = initials
        return entity

    def analyze(self, text: str) -> List[dict]:
        if not text or not text.strip():
            return []

        raw_entities = []

        # 1. Поиск по строгим и валидируемым регулярным выражениям
        for raw_label, pattern in self.patterns.items():
            for match in pattern.finditer(text):
                if match.lastindex and raw_label in ("DOC", "FIO_EN", "FIO_ROLE_CYR"):
                    start = match.start(1)
                    end = match.end(1)
                    val = match.group(1)
                else:
                    start = match.start()
                    end = match.end()
                    val = match.group()

                label = "FIO" if raw_label in ("FIO_REV", "FIO_KZ", "FIO_EN", "FIO_ROLE_CYR") else raw_label
                val_clean = val.strip().lower()

                if label == "ID_NUM":
                    prefix = text[max(0, start - 25):start]
                    classified = self._classify_id_number(val.strip(), prefix)
                    if not classified:
                        continue
                    label = classified
                elif label == "CARD":
                    digits_only = re.sub(r'\D', '', val)
                    if not self._is_valid_luhn(digits_only):
                        continue
                elif label == "DOC":
                    # Номер документа должен содержать хотя бы одну цифру
                    if not any(ch.isdigit() for ch in val):
                        continue
                elif label == "IBAN":
                    compact_iban = re.sub(r'\s+', '', val)
                    if len(compact_iban) != 20:
                        continue
                elif label == "FIO":
                    words = [w.lower() for w in re.split(r'[\s\.\-]+', val.strip()) if w]
                    if val_clean in self.excluded_names or any(w in self.excluded_names for w in words):
                        continue
                elif label == "ADDRESS":
                    if val_clean in self.excluded_locations or len(val_clean) <= 2:
                        continue

                raw_entities.append(self._make_entity(val, label, start, end, text))

        # 2. Поиск именованных сущностей через Natasha NLP
        doc = Doc(text)
        doc.segment(self.segmenter)
        doc.tag_ner(self.ner_tagger)

        for span in doc.spans:
            raw_span_text = span.text.strip()

            if span.type == 'PER':
                lines = raw_span_text.split('\n')
                offset = 0
                for line in lines:
                    line_clean = line.strip(' :;,.')
                    if line_clean:
                        rel_pos = line.find(line_clean)
                        line_start = span.start + offset + rel_pos
                        line_end = line_start + len(line_clean)
                        words = [w for w in re.split(r'[\s\-]+', line_clean) if w]

                        is_valid = (
                            len(words) >= 1
                            and all(len(w) > 1 and w[0].isupper() for w in words)
                            and not any(
                                w.lower() in self.excluded_names or w.lower() in self.excluded_locations
                                for w in words
                            )
                        )
                        if is_valid:
                            raw_entities.append(self._make_entity(line_clean, "FIO", line_start, line_end, text))
                    offset += len(line) + 1

            elif span.type == 'LOC':
                loc_clean = re.sub(r'\s+', ' ', raw_span_text.lower()).strip()
                if (
                    any(ex in loc_clean for ex in self.excluded_locations)
                    or any(name in loc_clean.split() for name in self.excluded_names)
                    or len(raw_span_text) <= 2
                ):
                    continue
                raw_entities.append(self._make_entity(raw_span_text, "LOCATION", span.start, span.stop, text))

            elif span.type == 'ORG':
                org_clean = raw_span_text.lower()
                if (
                    org_clean in self.excluded_names
                    or org_clean in self.excluded_locations
                    or len(raw_span_text) <= 2
                ):
                    continue
                org_words = raw_span_text.split()
                org_markers = (
                    "«", "»", "\"", "тоо", "ооо", "оао", "зао", "пао", "ао", "ип",
                    "жшс", "llp", "ltd", "inc", "corp", "банк", "bank", "министерств",
                    "акимат", "департамент", "комитет", "университет", "компания", "solutions",
                )
                has_org_marker = any(m in org_clean for m in org_markers)
                if org_words and org_words[0].lower() in self.excluded_names and not has_org_marker:
                    # Например: «Заказчиком Иманалиеву Касыму» — отрезаем роль и проверяем как ФИО
                    tail_words = [w for w in org_words if w.lower() not in self.excluded_names]
                    if (
                        len(tail_words) >= 2
                        and all(len(w) > 1 and w[0].isupper() for w in tail_words)
                        and not any(w.lower() in self.excluded_locations for w in tail_words)
                    ):
                        tail_str = " ".join(tail_words)
                        rel = raw_span_text.find(tail_words[0])
                        t_start = span.start + max(0, rel)
                        t_end = t_start + len(tail_str)
                        raw_entities.append(self._make_entity(tail_str, "FIO", t_start, t_end, text))
                    continue
                raw_entities.append(self._make_entity(raw_span_text, "ORGANIZATION", span.start, span.stop, text))

        # 3. Сортировка по началу и длине
        raw_entities.sort(key=lambda x: (x["start"], -x["end"]))

        # 4. Приоритетное разрешение пересечений и слияние адресов
        priority = {
            "IBAN": 7, "CARD": 7,
            "IIN": 6, "BIN": 6, "DOC": 6, "PHONE": 6, "EMAIL": 6,
            "FIO": 5, "CAR_PLATE": 5, "ADDRESS": 4, "LOCATION": 2, "ORGANIZATION": 1,
        }

        resolved = []
        for e in raw_entities:
            if not resolved:
                resolved.append(e)
                continue

            last = resolved[-1]

            if e["start"] < last["end"]:
                # Однословное ФИО внутри адреса (название улицы: «Абай даңғылы», «ул. Абая») не должно затирать адрес
                if (
                    last["type"] == "ADDRESS"
                    and e["type"] == "FIO"
                    and len(e["value"].split()) == 1
                    and e["end"] <= last["end"]
                ):
                    continue
                if priority.get(e["type"], 0) > priority.get(last["type"], 0):
                    resolved[-1] = e
                elif priority.get(e["type"], 0) == priority.get(last["type"], 0):
                    if last["type"] == "ADDRESS" and e["type"] == "ADDRESS":
                        last["end"] = max(last["end"], e["end"])
                        last["value"] = text[last["start"]:last["end"]]
                    elif (e["end"] - e["start"]) > (last["end"] - last["start"]):
                        resolved[-1] = e
            else:
                if last["type"] == "ADDRESS" and e["type"] == "ADDRESS":
                    gap = text[last["end"]:e["start"]]
                    if re.fullmatch(r'[^\S\r\n]*(?:,\s*)?', gap):
                        last["end"] = e["end"]
                        last["value"] = text[last["start"]:last["end"]]
                        continue
                resolved.append(e)

        return resolved
