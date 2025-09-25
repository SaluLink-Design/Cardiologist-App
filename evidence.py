from typing import Dict, List


class EvidenceStore:
	def __init__(self) -> None:
		self._store: Dict[str, List[bytes]] = {}

	def attach(self, key: str, files) -> None:
		if key not in self._store:
			self._store[key] = []
		for f in files:
			try:
				self._store[key].append(f.read())
			except Exception:
				pass

	def get(self, key: str) -> List[bytes]:
		return self._store.get(key, [])

	def items(self):
		return self._store.items()

	def clear(self) -> None:
		self._store.clear()
