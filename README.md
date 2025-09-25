## SaluLink Specialist Aid Documentation App

Run locally:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Default datasets (override via UI uploads):
- `HEART AND VASCULATURE CHRONIC CONDITIONs.csv`
- `Heart and vasculatore treatment basket.csv`

Features:
- Free-text note analysis (ClinicalBERT optional; lightweight fallback included)
- Condition + ICD-10 matching
- PMB treatment basket mapping (diagnostic and ongoing management)
- Evidence upload per selected item
- Claim summary and PDF export
