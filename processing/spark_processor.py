"""
SkyCast — PySpark Feature Engineering Pipeline
Reads raw weather parquet from MinIO, engineers features,
and writes processed parquet back to MinIO.
"""

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import DoubleType
import os
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

MINIO_ENDPOINT   = os.getenv("MINIO_ENDPOINT",   "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY",  "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY",  "minioadmin")
BUCKET           = os.getenv("MINIO_BUCKET",      "skycast")

RAW_PATH       = f"s3a://{BUCKET}/raw/"
PROCESSED_PATH = f"s3a://{BUCKET}/processed/"


def create_spark_session() -> SparkSession:
    return (
        SparkSession.builder
        .appName("SkyCast-FeatureEngineering")
        .config("spark.hadoop.fs.s3a.endpoint",              f"http://{MINIO_ENDPOINT}")
        .config("spark.hadoop.fs.s3a.access.key",            MINIO_ACCESS_KEY)
        .config("spark.hadoop.fs.s3a.secret.key",            MINIO_SECRET_KEY)
        .config("spark.hadoop.fs.s3a.path.style.access",     "true")
        .config("spark.hadoop.fs.s3a.impl",                   "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.sql.shuffle.partitions",               "8")
        .config("spark.sql.adaptive.enabled",                 "true")
        .getOrCreate()
    )


def run_pipeline(input_path: str = RAW_PATH, output_path: str = PROCESSED_PATH):
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    # ── 1. Load ───────────────────────────────────────────────────────────────
    log.info("Loading raw data from %s", input_path)
    df = spark.read.parquet(input_path)
    log.info("Raw record count: %d", df.count())

    # ── 2. Clean ──────────────────────────────────────────────────────────────
    df = (
        df
        .dropDuplicates(["city", "timestamp"])
        .dropna(subset=["temperature", "humidity", "pressure"])
        .fillna({"rainfall": 0.0, "snow_1h": 0.0, "visibility": 10000})
        .withColumn("temperature", df["temperature"].cast(DoubleType()))
        .withColumn("humidity",    df["humidity"].cast(DoubleType()))
        .withColumn("pressure",    df["pressure"].cast(DoubleType()))
        .withColumn("wind_speed",  df["wind_speed"].cast(DoubleType()))
        .withColumn("rainfall",    df["rainfall"].cast(DoubleType()))
    )

    # ── 3. Parse & extract time features ─────────────────────────────────────
    df = df.withColumn("timestamp", F.to_timestamp("timestamp"))
    df = (
        df
        .withColumn("hour",        F.hour("timestamp"))
        .withColumn("day_of_week", F.dayofweek("timestamp"))
        .withColumn("month",       F.month("timestamp"))
        .withColumn("day_of_year", F.dayofyear("timestamp"))
        .withColumn("is_weekend",  (F.dayofweek("timestamp").isin([1, 7])).cast("int"))
        # Cyclical encoding — preserves periodicity for LSTM
        .withColumn("hour_sin",    F.sin(2 * 3.14159 * F.col("hour") / 24))
        .withColumn("hour_cos",    F.cos(2 * 3.14159 * F.col("hour") / 24))
        .withColumn("month_sin",   F.sin(2 * 3.14159 * F.col("month") / 12))
        .withColumn("month_cos",   F.cos(2 * 3.14159 * F.col("month") / 12))
    )

    # ── 4. Lag features (per city, ordered by time) ───────────────────────────
    w = Window.partitionBy("city").orderBy("timestamp")
    for lag in [1, 3, 6, 12, 24]:
        df = (
            df
            .withColumn(f"temp_lag_{lag}h", F.lag("temperature", lag).over(w))
            .withColumn(f"rain_lag_{lag}h", F.lag("rainfall",    lag).over(w))
            .withColumn(f"wind_lag_{lag}h", F.lag("wind_speed",  lag).over(w))
        )

    # ── 5. Rolling statistics ─────────────────────────────────────────────────
    w6  = w.rowsBetween(-6,  0)
    w24 = w.rowsBetween(-24, 0)
    df = (
        df
        .withColumn("temp_rolling_mean_6h",  F.avg("temperature").over(w6))
        .withColumn("temp_rolling_std_6h",   F.stddev("temperature").over(w6))
        .withColumn("temp_rolling_mean_24h", F.avg("temperature").over(w24))
        .withColumn("temp_rolling_std_24h",  F.stddev("temperature").over(w24))
        .withColumn("rain_rolling_sum_6h",   F.sum("rainfall").over(w6))
        .withColumn("rain_rolling_sum_24h",  F.sum("rainfall").over(w24))
        .withColumn("wind_rolling_max_6h",   F.max("wind_speed").over(w6))
    )

    # ── 6. Drop nulls introduced by lag windows ───────────────────────────────
    lag_cols = [f"temp_lag_{l}h" for l in [1, 3, 6, 12, 24]]
    df = df.dropna(subset=lag_cols)

    # ── 7. Write processed parquet ────────────────────────────────────────────
    log.info("Writing processed data to %s", output_path)
    (
        df.write
        .mode("overwrite")
        .partitionBy("city")
        .parquet(output_path)
    )

    final_count = df.count()
    log.info("Pipeline complete. Processed records: %d", final_count)
    spark.stop()
    return final_count


if __name__ == "__main__":
    run_pipeline()
