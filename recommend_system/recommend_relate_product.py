import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from recommend_system.str_to_np_array import str_to_np_array
from pymongo import MongoClient
import pandas as pd


def recommend_related_products(product_id, df_products, top_n=5):
    """
    Đề xuất sản phẩm liên quan dựa trên embedding sản phẩm.
    """
    # Lấy embedding của sản phẩm gốc
    base_emb = df_products.loc[df_products["product_id"] == product_id, "embeddings_df"].values
    if len(base_emb) == 0:
        return None
    base_emb = base_emb[0].reshape(1, -1)

    # Lấy embedding tất cả sản phẩm khác
    df_other = df_products[df_products["product_id"] != product_id]
    product_embs = np.stack(df_other["embeddings_df"].values)

    # Tính cosine similarity
    similarities = cosine_similarity(base_emb, product_embs)[0]

    # Lấy top N sản phẩm liên quan nhất
    top_indices = np.argsort(similarities)[::-1][:top_n]
    recommended_df = df_other.iloc[top_indices]

    return recommended_df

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
#     df_products["embeddings_df"] = df_products["embeddings_df"].apply(str_to_np_array)
#     # Ví dụ:
#     product_id = df_products["product_id"].iloc[0]
#     print(f"Related products for product_id {product_id}:")
#     recommended_df = recommend_related_products(product_id, df_products, top_n=5)
#     if recommended_df is not None:
#         print(recommended_df[["product_id", "product_name", "category"]])
#     else:
#         print("No related products found.")