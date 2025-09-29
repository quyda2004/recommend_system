from pymongo import MongoClient
import pandas as pd
from datetime import datetime

def get_mongo_db():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['my_database_recommender']
    return db

def get_products():
    db = get_mongo_db()
    product_cursor = db.products.find()
    df_products = pd.DataFrame(list(product_cursor))
    return df_products

def get_last_history(user_id, limit=6):
    db = get_mongo_db()
    cursor = db.chatbot_history.find({'user_id': user_id}).sort('timestamp', -1).limit(limit)
    history = list(cursor)
    history.reverse()
    return history

def save_message(user_id, user_message, bot_message):
    db = get_mongo_db()
    db.chatbot_history.insert_one({
        'user_id': user_id,
        'user_message': user_message,
        'bot_message': bot_message,
        'timestamp': datetime.utcnow()
    })