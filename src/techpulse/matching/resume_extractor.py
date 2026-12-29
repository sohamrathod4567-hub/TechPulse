"""
Pure, database-independent resume skill extraction and market-demand enrichment.

Reuses the canonical TechPulse skill taxonomy from `techpulse.etl.skill_extractor`.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from techpulse.etl.skill_extractor import (
    SKILL_TAXONOMY,
    TAXONOMY_CATEGORIES,
    extract_skills,
    extract_skills_by_category,
)
from techpulse.matching.resume_parser import EmptyDocumentError

TEXT_PREVIEW_LIMIT: int = 2000
SHORT_TEXT_WARNING_CHARS: int = 80


def analyze_resume_text(
    text: str,
    *,
    job_demand: Optional[Dict[str, int]] = None,
) -> Dict[str, Any]:
    """
    Analyze plain resume text and extract canonical technical skills.

    Args:
        text: Extracted or pasted resume text.
        job_demand: Optional mapping of canonical skill name to market job count.

    Returns:
        Dictionary of extraction metrics, sorted skill entries, categorized skills,
        preview text, and advisory warnings.

    Raises:
        EmptyDocumentError: If the normalized input text is empty.
    """
    normalized_text = (text or "").strip()
    if not normalized_text:
        raise EmptyDocumentError("Resume text cannot be empty.")

    demand_map = job_demand or {}
    char_count = len(normalized_text)
    word_count = len(normalized_text.split())

    detected_skills = extract_skills(normalized_text)
    raw_by_category = extract_skills_by_category(normalized_text)

    ordered_categories: Dict[str, List[str]] = {
        category: raw_by_category[category]
        for category in TAXONOMY_CATEGORIES
        if raw_by_category.get(category)
    }

    skills: List[Dict[str, Any]] = [
        {
            "skill": name,
            "category": SKILL_TAXONOMY[name].category,
            "market_job_count": int(demand_map.get(name, 0)),
        }
        for name in detected_skills
    ]
    skills.sort(key=lambda item: (-item["market_job_count"], item["skill"].lower()))

    total_taxonomy_skills = len(SKILL_TAXONOMY)
    total_skills_detected = len(detected_skills)
    taxonomy_coverage_pct = (
        round((total_skills_detected / total_taxonomy_skills) * 100.0, 1)
        if total_taxonomy_skills
        else 0.0
    )

    warnings: List[str] = []
    if char_count < SHORT_TEXT_WARNING_CHARS:
        warnings.append(
            "Very short text provided — extracted skills may be incomplete."
        )
    if total_skills_detected == 0:
        warnings.append(
            "No canonical technical skills from the TechPulse taxonomy were detected."
        )

    return {
        "char_count": char_count,
        "word_count": word_count,
        "total_skills_detected": total_skills_detected,
        "total_taxonomy_skills": total_taxonomy_skills,
        "taxonomy_coverage_pct": taxonomy_coverage_pct,
        "categories_detected": len(ordered_categories),
        "total_categories": len(TAXONOMY_CATEGORIES),
        "skills": skills,
        "skills_by_category": ordered_categories,
        "text_preview": normalized_text[:TEXT_PREVIEW_LIMIT],
        "warnings": warnings,
    }
