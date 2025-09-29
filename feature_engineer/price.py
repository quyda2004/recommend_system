import pandas as pd
from sklearn.preprocessing import MinMaxScaler

def process_price_column(df, price_col="price"):
    """
    Xử lý cột price:
    - Chuẩn hóa (normalize) thành [0, 1]
    - Phân khúc (bucketize) thành các mức giá

    Params:
        df (pd.DataFrame): DataFrame chứa cột price
        price_col (str): tên cột giá cần xử lý

    Return:
        df (pd.DataFrame): DataFrame đã thêm cột 'price_norm' và 'price_segment'
    """
    df = df.copy()

    # 1. Normalize
    scaler = MinMaxScaler()
    df['price_norm'] = scaler.fit_transform(df[[price_col]])

    # 2. Phân khúc (tùy chỉnh bin theo bài toán)
    bins = [0, 100000, 500000, 2000000, float('inf')]
    labels = ['very_low', 'low', 'medium', 'high']
    df['price_segment'] = pd.cut(df[price_col], bins=bins, labels=labels)

    return df



# if __name__ == "__main__":
#     df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")
#
#     print("Dữ liệu sản phẩm ban đầu:")
#     print(df_products.head())
#
#     df_products = process_price_column(df_products, price_col="price")
#     print("\nDữ liệu sản phẩm sau khi xử lý cột price:")
#     print(df_products.head())