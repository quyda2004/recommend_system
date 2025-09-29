from pymongo import MongoClient
import pandas as pd

# Kết nối tới MongoDB (local)
client = MongoClient('mongodb://localhost:27017/')
db = client['my_database_recommender']

# Đọc toàn bộ dữ liệu từ collection products
product_cursor = db.products.find()
df_products = pd.DataFrame(list(product_cursor))

# Đọc toàn bộ dữ liệu từ collection user_profiles
user_cursor = db.user_profiles.find()
df_user_profile = pd.DataFrame(list(user_cursor))

# Hiển thị thử
print(df_products['link_images'][1])
print(df_user_profile.head())