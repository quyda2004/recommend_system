import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from recommend_system.str_to_np_array import str_to_np_array
import pandas as pd
from pymongo import MongoClient
import pandas as pd
def recommend_smart(
    user_id,
    df_user_behaviors,
    df_products,
    product_embeddings,
    user_profiles,
    top_n=5
):
    # Lấy các sản phẩm user đã xem/mua
    interacted_ids = df_user_behaviors[df_user_behaviors["user_id"] == user_id]["product_id"].unique().tolist()
    if not interacted_ids:
        return df_products.sample(top_n)  # Nếu user chưa có hành vi, trả về ngẫu nhiên

    # Lấy thói quen chi tiêu: phân khúc giá phổ biến nhất user đã mua/xem
    segments = df_products[df_products["product_id"].isin(interacted_ids)]["price_segment"].values
    if len(segments) == 0:
        user_segment = None
    else:
        user_segment = pd.Series(segments).mode()[0]  # phân khúc user hay mua

    # Lấy các category user hay tương tác
    cats = df_products[df_products["product_id"].isin(interacted_ids)]["category_list"].sum()
    user_categories = list(set(cats))

    # Lấy embedding các sản phẩm user đã xem/mua
    user_vec = user_profiles[user_profiles["user_id"] == user_id]["user_vector"].values[0]

    # Lọc sản phẩm chưa tương tác, cùng category, cùng phân khúc giá, weighted_score lớn hơn trung bình
    df_candidate = df_products[
        (~df_products["product_id"].isin(interacted_ids)) &
        (df_products["price_segment"] == user_segment) &
        (df_products["weighted_score"] >= df_products["weighted_score"].mean()) &
        (df_products["category_list"].apply(lambda x: bool(set(x) & set(user_categories)))
        )
    ]

    # Nếu candidate ít quá, nới điều kiện (chỉ cùng category & chưa tương tác)
    if len(df_candidate) < top_n:
        df_candidate = df_products[
            (~df_products["product_id"].isin(interacted_ids)) &
            (df_products["category_list"].apply(lambda x: bool(set(x) & set(user_categories)))
            )
        ]

    # Tính similarity với user_vector
    if len(df_candidate) == 0:
        return df_products.sample(top_n)  # fallback nếu không còn candidate
    product_embs = np.stack(df_candidate["embeddings_df"].values)
    similarities = cosine_similarity([user_vec], product_embs)[0]
    top_indices = np.argsort(similarities)[::-1][:top_n]
    recommended_df = df_candidate.iloc[top_indices]

    # Thêm thông tin so sánh giá trong category
    def compare_price(row):
        cat = row["category_list"]
        price = row["price"]
        cat_prices = df_products[
            df_products["category_list"].apply(lambda x: bool(set(x) & set(cat)))
        ]["price"]
        if price < cat_prices.mean():
            return "Thấp hơn trung bình"
        elif price > cat_prices.mean():
            return "Cao hơn trung bình"
        else:
            return "Trung bình"

    recommended_df = df_candidate.iloc[top_indices].copy()  # Thêm .copy()
    recommended_df["price_compare_in_category"] = recommended_df.apply(compare_price, axis=1)
    return recommended_df[["product_id", "product_name", "category", "price", "price_segment", "weighted_score", "price_compare_in_category"]]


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
#
#     df_products["embeddings_df"] = df_products["embeddings_df"].apply(str_to_np_array)
#     df_user_profiles["user_vector"] = df_user_profiles["user_vector"].apply(str_to_np_array)
#     df_user_behavior = pd.read_csv("E:/he_thong_de_xuat/data/df_user_behavior.csv")
#     user_id = df_user_profiles["user_id"].iloc[0]
#
#     # Gọi hàm recommend_smart với đúng tên biến
#     recommend_df = recommend_smart(
#         user_id=user_id,
#         df_user_behaviors=df_user_behavior,      # Sửa lại tên biến cho đúng
#         df_products=df_products,
#         product_embeddings=df_products["embeddings_df"],
#         user_profiles=df_user_profiles,          # Sửa lại tên biến cho đúng
#         top_n=5
#     )
#     print(recommend_df)