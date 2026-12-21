"""Build a self-contained, credential-free copy of the dashboard for static hosts."""

import json
import shutil
import sys
from pathlib import Path

import pandas as pd
from sklearn.ensemble._iforest import _average_path_length

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.anomaly_tool import load_model as forest
from tools.prediction_tool import load_model as regression


def export(out):
    out.mkdir(exist_ok=True, parents=True)
    for asset in ("index.html", "app.css", "app.js", "solar.svg"):
        shutil.copyfile(ROOT / "frontend" / asset, out / asset)
    data = pd.read_csv(ROOT / "data/processed/analysis_results.csv")
    fields = [
        "DATE_TIME",
        "INVERTER_ID",
        "AC_POWER",
        "EXPECTED_AC_POWER",
        "IRRADIATION",
        "AMBIENT_TEMPERATURE",
        "MODULE_TEMPERATURE",
        "ANOMALY",
    ]
    model = forest()
    trees = []
    # A leaf stores its full adjusted path length. Internal nodes hold the
    # feature, threshold and child indices in sklearn's original order.
    for i, estimator in enumerate(model.estimators_):
        t = estimator.tree_
        path = (
            model._decision_path_lengths[i] + model._average_path_length_per_tree[i] - 1
        )
        trees.append(
            [
                [
                    int(t.feature[n]),
                    float(t.threshold[n]),
                    int(t.children_left[n]),
                    int(t.children_right[n]),
                ]
                if t.children_left[n] >= 0
                else float(path[n])
                for n in range(t.node_count)
            ]
        )
    payload = {
        "trees": trees,
        "offset": float(model.offset_),
        "normalizer": float(_average_path_length([model.max_samples_])[0]),
        "coef": regression().coef_.tolist(),
        "intercept": float(regression().intercept_),
        "notes": (ROOT / "rag/knowledge.txt").read_text().strip().split("\n\n"),
        "rows": data[fields].values.tolist(),
    }
    (out / "demo.json").write_text(
        json.dumps(payload, allow_nan=False, separators=(",", ":"))
    )


if __name__ == "__main__":
    export(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist")
