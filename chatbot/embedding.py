import numpy as np
import json
import torch
from chatbot.config import tokenizer, model

def sentence_embedding(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=128)
    with torch.no_grad():
        outputs = model(**inputs)
    emb = outputs.last_hidden_state.mean(dim=1).squeeze().cpu().numpy()
    return emb

def fix_embedding_shape(emb):
    if isinstance(emb, str):
        emb = json.loads(emb)
    arr = np.array(emb, dtype=np.float32)
    arr = arr.squeeze()
    if arr.ndim == 2 and arr.shape[0] == 1:
        arr = arr[0]
    if arr.shape != (768,):
        print(f"Embedding shape lỗi: {arr.shape}. Giá trị: {arr[:10]}")
        raise ValueError("Embedding phải có shape (768,)")
    return arr

def find_top_k_products(query, df_products, k=3):
    query_emb = sentence_embedding(query)
    embeddings_list = []
    for idx, emb in enumerate(df_products["embedding_sumary"]):
        try:
            arr = fix_embedding_shape(emb)
            embeddings_list.append(arr)
        except Exception as e:
            print(f"Lỗi ở sản phẩm số {idx}: {e}")
    prod_embs = np.vstack(embeddings_list)
    scores = np.dot(prod_embs, query_emb) / (np.linalg.norm(prod_embs, axis=1)*np.linalg.norm(query_emb)+1e-8)
    top_idx = np.argsort(scores)[::-1][:k]
    return df_products.iloc[top_idx]