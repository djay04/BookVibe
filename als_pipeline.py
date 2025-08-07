from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql.functions import col, explode, count as count_

# Start Spark Session
spark = SparkSession.builder.appName("BookVibe").getOrCreate()

# Load Ratings Data
# Context - header means to use first row in csv file as df's column names. 
# Context - inferSchema means to determine the data types of each column (through inference)
ratings_df = spark.read.csv("ratings.csv",header=True,inferSchema=True)
books_df = spark.read.csv("books.csv",header=True,inferSchema=True)

#ratings_df.show()
#books_df.show()

# Users with at least 5 ratings
user_counts = ratings_df.groupBy("user_id").count()
active_users = user_counts.filter("count >= 5").select("user_id")

# Books with at least 5 ratings
book_counts = ratings_df.groupBy("book_id").count()
popular_books = book_counts.filter("count >= 5").select("book_id")

# Join to filter
ratings_df_filtered = ratings_df \
    .join(active_users, on="user_id", how="inner") \
    .join(popular_books, on="book_id", how="inner")


# Drop NaNs during training/evaluation
ratings_df_filtered = ratings_df_filtered.dropna()

# Splitting dataframes into train/test split - (0.8,0.2)
# Context - seed is a number that sets starting point for random operations - like shuffling or splitting data
(training, test) = ratings_df_filtered.randomSplit([0.8,0.2], seed=42)


# Create als model with the following parameters
als = ALS (
    userCol="user_id", # column that contains user IDs
    itemCol="book_id", # column that contains book IDs
    ratingCol="rating", # column that contains rating values
    rank=50, # Number of latent factors (Higher -> more expressive model, but slower)
    maxIter=20, # Max Number of iterations
    regParam=0.1, # Regularization to avoid overfitting
    coldStartStrategy="drop" # Prevent NaNs in predictions for users/books not seen in training
)

# Fit model with training data set
model = als.fit(training)

# Predict on the test set
predictions = model.transform(test)
#predictions.show()

evaluator = RegressionEvaluator (
    metricName="rmse",
    labelCol="rating",
    predictionCol="prediction"
)

rmse = evaluator.evaluate(predictions)
print (f"Root-mean-square-error = {rmse}")

# Generate top 10 recommendations for each user
#user_recs = model.recommendForAllUsers(10)
#user_recs.show(truncate=False)

# Explode libary in pyspark.sql.functions just allows the dataframe's output to look a lot more prettier
#exploded_recs = user_recs.selectExpr("user_id", "explode(recommendations) as rec") \
 #                        .select("user_id", "rec.book_id", "rec.rating")

#exploded_recs.show()



'''
Step: Evaluate with Precision@k
Context - RMSE measures prediction error, but doesn't specify how relevant top recommended books are
Precision@k evaluates how many of the recommendations are actually liked by the user

Simplified Idea:
1) Recommend books
2) Compare those books with books the user actually rated highly
3) Compute precision
'''

# Define relevant ratings (greater than or equal to 4.0)
relevant_ratings = test.filter(test["rating"] >= 4.0)

# Active test users
active_test_users = relevant_ratings.groupBy("user_id") \
                                        .agg(count_("book_id").alias("num_relevant")).filter("num_relevant >= 5")

# Generate top k Recommendations
k = 10
user_recs = model.recommendForAllUsers(k)

# Explode recommendations

# \ backslash splits one long line of code across multiple lines in python for readibility
recs_exploded = user_recs.select("user_id", explode("recommendations").alias("rec")) \
                        .select("user_id", col("rec.book_id").alias("book_id"))


# Create (user_id, book_id) pairs from relevant test data
relevant_pairs = relevant_ratings.select("user_id", "book_id")

relevant_pairs = relevant_pairs.join(active_test_users,"user_id")


# Inner join to find correct recommendations
true_positives = recs_exploded.join(relevant_pairs,["user_id","book_id"])

# Count precision@k
precision_df = true_positives.groupBy("user_id").count().withColumnRenamed("count","num_relevant_recs")
precision_df = precision_df.withColumn("precision_at_k", precision_df["num_relevant_recs"] / k)

avg_precision = precision_df.agg({"precision_at_k": "avg"}).collect()[0][0]
print(f"Average Precision@{k}: {avg_precision}")


final_recs = user_recs.select("user_id", explode("recommendations").alias("rec")) \
                        .select("user_id",col("rec.book_id").alias("book_id"), col("rec.rating"))


final_recs.toPandas().to_csv("user_recommendations.csv",index=False)


# Ensures spark cleans up resources properly
spark.stop()