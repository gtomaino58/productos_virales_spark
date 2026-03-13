from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    to_timestamp,
    date_trunc,
    count,
    lag,
    when,
    unix_timestamp,
    broadcast,
    desc,
    countDistinct
)
from pyspark.sql.window import Window


def main():
    spark = SparkSession.builder \
        .appName("Practica_Productos_Virales") \
        .config("spark.sql.shuffle.partitions", "16") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    print("=== INICIO PIPELINE PRODUCTOS VIRALES ===")

    # =========================
    # 1. Carga de datasets
    # =========================
    purchases = spark.read.csv(
        "/data/purchases.csv",
        header=False,
        inferSchema=True
    ).toDF("user_id", "product_id", "timestamp", "price")

    products = spark.read.csv(
        "/data/products.csv",
        header=False,
        inferSchema=True
    ).toDF("product_id", "category")

    print("Compras cargadas:", purchases.count())
    print("Productos cargados:", products.count())

    # =========================
    # 2. Selección de columnas útiles
    # =========================
    purchases_prepared = purchases.select(
        col("product_id"),
        to_timestamp(col("timestamp")).alias("ts")
    ).withColumn(
        "hour",
        date_trunc("hour", col("ts"))
    ).drop("ts")

    # =========================
    # 3. Compras por producto y hora
    # =========================
    purchases_by_hour = purchases_prepared.groupBy(
        "product_id", "hour"
    ).agg(
        count("*").alias("purchases_last_hour")
    )

    print("Filas tras agregación por producto y hora:", purchases_by_hour.count())

    # =========================
    # 4. Ventana para hora anterior
    # =========================
    w = Window.partitionBy("product_id").orderBy("hour")

    with_previous = purchases_by_hour.withColumn(
        "previous_hour",
        lag("hour").over(w)
    ).withColumn(
        "purchases_previous_hour",
        lag("purchases_last_hour").over(w)
    )

    # =========================
    # 5. Validar horas consecutivas
    # =========================
    with_consecutive = with_previous.withColumn(
        "is_consecutive_hour",
        (unix_timestamp(col("hour")) - unix_timestamp(col("previous_hour")) == 3600)
    )

    # =========================
    # 6. Calcular growth_rate
    # =========================
    viral_candidates = with_consecutive.withColumn(
        "growth_rate",
        when(
            (col("is_consecutive_hour") == True) &
            (col("purchases_previous_hour").isNotNull()) &
            (col("purchases_previous_hour") > 0),
            col("purchases_last_hour") / col("purchases_previous_hour")
        )
    )

    viral_products = viral_candidates.filter(
        col("growth_rate") > 3
    ).select(
        "product_id",
        "hour",
        "purchases_previous_hour",
        "purchases_last_hour",
        "growth_rate"
    )

    print("Eventos virales detectados:", viral_products.count())

    # =========================
    # 7. Join con products usando broadcast
    # =========================
    viral_with_category = viral_products.join(
        broadcast(products),
        on="product_id",
        how="inner"
    )

    # =========================
    # 8. Top 10 categorías
    # =========================
    top10_categories = viral_with_category.groupBy(
        "category"
    ).agg(
        countDistinct("product_id").alias("viral_products_count")
    ).orderBy(
        desc("viral_products_count")
    ).limit(10)

    print("=== TOP 10 CATEGORÍAS CON MÁS PRODUCTOS VIRALES ===")
    top10_categories.show(10, truncate=False)

    # =========================
    # 9. Guardar resultados
    # =========================
    top10_categories.coalesce(1).write.mode("overwrite").option("header", True).csv(
        "/output/top10_categorias"
    )

    # Guardar también detalle de eventos virales
    viral_with_category.coalesce(1).write.mode("overwrite").option("header", True).csv(
        "/output/eventos_virales"
    )

    print("Resultados guardados en:")
    print(" - /output/top10_categorias")
    print(" - /output/eventos_virales")
    print("=== FIN PIPELINE PRODUCTOS VIRALES ===")

    spark.stop()


if __name__ == "__main__":
    main()