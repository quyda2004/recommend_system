import pandas as pd
from pymongo import MongoClient

# Kết nối tới MongoDB (mặc định local)
client = MongoClient('mongodb://localhost:27017/')
db = client['my_database_recommender']  # Tên database

# Đọc file CSV
df_products = pd.read_csv('E:/he_thong_de_xuat/data/data_products_processed.csv')
df_user_profile = pd.read_csv('E:/he_thong_de_xuat/data/df_user_profiles.csv')

# Đưa dataframe về dạng dict
data_products = df_products.to_dict(orient='records')
data_user_profile = df_user_profile.to_dict(orient='records')

# Lưu vào các collection
db.products.insert_many(data_products)
db.user_profiles.insert_many(data_user_profile)

print("Đã lưu dữ liệu vào MongoDB thành công.")