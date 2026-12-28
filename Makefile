PY := .venv/bin/python

.PHONY: run page test dashboard clean

.venv: requirements.txt
	python3 -m venv .venv
	$(PY) -m pip install -q -r requirements.txt
	@touch .venv

# Full analysis: EDA, cleaning, feature exploration, charts, regional analysis, then the report and the model
run: .venv
	MPLBACKEND=Agg $(PY) run_all.py
	$(PY) report.py
	$(PY) model.py

# Tests of the cleaning step, the dashboard figures, the report and the model (tracked data untouched)
test: .venv
	$(PY) -m pytest -q

# The page: page/index.html, one file that works offline
page: .venv
	$(PY) build_page.py

# Interactive dashboard on http://localhost:8501 (needs the cleaned data produced by `make run`)
dashboard: .venv
	$(PY) -m streamlit run dashboard_app.py

clean:
	rm -rf .venv
