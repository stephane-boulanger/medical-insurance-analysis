PY := .venv/bin/python

.PHONY: run dashboard clean

.venv: requirements.txt
	python3 -m venv .venv
	$(PY) -m pip install -q -r requirements.txt
	@touch .venv

# Full analysis: EDA, cleaning, feature exploration, charts, regional analysis
run: .venv
	MPLBACKEND=Agg $(PY) run_all.py

# Interactive dashboard on http://localhost:8501 (needs the cleaned data produced by `make run`)
dashboard: .venv
	$(PY) -m streamlit run dashboard_app.py

clean:
	rm -rf .venv
