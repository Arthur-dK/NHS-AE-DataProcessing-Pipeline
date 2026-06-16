# MSitAE Data Processing Pipeline (AE1)

A reusable Python library for loading, cleaning, analysing, and visualising NHS England **Monthly Situation Report - A&E (MSitAE)** data (2024–25). The pipeline is scoped for an **NHS performance analyst** who needs comparable A&E metrics across time and providers without rewriting workflows for each table.

**Core metrics:**

- Total monthly A&E attendance
- Percentage of patients seen within 4 hours
- Emergency admissions via A&E

**Datasets used:** Tables **4**, **6**, **10**, and **13** (CSV files in `data/`).

For design rationale, worked examples, charts, findings, and reflective discussion, see [`notebook.ipynb`](notebook.ipynb).

---

## Requirements

- Python **3.11+**
- Dependencies: `pandas`, `numpy`, `matplotlib` (installed automatically with the package)

---

## Installation

From the project root:

```bash
pip install -e .
```

To install development dependencies (pytest):

```bash
pip install -e ".[dev]"
```

---

## Quick start

Run the test suite:

```bash
pytest
```

Open the full analysis notebook:

```bash
jupyter notebook notebook.ipynb
```

### Minimal usage pattern

Each workflow follows the same stages: **load → configure preprocessing → run pipeline → analyse → visualise**.

```python
from AE1.main.loaders import CSVAELoader
from AE1.main.preprocessing import FixColumnTypes, DropMissingValues
from AE1.main.config import PipelineConfig
from AE1.main.pipeline import DataProcessingPipeline
from AE1.main.analysis import AEAnalysis
from AE1.main.visualisation import AEVisualiser

# 1. Load
loader = CSVAELoader(file_path="data/AE2425_ECDS_MSitAE_Tables - Table 4.csv")
data = loader.load()

# 2. Configure preprocessing steps for this table
config = PipelineConfig()
config.add_step(FixColumnTypes({
    "Month": "datetime",
    "Under 4 hours attendances per day": "float",
    "Under 4 hours per day 12 month rolling average": "float",
}))
config.add_step(DropMissingValues())

# 3. Run pipeline
pipeline = DataProcessingPipeline(data=data, preprocessing_steps=config.preprocessing_steps)
pipeline.run()
df = pipeline.get_processed_data()

# 4. Analyse and visualise
analysis = AEAnalysis(df)
att_trend = analysis.national_attendance_trend()

visualiser = AEVisualiser()
visualiser.plot_national_attendance_trend(att_trend)
```

Table-specific type dictionaries and step sequences differ per dataset. **Configuration A** and **Configuration B** in the notebook show complete examples for all four tables.

---

## Project structure

```
AE1/
├── AE1/                  # Package entry point (re-exports main modules)
├── main/
│   ├── loaders.py        # CSV loading and metadata stripping
│   ├── preprocessing.py  # Composable cleaning steps
│   ├── config.py         # PipelineConfig (ordered step lists)
│   ├── pipeline.py       # DataProcessingPipeline
│   ├── analysis.py       # Metric-specific transformations
│   └── visualisation.py  # Matplotlib charts
├── data/                 # MSitAE CSV tables (4, 6, 10, 13)
├── test/                 # Unit tests
├── notebook.ipynb        # Full report: design, examples, visualisations
└── pyproject.toml
```

---

## Use cases

The pipeline supports two analyst workflows demonstrated in the notebook.

### Configuration A: National trend monitoring

**Goal:** Track national performance over roughly the last decade.

| Output | Source table | Chart type |
|--------|--------------|------------|
| Yearly attendance trend | Table 4 | Line chart |
| Yearly emergency admissions | Table 10 | Line chart |
| Monthly % within 4 hours | Table 4 | Line chart |

### Configuration B: Provider comparison

**Goal:** Compare trust-level 4-hour performance and identify improvement.

| Output | Source table | Chart type |
|--------|--------------|------------|
| Provider performance snapshot | Table 13 | Bar chart |
| Providers ordered by 4-hour attendance | Table 6 | Bar chart |
| Decade average vs latest year | Tables 6 & 13 | Comparison chart |

**Key insight:** Table 6 reports decade-long averages while Table 13 covers the latest year only. Comparing the two highlights which providers have improved most on 4-hour performance relative to their longer-term baseline.

---

## Architecture

Processing is split into separate concerns so tables with different shapes can share the same workflow:

1. **Loader** (`CSVAELoader`): reads CSVs and strips NHS metadata rows before parsing.
2. **Preprocessing**: small, single-responsibility steps with a common `.process()` interface:
   - `FixColumnTypes`, `DropMissingValues`, `NormalizeColumn`
   - `RemoveDuplicatesStep`, `HandleMissingValuesStep`
   - `FilterYearStep`, `FilterProviderStep`
3. **Config** (`PipelineConfig`): builds ordered step lists without changing pipeline code.
4. **Pipeline** (`DataProcessingPipeline`): runs steps in sequence.
5. **Analysis** (`AEAnalysis`): produces chart-ready summary DataFrames.
6. **Visualisation** (`AEVisualiser`): line charts for national trends; bar charts for provider comparisons.

A UML class diagram is included in [`notebook.ipynb`](notebook.ipynb).

---

## Preprocessing steps (summary)

| Step | Purpose |
|------|---------|
| `FixColumnTypes` | Parse dates and numeric columns stored as strings (commas, symbols) |
| `DropMissingValues` | Remove empty rows and unnamed columns from metadata |
| `NormalizeColumn` | Standardise column values for analysis |
| `RemoveDuplicatesStep` | Drop duplicate provider or metric rows |
| `HandleMissingValuesStep` | Fill or handle incomplete rows consistently |
| `FilterYearStep` | Restrict to a chosen year or period |
| `FilterProviderStep` | Restrict to selected providers |

The same pipeline class can target Table 4 or Table 13 by swapping the configured step list.

---

## Testing

```bash
pytest
```

Tests cover loaders, preprocessing steps, pipeline execution, and analysis functions in `test/`.

---

## Extensibility

- **New years of data:** Core logic is not tied to a specific year; update `FilterYearStep` (or equivalent) as needed.
- **New metrics:** Add methods to `AEAnalysis` and optional plots in `AEVisualiser`; loading and preprocessing stay unchanged.
- **New preprocessing steps:** Implement `PreprocessingStep` with a `.process()` method and register via `PipelineConfig`.
- **New data sources:** Extend or add loaders with the appropriate column type mappings.

See the **Technical Impact** section in the notebook for fuller discussion.

---

## Limitations

- Some column names and assumptions are hard-coded in analysis functions.
- Analysis steps expect specific columns; switching tables without updating configuration can fail silently or raise errors.
- There is no built-in data versioning or schema validation beyond basic loader checks.

See the **Social & Workflow Impact** section in the notebook for collaboration and transparency notes.

---

## Full report

[`notebook.ipynb`](notebook.ipynb) contains:

- Target user needs and dataset justification
- Design and pipeline decisions
- UML class diagram
- Configuration A and B with code, outputs, and charts
- Technical and social/workflow impact discussion

---