# Notebooks

| Notebook | Purpose |
|----------|---------|
| `01_data_exploration.ipynb` | Task 1 — load the three datasets, explore the unified schema, profile observations/events/impact_links/targets, and review the enrichment. |

## Regenerating

The notebook is generated from a linear cell list to keep version control clean
(no bulky execution outputs, no merge-conflict-prone JSON):

```bash
python scripts/build_notebook.py          # rebuild the .ipynb
jupyter nbconvert --to notebook --execute notebooks/01_data_exploration.ipynb  # run it
```

All data access goes through `src/data_loader.py`, so the notebook stays thin.
