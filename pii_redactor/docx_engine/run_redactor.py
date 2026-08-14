"""
Run-level text replacement algorithm for python-docx paragraphs.

Preserves inline styling (bold, italic, font name, size, underline, color)
by mapping character offsets to individual docx Run objects.
"""

from typing import List, Tuple
from docx.text.paragraph import Paragraph
from pii_redactor.models.entity import PIIEntity


def replace_entities_in_paragraph(
    paragraph: Paragraph,
    entities: List[PIIEntity],
    entity_replacements: List[str],
) -> int:
    """
    Replaces PII entities in a single docx Paragraph while strictly preserving
    Run formatting (bold, italic, font styles, colors).

    Args:
        paragraph: python-docx Paragraph object.
        entities: List of PIIEntity objects detected in this paragraph.
        entity_replacements: Corresponding synthetic replacement strings for each entity.

    Returns:
        Number of entities redacted in this paragraph.
    """
    if not entities or not paragraph.runs:
        return 0

    full_text = paragraph.text
    if not full_text:
        return 0

    # Pair entities with their replacement text and sort in reverse order by start_char
    # Processing from end to start prevents character offset shifts from corrupting remaining spans
    paired = sorted(
        zip(entities, entity_replacements),
        key=lambda pair: pair[0].start_char,
        reverse=True,
    )

    redacted_count = 0

    for entity, fake_text in paired:
        start_idx = entity.start_char
        end_idx = entity.end_char

        # Calculate cumulative character boundaries for each run in paragraph
        run_bounds: List[Tuple[int, int]] = []
        current_len = 0
        for run in paragraph.runs:
            run_len = len(run.text)
            run_bounds.append((current_len, current_len + run_len))
            current_len += run_len

        # Find starting run and ending run
        start_run_idx = -1
        end_run_idx = -1

        for r_idx, (r_start, r_end) in enumerate(run_bounds):
            if r_start <= start_idx < r_end and start_run_idx == -1:
                start_run_idx = r_idx
            if r_start < end_idx <= r_end and end_run_idx == -1:
                end_run_idx = r_idx

        # If entity boundaries match run structure
        if start_run_idx != -1 and end_run_idx != -1:
            if start_run_idx == end_run_idx:
                # Entity lies entirely inside a single Run
                run = paragraph.runs[start_run_idx]
                r_start, _ = run_bounds[start_run_idx]
                local_start = start_idx - r_start
                local_end = end_idx - r_start
                
                run.text = run.text[:local_start] + fake_text + run.text[local_end:]
                redacted_count += 1
            else:
                # Entity spans across multiple Runs
                first_run = paragraph.runs[start_run_idx]
                r_start_first, _ = run_bounds[start_run_idx]
                local_start = start_idx - r_start_first
                
                last_run = paragraph.runs[end_run_idx]
                r_start_last, _ = run_bounds[end_run_idx]
                local_end = end_idx - r_start_last

                # Update first run to keep prefix + fake text
                first_run.text = first_run.text[:local_start] + fake_text

                # Clear text in middle runs
                for m_idx in range(start_run_idx + 1, end_run_idx):
                    paragraph.runs[m_idx].text = ""

                # Update last run to keep suffix
                last_run.text = last_run.text[local_end:]
                redacted_count += 1

    return redacted_count
