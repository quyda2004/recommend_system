from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from pymongo import MongoClient
import pandas as pd
import pandas as pd
from recommend_system.str_to_np_array import str_to_np_array

def recommend_related_products(product_id, df_products, top_n=5):
    base_emb = df_products.loc[df_products["product_id"] == product_id, "embeddings_df"].values
    if len(base_emb) == 0:
        return []
    base_emb = base_emb[0].reshape(1, -1)
    df_other = df_products[df_products["product_id"] != product_id]
    product_embs = np.stack(df_other["embeddings_df"].values)
    similarities = cosine_similarity(base_emb, product_embs)[0]
    top_indices = np.argsort(similarities)[::-1][:top_n]
    return df_other.iloc[top_indices]["product_id"].tolist()

def recommend_for_user(user_vector, df_products, exclude_ids=[], top_n=5):
    df_recommend = df_products[~df_products["product_id"].isin(exclude_ids)]
    product_embs = np.stack(df_recommend["embeddings_df"].values)
    similarities = cosine_similarity([user_vector], product_embs)[0]
    top_indices = np.argsort(similarities)[::-1][:top_n]
    return df_recommend.iloc[top_indices]["product_id"].tolist()

def recommend_mix_for_user(user_id, df_user_behaviors, df_products, user_profiles, top_n=5, top_n_related=3):
    # Sản phẩm user đã tương tác
    interacted_ids = df_user_behaviors[df_user_behaviors["user_id"] == user_id]["product_id"].unique().tolist()

    # User vector
    user_vec = user_profiles[user_profiles["user_id"] == user_id]["user_vector"].values[0]

    # 1. Đề xuất theo user vector
    user_based = recommend_for_user(user_vec, df_products, exclude_ids=interacted_ids, top_n=top_n)

    # 2. Đề xuất theo sản phẩm liên quan
    item_based = []
    for pid in interacted_ids:
        item_based += recommend_related_products(pid, df_products, top_n=top_n_related)
    # Loại bỏ sản phẩm đã tương tác và trùng lặp
    item_based = list(set(item_based) - set(interacted_ids))

    # 3. Kết hợp (ưu tiên sản phẩm xuất hiện ở cả hai)
    mix = list(set(user_based) | set(item_based))
    # Giữ thứ tự ưu tiên theo độ tương đồng user-based trước, sau đó nối thêm item-based còn lại
    final_ids = [pid for pid in user_based if pid in mix]
    final_ids += [pid for pid in item_based if pid not in final_ids]
    # Lấy tối đa top_n sản phẩm
    final_ids = final_ids[:top_n]

    return df_products[df_products["product_id"].isin(final_ids)][["product_id", "product_name", "category"]]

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
#     df_products["embeddings_df"] = df_products["embeddings_df"].apply(str_to_np_array)
#
#     df_user_profiles["user_vector"] = df_user_profiles["user_vector"].apply(str_to_np_array)
#     #Lấy user đầu tiên ra
#     user_id = df_user_profiles["user_id"].iloc[0]
#     df_user_behavior = pd.read_csv("E:/he_thong_de_xuat/data/df_user_behavior.csv")
#     recommended_df = recommend_mix_for_user(
#         user_id=user_id,
#         df_user_behaviors=df_user_behavior,
#         df_products=df_products,
#         user_profiles=df_user_profiles,
#         top_n=5,
#         top_n_related=3
#     )
#     print(recommended_df)