from dataclasses import dataclass
from typing import List
import pandas as pd
from rapidfuzz import process, fuzz


@dataclass
class ConfirmedCondition:
	condition_name: str
	icd10_codes: List[str]
	icd10_descriptions: List[str]


def _normalize(s: str) -> str:
	return (s or "").strip().lower()


def _candidate_label(row: pd.Series) -> str:
	# Constructs a label for fuzzy matching: condition + codes + descriptions
	name = str(row.get("Condition", row.get("condition", "")))
	codes = str(row.get("ICD10", row.get("ICD-10", row.get("ICD", ""))))
	desc = str(row.get("Description", row.get("ICD Description", "")))
	return f"{name} {codes} {desc}".strip()


def suggest_conditions(terms: List[str], conditions_df: pd.DataFrame, limit: int = 5) -> List[ConfirmedCondition]:
	if conditions_df is None or conditions_df.empty:
		return []

	labels = conditions_df.apply(_candidate_label, axis=1).tolist()
	query = " ".join(terms)
	results = process.extract(query, labels, scorer=fuzz.WRatio, limit=limit)

	suggestions: List[ConfirmedCondition] = []
	for match, score, idx in results:
		row = conditions_df.iloc[idx]
		name = str(row.get("Condition", row.get("condition", "Unknown Condition")))
		# ICD codes may be comma-separated
		codes_raw = str(row.get("ICD10", row.get("ICD-10", row.get("ICD", ""))))
		codes = [c.strip() for c in codes_raw.split(",") if c.strip()]
		desc_raw = str(row.get("Description", row.get("ICD Description", "")))
		descs = [d.strip() for d in desc_raw.split(";") if d.strip()] or [desc_raw]
		suggestions.append(ConfirmedCondition(name, codes, descs))

	return suggestions
