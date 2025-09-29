import pandas as pd
from pymongo import MongoClient

from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np

# Kết nối tới MongoDB (local)
client = MongoClient('mongodb://localhost:27017/')
db = client['my_database_recommender']

# Đọc toàn bộ dữ liệu từ collection products
df = pd.DataFrame(list(db.products.find()))

# Khởi tạo PhoBERT
tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
model = AutoModel.from_pretrained("vinai/phobert-base")

def get_phobert_embedding(text):
    input_ids = tokenizer.encode(str(text), return_tensors='pt', truncation=True, max_length=256)
    with torch.no_grad():
        outputs = model(input_ids)
        # Lấy embedding của [CLS] token
        embedding = outputs.last_hidden_state[:, 0, :]
        return embedding.squeeze().numpy()

# Hàm chuyển về string an toàn
def safe_str(x):
    return str(x) if pd.notnull(x) else ""

# Tạo trường tổng hợp sumary_text (nếu chưa có)
df['sumary_text'] = (
    df['product_name'].apply(safe_str) + ' ' +
    df['category'].apply(safe_str) + ' ' +
    df['brand'].apply(safe_str) + ' ' +
    df['product_description'].apply(safe_str) + ' ' +
    df['price'].apply(safe_str) + ' ' +
    df['rating_value'].apply(safe_str) + ' ' +
    df['count_purchase'].apply(safe_str)
)

# Tạo embedding cho sumary_text
print("Đang tạo embedding với PhoBERT, sẽ hơi lâu nếu dữ liệu lớn...")
df['embedding_sumary'] = [get_phobert_embedding(text) for text in df['sumary_text']]

print("Đang lưu embedding xuống database MongoDB...")

# Cập nhật lại từng document trong collection
for i, row in df.iterrows():
    # convert numpy array to list then to string for MongoDB-friendly
    emb_list = row["embedding_sumary"].tolist() if isinstance(row["embedding_sumary"], np.ndarray) else []
    db.products.update_one(
        {"_id": row["_id"]},
        {"$set": {
            "embedding_sumary": str(emb_list),
            "sumary_text": row["sumary_text"]
        }}
    )

print("Đã cập nhật embedding_sumary và sumary_text cho toàn bộ sản phẩm trong MongoDB.")