def build_product_embeddings(df_products):
    """
    Tạo dict embedding từ dataframe sản phẩm.
    Input: df_products phải có 'product_id' và 'embeddings_df' (hoặc tên cột bạn đang dùng)
    Output: dict: {product_id: embedding_vector}
    """
    # Sửa lại tên cột bên phải cho đúng với DataFrame
    return {row['product_id']: row['embeddings_df'] for _, row in df_products.iterrows()}