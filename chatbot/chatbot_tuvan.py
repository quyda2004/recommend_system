import google.generativeai as genai
from pymongo import MongoClient
import pandas as pd
from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np
import json
from datetime import datetime

genai.configure(api_key="your_api")
gemini_model = genai.GenerativeModel("models/gemini-2.5-flash-preview-09-2025")

tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
model = AutoModel.from_pretrained("vinai/phobert-base")

keywords = [
    "tìm", "kiếm", "mua", "sản phẩm", "đặt", "chọn", "order", "mua hàng",
    "tìm kiếm", "lấy", "cần mua", "muốn mua", "bán", "shop", "mặt hàng",
    "sản phẩm nào", "giá", "giá bán", "đặt hàng", "thanh toán", "giỏ hàng"
]

def get_data_from_mongodb():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['my_database_recommender']
    product_cursor = db.products.find()
    df_products = pd.DataFrame(list(product_cursor))
    return df_products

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

def get_last_history_from_db(user_id, limit=6):
    client = MongoClient('mongodb://localhost:27017/')
    db = client['my_database_recommender']
    # Sử dụng collection chatbot_history
    cursor = db.chatbot_history.find({'user_id': user_id}).sort('timestamp', -1).limit(limit)
    history = list(cursor)
    history.reverse()
    return history

def save_message_to_db(user_id, user_message, bot_message):
    client = MongoClient('mongodb://localhost:27017/')
    db = client['my_database_recommender']
    # Sử dụng collection chatbot_history
    db.chatbot_history.insert_one({
        'user_id': user_id,
        'user_message': user_message,
        'bot_message': bot_message,
        'timestamp': datetime.utcnow()
    })

def build_dialogue_prompt(history, user_question, top_products=None):
    dialogue = ""
    for turn in history:
        dialogue += f"Khách: {turn['user_message']}\n"
        dialogue += f"Nhân viên: {turn['bot_message']}\n"
    dialogue += f"Khách: {user_question}\n"
    if top_products is not None:
        product_info = "\n".join([
            f"- Tên: {row.get('name', 'Không rõ')}\n  Mô tả: {row.get('description', 'Không rõ')}\n  Giá: {row.get('price', 'Không rõ')}"
            for _, row in top_products.iterrows()
        ])
        context = f"\nDưới đây là thông tin các sản phẩm liên quan mà hệ thống truy xuất được từ cơ sở dữ liệu:\n{product_info}\n"
    else:
        context = ""
    prompt = f"""
Bạn là nhân viên tư vấn sản phẩm chuyên nghiệp, thân thiện và nhiệt tình.
{context}
Lịch sử hội thoại:
{dialogue}
Hãy trả lời khách một cách ngắn gọn, dễ hiểu, lịch sự và hữu ích. Chỉ tập trung vào mong muốn của khách hàng và thông tin liên quan.
Nhân viên:
"""
    return prompt

def advice_chat(query, user_id):
    history = get_last_history_from_db(user_id, limit=6)
    if any(kw in query.lower() for kw in keywords):
        df_products = get_data_from_mongodb()
        df_products = df_products[df_products["embedding_sumary"].notnull()]
        top_products = find_top_k_products(query, df_products, k=3)
        prompt = build_dialogue_prompt(history, query, top_products)
        response = gemini_model.generate_content(prompt)
        bot_message = response.text
    else:
        prompt = build_dialogue_prompt(history, query)
        response = gemini_model.generate_content(prompt)
        bot_message = response.text
    save_message_to_db(user_id, query, bot_message)
    return bot_message

if __name__ == "__main__":
    user_id = input("Nhập user_id: ")
    while True:
        query = input("Bạn hỏi gì? ")
        if query.lower() in ["quit", "exit"]:
            break
        reply = advice_chat(query, user_id)
        print("Bot:", reply)