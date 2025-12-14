import pandas as pd
import matplotlib.pyplot as plt
import json
from pathlib import Path
from app.utils.file_utils import task_output_paths

plt.switch_backend("Agg")  # headless

def process_file_sync(filepath: str, task_id: str) -> dict:
    """
    Synchronous, CPU-bound processing. Intended to be run in FastAPI BackgroundTasks.
    Reads CSV/XLSX, computes numeric stats, saves hist and corr images, writes summary.json
    """
    p = Path(filepath)
    if p.suffix.lower() == ".csv":
        df = pd.read_csv(filepath)
    else:
        df = pd.read_excel(filepath)

    numeric = df.select_dtypes(include=["number"])

    summary = {
        "mean": numeric.mean().to_dict(),
        "median": numeric.median().to_dict(),
        "count": int(len(df)),
        "columns": df.columns.tolist()
    }

    paths = task_output_paths(task_id)

    # Histogram for first numeric column (if exists)
    if numeric.shape[1] > 0:
        col = numeric.columns[0]
        plt.figure()
        numeric[col].dropna().plot(kind="hist", bins=20)
        plt.title(f"Histogram: {col}")
        plt.xlabel(col)
        plt.tight_layout()
        plt.savefig(paths["hist"])
        plt.close()

    # Correlation heatmap (if more than 1 numeric column)
    if numeric.shape[1] > 1:
        corr = numeric.corr()
        plt.figure(figsize=(6, 5))
        plt.imshow(corr, aspect="auto", interpolation="nearest")
        plt.colorbar()
        plt.xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
        plt.yticks(range(len(corr.index)), corr.index)
        plt.title("Correlation Matrix")
        plt.tight_layout()
        plt.savefig(paths["corr"])
        plt.close()

    # Save summary.json
    with open(paths["summary"], "w") as f:
        json.dump(summary, f, indent=2)

    return summary
