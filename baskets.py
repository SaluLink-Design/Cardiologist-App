from typing import Dict, List, Tuple
import pandas as pd
from matcher import ConfirmedCondition


def _norm(s: str) -> str:
	return (s or "").strip().lower()


def _parse_limit(v) -> int:
	try:
		iv = int(v)
		return iv if iv >= 0 else 0
	except Exception:
		return 1


def get_baskets_for_condition(confirmed: ConfirmedCondition, baskets_df: pd.DataFrame) -> Tuple[List[Dict], List[Dict]]:
	if baskets_df is None or baskets_df.empty:
		return [], []

	# Try to match by condition name or any ICD-10 code
	cond_name_norm = _norm(confirmed.condition_name)
	icd_norms = set(_norm(c) for c in confirmed.icd10_codes)

	candidates = []
	for _, row in baskets_df.iterrows():
		row_cond = _norm(str(row.get("Condition", row.get("condition", ""))))
		row_icd = _norm(str(row.get("ICD10", row.get("ICD-10", row.get("ICD", "")))))
		if row_cond == cond_name_norm or (row_icd and row_icd in icd_norms):
			candidates.append(row)

	diag_items: List[Dict] = []
	mgmt_items: List[Dict] = []

	for row in candidates:
		cat = str(row.get("Category", row.get("Basket", ""))).strip().lower()
		description = str(row.get("Procedure", row.get("Description", ""))).strip()
		code = str(row.get("Code", row.get("Procedure Code", row.get("Test Code", "")))).strip()
		limit_val = row.get("Limit", row.get("Coverage", row.get("Number of Tests", 1)))
		limit_int = _parse_limit(limit_val)
		entry = {"description": description, "code": code, "limit": limit_int}
		if "diagn" in cat:
			diag_items.append(entry)
		else:
			mgmt_items.append(entry)

	return diag_items, mgmt_items
