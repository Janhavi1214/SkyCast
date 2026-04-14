"""
SkyCast — MLflow Model Registry Helper
Promotes best-performing model runs to Production stage.
"""

import mlflow
from mlflow.tracking import MlflowClient
import os
import logging

log = logging.getLogger(__name__)
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")


def promote_best_model(experiment_name: str, metric: str = "rmse",
                       model_name: str = "skycast-lstm"):
    mlflow.set_tracking_uri(TRACKING_URI)
    client = MlflowClient()

    exp = client.get_experiment_by_name(experiment_name)
    if not exp:
        raise ValueError(f"Experiment '{experiment_name}' not found.")

    runs = client.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=[f"metrics.{metric} ASC"],
        max_results=1,
    )
    if not runs:
        raise ValueError("No runs found.")

    best_run = runs[0]
    run_id   = best_run.info.run_id
    rmse     = best_run.data.metrics.get(metric, None)
    log.info("Best run: %s  %s=%.4f", run_id, metric, rmse)

    model_uri = f"runs:/{run_id}/model"
    try:
        client.create_registered_model(model_name)
    except Exception:
        pass  # already exists

    mv = client.create_model_version(
        name=model_name, source=model_uri, run_id=run_id
    )
    client.transition_model_version_stage(
        name=model_name, version=mv.version, stage="Production"
    )
    log.info("Promoted version %s of '%s' to Production.", mv.version, model_name)
    return mv


if __name__ == "__main__":
    promote_best_model("skycast-lstm", model_name="skycast-lstm")
    promote_best_model("skycast-xgboost", model_name="skycast-xgboost")
