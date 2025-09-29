import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer




def onehot_category(df, category_col='category', sep=','):
    """
    One-hot encoding cho cột category (chấp nhận nhiều category/phần tử mỗi dòng).
    Args:
        df: DataFrame đầu vào
        category_col: tên cột chứa category
        sep: ký tự phân tách giữa các category (mặc định là ',')
    Returns:
        DataFrame đã thêm các cột one-hot category
    """
    # Bước 1: Tách category thành danh sách
    df = df.copy()
    df['category_list'] = df[category_col].apply(lambda x: [i.strip() for i in str(x).split(sep)])

    # Bước 2: One-hot encoding
    mlb = MultiLabelBinarizer()
    onehot_category = mlb.fit_transform(df['category_list'])
    onehot_df = pd.DataFrame(onehot_category, columns=mlb.classes_, index=df.index)

    # Ghép lại với DataFrame gốc
    df = pd.concat([df, onehot_df], axis=1)
    return df

if __name__ == "__main__":
    df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")
    print("Dữ liệu sản phẩm ban đầu:")
    print(df_products.head())
    # Ví dụ sử dụng
    df_products = onehot_category(df_products, category_col='category', sep=',')
    print(df_products.head())