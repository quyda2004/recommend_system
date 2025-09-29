import pandas as pd
from feature_engineer.get_embedding_phobert import get_phobert_embedding
from feature_engineer.category import onehot_category
from feature_engineer.price_count_purchease import add_weighted_score
from feature_engineer.price import process_price_column
if __name__ == "__main__":
    df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")

    print("Dữ liệu sản phẩm ban đầu:")

    df_products['text'] = df_products['product_name'] + ' ' + df_products['product_description']

    df_products['embeddings_df'] = [get_phobert_embedding(text) for text in df_products['text']]

    df_products = onehot_category(df_products, category_col='category', sep=',')
    #xuwr lý cột rating v đếm số lượng mua
    df_products = add_weighted_score(df_products)

    df_products = process_price_column(df_products, price_col='price')
    print(df_products.head())
    print("\nKiểu dữ liệu của các cột:")
    print(df_products.dtypes)

    df_products.to_csv("data_products_processed.csv", index=False)





