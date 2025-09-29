import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from recommend_system.str_to_np_array import str_to_np_array
from pymongo import MongoClient
import pandas as pd
# def str_to_np_array(s):
#     s = str(s).strip()
#     if s.startswith("[") and s.endswith("]"):
#         s = s[1:-1]
#     # Tách theo dấu phẩy nếu có, nếu không tách theo khoảng trắng
#     if "," in s:
#         arr = np.array([float(x) for x in s.split(",") if x.strip() != ""])
#     else:
#         arr = np.array([float(x) for x in s.split() if x.strip() != ""])
#     return arr

def recommend_for_user(user_vector, df_products, top_n=5):
    product_embs = np.stack(df_products["embeddings_df"].values)
    similarities = cosine_similarity([user_vector], product_embs)[0]
    top_indices = np.argsort(similarities)[::-1][:top_n]
    recommended_products = df_products.iloc[top_indices]
    return recommended_products

# if __name__ == "__main__":
#
#
#     # Kết nối tới MongoDB (local)
#     client = MongoClient('mongodb://localhost:27017/')
#     db = client['my_database_recommender']
#
#     # Đọc toàn bộ dữ liệu từ collection products
#     product_cursor = db.products.find()
#     df_products = pd.DataFrame(list(product_cursor))
#
#     # Đọc toàn bộ dữ liệu từ collection user_profiles
#     user_cursor = db.user_profiles.find()
#     df_user_profiles = pd.DataFrame(list(user_cursor))
#     # Chuyển các vector từ chuỗi về numpy array
#     df_user_profiles["user_vector"] = df_user_profiles["user_vector"].apply(str_to_np_array)
#     df_products["embeddings_df"] = df_products["embeddings_df"].apply(str_to_np_array)
#
#     # Ví dụ:
#     user_id = df_user_profiles["user_id"].iloc[0]
#     print(f"Recommendations for user_id {user_id}:")
#     user_vector = df_user_profiles[df_user_profiles["user_id"] == user_id]["user_vector"].values[0]
#     recommended_df = recommend_for_user(user_vector, df_products, top_n=5)
#     print(recommended_df[["product_id", "product_name", "category"]])