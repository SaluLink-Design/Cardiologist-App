import os
import io
import pandas as pd
from typing import Optional

WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONDITIONS = os.path.join(WORKSPACE_DIR, "HEART AND VASCULATURE CHRONIC CONDITIONs.csv")
DEFAULT_BASKETS = os.path.join(WORKSPACE_DIR, "Heart and vasculatore treatment basket.csv")


def _read_csv(uploaded, default_path: Optional[str]) -> pd.DataFrame:
	if uploaded is not None:
		return pd.read_csv(uploaded)
	if default_path and os.path.exists(default_path):
		return pd.read_csv(default_path)
	return pd.DataFrame()


def load_conditions_dataset(uploaded_file, use_default: bool = True) -> pd.DataFrame:
	if not use_default and uploaded_file is None:
		return pd.DataFrame()
	return _read_csv(uploaded_file, DEFAULT_CONDITIONS if use_default else None)


def load_baskets_dataset(uploaded_file, use_default: bool = True) -> pd.DataFrame:
	if not use_default and uploaded_file is None:
		return pd.DataFrame()
	return _read_csv(uploaded_file, DEFAULT_BASKETS if use_default else None)
