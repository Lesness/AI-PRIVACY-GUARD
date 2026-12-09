import io
import logging
from typing import Dict, Iterable, List, Tuple, Union
import docx
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph

logger = logging.getLogger(__name__)


def _iter_table_paragraphs(table: Table, seen_tcs: set) -> Iterable[Paragraph]:
    """Итерирует уникальные ячейки таблицы (с защитой от дублей объединённых ячеек) и вложенные таблицы."""
    for row in table.rows:
        for cell in row.cells:
            tc_id = id(cell._tc)
            if tc_id in seen_tcs:
                continue
            seen_tcs.add(tc_id)
            for p in cell.paragraphs:
                yield p
            for nested in cell.tables:
                yield from _iter_table_paragraphs(nested, seen_tcs)


def _iter_block_items(parent, seen_tcs: set) -> Iterable[Union[Paragraph, Table]]:
    """Обходит абзацы и таблицы в порядке их следования в теле документа."""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def _extract_table_lines(table: Table, seen_tcs: set) -> List[str]:
    """Извлекает строки таблицы построчно с разделителем ' | '."""
    lines: List[str] = []
    for row in table.rows:
        row_cells: List[str] = []
        for cell in row.cells:
            tc_id = id(cell._tc)
            if tc_id in seen_tcs:
                continue
            seen_tcs.add(tc_id)
            cell_parts = [p.text.strip() for p in cell.paragraphs if p.text.strip()]
            for nested in cell.tables:
                cell_parts.extend(_extract_table_lines(nested, seen_tcs))
            cell_text = "\n".join(cell_parts).strip()
            if cell_text:
                row_cells.append(cell_text)
        if row_cells:
            lines.append(" | ".join(row_cells))
    return lines


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Извлекает текст из DOCX файла, включая абзацы, таблицы реквизитов и колонтитулы."""
    parts: List[str] = []
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        seen_tcs: set = set()

        # 1. Верхние колонтитулы
        seen_hf: set = set()
        for section in doc.sections:
            for hf in (section.header, section.first_page_header, section.even_page_header):
                if hf is None or hf.is_linked_to_previous:
                    continue
                hf_id = id(hf._element)
                if hf_id in seen_hf:
                    continue
                seen_hf.add(hf_id)
                for p in hf.paragraphs:
                    if p.text.strip():
                        parts.append(p.text.strip())
                for tbl in hf.tables:
                    parts.extend(_extract_table_lines(tbl, seen_tcs))

        # 2. Основное тело документа в естественном порядке (абзацы + таблицы)
        for block in _iter_block_items(doc, seen_tcs):
            if isinstance(block, Paragraph):
                if block.text.strip():
                    parts.append(block.text)
            elif isinstance(block, Table):
                parts.extend(_extract_table_lines(block, seen_tcs))

        # 3. Нижние колонтитулы
        for section in doc.sections:
            for hf in (section.footer, section.first_page_footer, section.even_page_footer):
                if hf is None or hf.is_linked_to_previous:
                    continue
                hf_id = id(hf._element)
                if hf_id in seen_hf:
                    continue
                seen_hf.add(hf_id)
                for p in hf.paragraphs:
                    if p.text.strip():
                        parts.append(p.text.strip())
                for tbl in hf.tables:
                    parts.extend(_extract_table_lines(tbl, seen_tcs))
    except Exception as e:
        logger.exception("Error parsing DOCX: %s", e)
        raise ValueError(f"Не удалось прочитать DOCX файл: {e}") from e

    return "\n".join(parts).strip()


def _replace_in_paragraph(para: Paragraph, replacements: List[Tuple[str, str]]) -> None:
    """Заменяет подстроки в абзаце DOCX, стараясь сохранить форматирование run-элементов."""
    full_text = para.text
    if not full_text:
        return
    if not any(orig in full_text for orig, _ in replacements):
        return

    # Попытка пословной замены внутри каждого run (сохраняет стили)
    for run in para.runs:
        if not run.text:
            continue
        r_text = run.text
        changed = False
        for orig, tag in replacements:
            if orig in r_text:
                r_text = r_text.replace(orig, tag)
                changed = True
        if changed:
            run.text = r_text

    # Если фрагмент был разбит между несколькими run — заменяем в объединённом тексте
    updated_full = para.text
    if any(orig in updated_full for orig, _ in replacements):
        new_text = updated_full
        for orig, tag in replacements:
            if orig in new_text:
                new_text = new_text.replace(orig, tag)
        if para.runs:
            para.runs[0].text = new_text
            for r in para.runs[1:]:
                r.text = ""
        else:
            para.text = new_text


def mask_docx_bytes(
    file_bytes: bytes,
    entities: List[dict],
    value_to_tag: Union[Dict[Tuple[str, str], str], Dict[str, str]],
) -> bytes:
    """
    Применяет маскирование к исходному DOCX с сохранением таблиц, колонтитулов и структуры.
    Возвращает байты нового .docx файла.
    """
    # Собираем пары (оригинал -> токен) только для сущностей с action == 'mask'
    pairs: Dict[str, str] = {}
    for ent in entities:
        if ent.get("action") != "mask":
            continue
        val = ent.get("value", "")
        if not val:
            continue
        tag = None
        if isinstance(value_to_tag, dict):
            tag = value_to_tag.get((ent.get("type", ""), val)) or value_to_tag.get(val)
        if tag:
            pairs[val] = tag

    # Сортируем по убыванию длины оригинала, чтобы длинные фразы заменялись раньше коротких
    replacements = sorted(pairs.items(), key=lambda x: len(x[0]), reverse=True)

    doc = docx.Document(io.BytesIO(file_bytes))
    if replacements:
        seen_tcs: set = set()
        for para in doc.paragraphs:
            _replace_in_paragraph(para, replacements)
        for table in doc.tables:
            for para in _iter_table_paragraphs(table, seen_tcs):
                _replace_in_paragraph(para, replacements)
        for section in doc.sections:
            for hf in (
                section.header,
                section.first_page_header,
                section.even_page_header,
                section.footer,
                section.first_page_footer,
                section.even_page_footer,
            ):
                if hf is None or hf.is_linked_to_previous:
                    continue
                for para in hf.paragraphs:
                    _replace_in_paragraph(para, replacements)
                for table in hf.tables:
                    for para in _iter_table_paragraphs(table, seen_tcs):
                        _replace_in_paragraph(para, replacements)

    out_buf = io.BytesIO()
    doc.save(out_buf)
    return out_buf.getvalue()
