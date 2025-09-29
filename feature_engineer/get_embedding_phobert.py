import pandas as pd
from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np


tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
model = AutoModel.from_pretrained("vinai/phobert-base")

def get_phobert_embedding(text):
    # Nếu cần tách từ thì mở dòng này:
    # text = tokenize(text)
    input_ids = tokenizer.encode(text, return_tensors='pt')
    with torch.no_grad():
        outputs = model(input_ids)
        # Lấy embedding của [CLS] token
        embedding = outputs.last_hidden_state[:, 0, :]
        return embedding.squeeze().numpy()


# if __name__ == "__main__":
#     df_products = pd.read_csv("E:/he_thong_de_xuat/data/data_products.csv")
#     df_products['text'] = df_products['product_name'] + ' ' + df_products['product_description']
#     df_products['embeddings_df'] = [get_phobert_embedding(text) for text in df_products['text']]
#     print(df_products['embeddings_df'])
#     print(df_products['product_name'])