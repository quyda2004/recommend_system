import numpy as np
import pandas as pd


from feature_engineer.embedding import build_product_embeddings
from feature_engineer.get_embedding_phobert import get_phobert_embedding
from feature_engineer.category import onehot_category
def get_user_vector(user_id, df_user_behaviors, product_embeddings, df_products, action_weights=None):
    """
    Tính vector hành vi của user dựa trên interaction_score và embedding sản phẩm.
    Đồng thời tổng hợp các category mà user đã tương tác.
    Returns: dict với keys: "user_vector", "category"
    """
    if action_weights is None:
        action_weights = {"view": 1, "add_to_cart": 2, "purchase": 3, "rating": 2}

    # Lọc hành vi của user
    df_user = df_user_behaviors[df_user_behaviors["user_id"] == user_id]
    if df_user.empty:
        return {"user_vector": None, "category": []}

    numerator = None
    denominator = 0
    categories = []

    for _, row in df_user.iterrows():
        pid = row["product_id"]
        action = row["action"]

        if pid not in product_embeddings:
            continue  # skip nếu chưa có embedding

        # Tính interaction_score
        action_weight = action_weights.get(action, 1)
        weighted_score = df_products.loc[df_products["product_id"] == pid, "weighted_score"].values[0]
        interaction_score = action_weight * weighted_score

        # Lấy embedding
        embedding = product_embeddings[pid]
        if numerator is None:
            numerator = interaction_score * embedding
        else:
            numerator += interaction_score * embedding

        denominator += interaction_score

        # Lấy category
        categories += df_products.loc[df_products["product_id"] == pid, "category_list"].values.tolist()

    if denominator == 0:
        return {"user_vector": None, "category": []}

    # Loại bỏ trùng lặp category
    categories = list(set([cat for sublist in categories for cat in (sublist if isinstance(sublist, list) else [sublist])]))

    return {"user_vector": numerator / denominator, "category": categories}

if __name__ == "__main__":
    from feature_engineer.price_count_purchease import add_weighted_score
    df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")
    df_user_behavior = pd.read_csv("E:/he_thong_de_xuat/data/df_user_behavior.csv")
    print("Dữ liệu sản phẩm ban đầu:")
    print(df_products)
    print(df_user_behavior)


    # Thêm cột weighted_score vào df_products
    df_products = add_weighted_score(df_products)
    df_products['text'] = df_products['product_name'] + ' ' + df_products['product_description']
    df_products['embeddings_df'] = [get_phobert_embedding(text) for text in df_products['text']]
    df_products = onehot_category(df_products, category_col='category', sep=',')
    # Tạo dict embedding từ df_products
    product_embeddings = build_product_embeddings(df_products)

    # Tạo profile cho từng user
    user_profiles = []
    for user_id in df_user_behavior['user_id'].unique():
        result = get_user_vector(
            user_id=user_id,
            df_user_behaviors=df_user_behavior,
            product_embeddings=product_embeddings,
            df_products=df_products,
            action_weights={"view": 1, "add_to_cart": 2, "purchase": 3, "rating": 2}
        )
        user_profiles.append({
            "user_id": user_id,
            "user_vector": result["user_vector"],
            "category": result["category"]
        })

    df_user_profiles = pd.DataFrame(user_profiles)
    print(df_user_profiles['category'].head())
    print(df_user_profiles['user_vector'].head())
    print(df_user_profiles)
    df_user_profiles.to_csv("df_user_profiles.csv", index=False)