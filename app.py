import streamlit as st
import pandas as pd
from typing import Dict, List, Optional, Tuple

from data_loader import load_conditions_dataset, load_baskets_dataset
from nlp import extract_terms
from matcher import suggest_conditions, ConfirmedCondition
from baskets import get_baskets_for_condition
from evidence import EvidenceStore
from pdf_export import export_claim_pdf

st.set_page_config(page_title="SaluLink Specialist Aid", layout="wide")

if "evidence_store" not in st.session_state:
	st.session_state["evidence_store"] = EvidenceStore()

if "confirmed_condition" not in st.session_state:
	st.session_state["confirmed_condition"] = None

if "selected_basket_items" not in st.session_state:
	st.session_state["selected_basket_items"] = {}

st.title("SaluLink Specialist Aid Documentation App")

with st.sidebar:
	st.header("Datasets")
	conditions_file = st.file_uploader("CMS Chronic Conditions CSV", type=["csv"], key="conditions_csv")
	baskets_file = st.file_uploader("Discovery Treatment Baskets CSV", type=["csv"], key="baskets_csv")
	use_default = st.checkbox("Use default local CSVs if no upload", value=True)

conditions_df = load_conditions_dataset(conditions_file, use_default=use_default)
baskets_df = load_baskets_dataset(baskets_file, use_default=use_default)

st.subheader("1) Clinical Notes Input")
clinical_note = st.text_area("Paste or type clinical notes", height=220)

col1, col2 = st.columns([1, 2])
with col1:
	analyse_clicked = st.button("Analyse")
with col2:
	reset_clicked = st.button("Reset Workflow")

if reset_clicked:
	st.session_state["confirmed_condition"] = None
	st.session_state["selected_basket_items"] = {}
	st.session_state["evidence_store"].clear()
	st.experimental_rerun()

extracted_terms: List[str] = []
if analyse_clicked and clinical_note.strip():
	extracted_terms = extract_terms(clinical_note)

if extracted_terms:
	st.subheader("2) Suggested Conditions (Authi 1.0)")
	suggestions = suggest_conditions(extracted_terms, conditions_df)
	if not suggestions:
		st.info("No close matches found. Try editing the note or uploading a different dataset.")
	else:
		for idx, s in enumerate(suggestions):
			with st.expander(f"{s.condition_name} | ICD-10: {', '.join(s.icd10_codes)}"):
				st.write(s.icd10_descriptions)
				if st.button("Confirm", key=f"confirm_{idx}"):
					st.session_state["confirmed_condition"] = s
					st.experimental_rerun()

confirmed: Optional[ConfirmedCondition] = st.session_state.get("confirmed_condition")
if confirmed is not None:
	st.subheader("3) PMB Compliance: Treatment Baskets")
	diag_items, mgmt_items = get_baskets_for_condition(confirmed, baskets_df)

	def render_basket(title: str, items: List[Dict]):
		st.markdown(f"**{title}**")
		for item in items:
			key = f"{title}_{item['code']}_{item['description']}"
			cols = st.columns([3, 1, 1, 2])
			with cols[0]:
				st.text(item["description"])  # description
			with cols[1]:
				st.text(item["code"])  # code
			with cols[2]:
				st.text(str(item["limit"]))  # coverage limit
			with cols[3]:
				qty = st.number_input("Qty", min_value=0, max_value=int(item["limit"]) if item["limit"] is not None else 50, value=0, key=f"qty_{key}")
				if qty > 0:
					st.session_state["selected_basket_items"][key] = {
						"description": item["description"],
						"code": item["code"],
						"limit": item["limit"],
						"qty": qty,
						"category": title,
					}
				elif key in st.session_state["selected_basket_items"]:
					del st.session_state["selected_basket_items"][key]

	render_basket("Diagnostic Basket", diag_items)
	st.divider()
	render_basket("Ongoing Management Basket", mgmt_items)

	st.subheader("4) Upload Supporting Evidence")
	selected = st.session_state["selected_basket_items"]
	if not selected:
		st.info("Select procedures/tests and quantities before uploading evidence.")
	else:
		for key, item in selected.items():
			st.markdown(f"- {item['category']}: {item['description']} (Code: {item['code']}, Qty: {item['qty']})")
			files = st.file_uploader("Upload evidence", accept_multiple_files=True, key=f"evidence_{key}")
			if files:
				st.session_state["evidence_store"].attach(key, files)

	st.subheader("5) Claim Review and Export")
	if st.button("Generate Claim PDF"):
		pdf_bytes = export_claim_pdf(
			condition_name=confirmed.condition_name,
			icd10_codes=confirmed.icd10_codes,
			icd10_descriptions=confirmed.icd10_descriptions,
			selected_items=list(st.session_state["selected_basket_items"].values()),
			evidence=st.session_state["evidence_store"],
		)
		st.download_button(
			label="Download Claim PDF",
			data=pdf_bytes,
			file_name="claim.pdf",
			mime="application/pdf",
		)
