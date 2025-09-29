import numpy as np
import pandas as pd




def add_weighted_score(df_products):
    """
    Thêm cột 'weighted_score' vào DataFrame dựa trên công thức Weighted Rating.
    C: trung bình rating toàn hệ.
    m: trung vị số lượt mua.
    """
    # Tính trung bình rating toàn hệ
    C = df_products["rating_value"].mean()
    # Tính trung vị số lượt mua
    m = df_products["count_purchase"].median()

    # Hàm tính weighted rating cho một dòng
    def weighted_rating(row):
        v = row["count_purchase"]
        R = row["rating_value"]
        return (v / (v + m) * R) + (m / (v + m) * C)

    # Áp dụng hàm cho toàn bộ DataFrame
    df_products["weighted_score"] = df_products.apply(weighted_rating, axis=1)
    return df_products

# Ví dụ sử dụng
# if __name__ == "__main__":
#     df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")
#     print("Dữ liệu sản phẩm ban đầu:")
#     print(df_products['link_images'][1])
#     df_products = add_weighted_score(df_products)
#     print("\nDữ liệu sản phẩm sau khi thêm cột weighted_score:")
#     print(df_products.head())