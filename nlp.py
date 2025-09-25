import re
from typing import List

# Lightweight fallback: tokenize, lowercase, deduplicate, keep medical-ish terms (letters, numbers, hyphens)
# Optionally, a ClinicalBERT extractor can be plugged here later.


def extract_terms(note_text: str) -> List[str]:
	text = note_text.lower()
	tokens = re.findall(r"[a-z0-9][a-z0-9\-]+", text)
	stop = {
		"the", "and", "or", "of", "to", "a", "in", "on", "for", "with", "as", "by", "is", "are",
		"was", "were", "has", "have", "had", "patient", "pt", "hx", "pmh", "hpi", "vs", "bp",
	}
	terms = [t for t in tokens if t not in stop and len(t) > 2]
	# Deduplicate preserving order
	seen = set()
	unique_terms: List[str] = []
	for t in terms:
		if t not in seen:
			seen.add(t)
			unique_terms.append(t)
	return unique_terms
