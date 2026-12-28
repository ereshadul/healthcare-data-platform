"""Make large, uneven claims and lab tables for performance work. Run it locally, not on Databricks.

Usage: python data/scale_up.py [copies]     (default 50; writes Parquet to data/large)
"""
import sys
from pyspark.sql import SparkSession, functions as F

copies = int(sys.argv[1]) if len(sys.argv) > 1 else 50
spark = SparkSession.builder.master("local[*]").appName("scale_up").config("spark.driver.memory", "4g").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
n = spark.range(copies).withColumnRenamed("id", "copy")
enc = (spark.read.csv("data/raw/history/encounters.csv", header=True)
       .select(F.col("id").alias("appointmentid"), F.col("organization").alias("facility_id")))
claims = (spark.read.csv("data/raw/history/claims.csv", header=True).join(enc, "appointmentid", "left").crossJoin(n)
          .withColumn("id", F.concat_ws("-", "id", "copy"))
          # one facility holds most of the rows
          .withColumn("facility_id", F.when(F.col("copy") % 10 < 7, F.lit("F00")).otherwise(F.col("facility_id"))).drop("copy"))
labs = (spark.read.csv("data/raw/history/observations.csv", header=True).crossJoin(n)
        # one patient holds most of the rows
        .withColumn("patient", F.when(F.col("copy") % 10 < 6, F.lit("P00001")).otherwise(F.col("patient"))).drop("copy"))
for name, df in (("claims", claims), ("labs", labs)):
    df.write.mode("overwrite").parquet(f"data/large/{name}")
    print(name, f"{spark.read.parquet(f'data/large/{name}').count():,}")
spark.stop()
