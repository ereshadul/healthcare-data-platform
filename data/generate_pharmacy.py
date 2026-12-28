"""Build the partner pharmacy feed as Parquet, one folder per month. Run after generate.py.

Usage: python data/generate_pharmacy.py
Files from July 2026 onward carry one extra column, days_supply.
"""
from pyspark.sql import SparkSession, functions as F

OUT = "data/raw/pharmacy_parquet"
spark = (SparkSession.builder.master("local[2]").appName("pharmacy").config("spark.sql.session.timeZone", "UTC")
         .config("spark.sql.sources.partitionOverwriteMode", "dynamic").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
pick = lambda n, salt: F.pmod(F.xxhash64("encounter", F.lit(salt)), F.lit(n)).cast("int")
fills = (spark.read.csv("data/raw/history/medications.csv", header=True)
         .filter("start >= '2026-01-01' and code is not null")
         .select(F.concat(F.lit("RX"), F.substring("encounter", 2, 6)).alias("fill_id"),
                 F.col("patient").alias("patient_id"), F.col("encounter").alias("encounter_id"),
                 F.col("code").alias("rxnorm_code"),
                 F.date_add(F.to_date(F.substring("start", 1, 10)), pick(5, "d")).alias("fill_date"),
                 (F.lit(30) * (pick(3, "q") + 1)).alias("quantity"),
                 F.col("totalcost").cast("decimal(10,2)").alias("cost"),
                 F.element_at(F.array(F.lit(30), F.lit(60), F.lit(90)), pick(3, "q") + 1).alias("days_supply"))
         .withColumn("fill_month", F.date_format("fill_date", "yyyy-MM")).coalesce(1).sortWithinPartitions("fill_month", "fill_id"))
fills.filter("fill_month < '2026-07'").drop("days_supply").write.mode("overwrite").partitionBy("fill_month").parquet(OUT)
fills.filter("fill_month >= '2026-07'").write.mode("overwrite").partitionBy("fill_month").parquet(OUT)
print("pharmacy fills:", spark.read.parquet(OUT).count())
spark.stop()
