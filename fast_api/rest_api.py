from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import pandas as pd
import numpy as np
from recommend_system.recommend_for_user import recommend_for_user
from recommend_system.str_to_np_array import str_to_np_array
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoTokenizer, AutoModel
import torch
from pymongo import MongoClient
import re
from bson import ObjectId

app = Flask(__name__, template_folder='templates')
app.secret_key = 'your_super_secret_key'

tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
model = AutoModel.from_pretrained("vinai/phobert-base")

def encode_query(query):
    input_ids = torch.tensor([tokenizer.encode(query, add_special_tokens=True)])
    with torch.no_grad():
        features = model(input_ids)
    embedding = features[0][0][0].numpy()
    return embedding

# Sửa hàm này để đọc embedding đúng kiểu chuỗi '[2.36e-1 4.91e-2 ...]'
def str_to_np_array(s):
    if pd.isna(s) or s is None:
        return np.array([])
    if isinstance(s, list):
        return np.array(s)
    s = s.strip("[] \n")
    # Nếu có dấu phẩy thì thay bằng dấu cách
    s = s.replace(",", " ")
    arr = np.fromstring(s, sep=' ')
    return arr

def convert_objectid(doc):
    if isinstance(doc, dict):
        return {k: (str(v) if isinstance(v, ObjectId) else v) for k, v in doc.items()}
    if isinstance(doc, list):
        return [convert_objectid(d) for d in doc]
    return doc

client = MongoClient('mongodb://localhost:27017/')
db = client['my_database_recommender']

product_cursor = db.products.find()
df_products = pd.DataFrame(list(product_cursor))

if "embeddings_df" in df_products.columns:
    df_products["embeddings_df"] = df_products["embeddings_df"].apply(str_to_np_array)
elif "embeddings" in df_products.columns:
    df_products["embeddings_df"] = df_products["embeddings"].apply(str_to_np_array)
else:
    raise ValueError("Không tìm thấy cột embedding trong dữ liệu sản phẩm!")

user_cursor = db.user_profiles.find()
df_user_profiles = pd.DataFrame(list(user_cursor))
if "user_vector" in df_user_profiles.columns:
    df_user_profiles["user_vector"] = df_user_profiles["user_vector"].apply(str_to_np_array)
elif "user_vector_db" in df_user_profiles.columns:
    df_user_profiles["user_vector"] = df_user_profiles["user_vector_db"].apply(str_to_np_array)
else:
    raise ValueError("Không tìm thấy cột user_vector trong dữ liệu user_profiles!")

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/do_login', methods=['POST'])
def do_login():
    user_id = request.form.get('user_id', '').strip()
    if user_id in df_user_profiles['user_id'].values:
        session['user_id'] = user_id
        return redirect(url_for('recommend_search_page'))
    else:
        return render_template('login.html', error="User ID không tồn tại!")

@app.route('/recommend_search_page')
def recommend_search_page():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))
    return render_template('recommend_search.html', user_id=user_id)

@app.route('/recommend_search', methods=['GET'])
def recommend_search():
    user_id = request.args.get('user_id', '').strip()
    query = request.args.get('query', '').strip()
    top_n = int(request.args.get('top_n', 5))

    print("Tìm kiếm với user:", user_id, "query:", query)
    if query:
        query_vec = encode_query(query)
        df_products_filtered = df_products[df_products["embeddings_df"].apply(lambda x: isinstance(x, np.ndarray) and x.size > 0)]
        print("Sản phẩm hợp lệ:", len(df_products_filtered))
        if len(df_products_filtered) == 0 or query_vec.size == 0:
            print("Không có sản phẩm hoặc query_vec rỗng")
            return jsonify([])
        product_embs = np.stack(df_products_filtered["embeddings_df"].values)
        print("product_embs shape:", product_embs.shape)
        similarities = cosine_similarity([query_vec], product_embs)[0]
        top_indices = np.argsort(similarities)[::-1][:top_n]
        recommended_df = df_products_filtered.iloc[top_indices]
    else:
        user_row = df_user_profiles[df_user_profiles["user_id"] == user_id]
        print("User row:", user_row)
        if user_row.empty:
            print("Không có user này")
            return jsonify([])
        user_vector = user_row.iloc[0]["user_vector"]
        print("User vector shape:", user_vector.shape)
        recommended_df = recommend_for_user(user_vector, df_products, top_n)

    print("Kết quả trả về:", len(recommended_df))
    for col in ["embeddings_df"]:
        if col in recommended_df.columns:
            recommended_df = recommended_df.drop(columns=[col], errors="ignore")
    recommended_df = recommended_df.where(pd.notnull(recommended_df), None)
    products_json = recommended_df.to_dict(orient="records")
    products_json = convert_objectid(products_json)
    return jsonify(products_json)

@app.route('/top_products')
def top_products():
    df_sorted = df_products.copy()
    if "rate" in df_sorted.columns and "count_purchase" in df_sorted.columns:
        df_sorted = df_sorted.sort_values(by=["rate", "count_purchase"], ascending=[False, False])
    elif "rate" in df_sorted.columns:
        df_sorted = df_sorted.sort_values(by="rate", ascending=False)
    elif "count_purchase" in df_sorted.columns:
        df_sorted = df_sorted.sort_values(by="count_purchase", ascending=False)
    top_df = df_sorted.head(10)
    for col in ["embeddings_df"]:
        if col in top_df.columns:
            top_df = top_df.drop(columns=[col], errors="ignore")
    top_df = top_df.where(pd.notnull(top_df), None)
    products_json = top_df.to_dict(orient="records")
    products_json = convert_objectid(products_json)
    return jsonify(products_json)

@app.route('/product/<product_id>')
def product_detail(product_id):
    try:
        obj_id = ObjectId(product_id)
    except:
        return render_template('404.html'), 404
    product = db.products.find_one({"_id": obj_id})
    if not product:
        return render_template('404.html'), 404
    product = convert_objectid(product)
    for k in product:
        if isinstance(product[k], float) and pd.isna(product[k]):
            product[k] = ""
    return render_template('product_detail.html', product=product, user_id=session.get('user_id'))
# Import hàm advice_chat từ module chatbot (thư mục chatbot đặt cạnh file này)
from chatbot.chatbot_run import advice_chat

@app.route('/chatbot', methods=['POST'])
def chatbot_api():
    data = request.get_json()
    user_id = data.get('user_id', session.get('user_id', None))
    message = data.get('message', '').strip()
    if not user_id or not message:
        return jsonify({'error': 'Missing user_id or message'}), 400
    bot_reply = advice_chat(message, user_id)
    return jsonify({'user_message': message, 'bot_reply': bot_reply})
@app.route('/chatbot_ui')
def chatbot_ui():
    user_id = session.get('user_id', 'guest')
    return render_template('chatbot.html', user_id=user_id)


def str_to_np(s):
    if isinstance(s, str):
        s = s.strip("[] \n")
        s = s.replace(",", " ")
        arr = np.fromstring(s, sep=' ')
        return arr
    elif isinstance(s, list):
        return np.array(s)
    return np.array([])

def str_to_list(s):
    try:
        return eval(s) if isinstance(s, str) else s
    except:
        return []

def update_user_vector(user_id, product_id, action_type, score=1):
    user_profile = db.user_profiles.find_one({'user_id': user_id})
    if not user_profile:
        return
    product = db.products.find_one({'_id': ObjectId(product_id)})
    if not product:
        return
    # Lấy embedding sản phẩm
    product_embedding = str_to_np(product.get('embeddings_df', product.get('embedding', '[]')))
    if product_embedding.size == 0:
        print(f"Product {product_id} has empty embedding, cannot update user_vector")
        return
    # Lấy user_vector hiện tại, KHÔNG reset nếu đã có giá trị
    user_vector = str_to_np(user_profile.get('user_vector', '[]'))
    if user_vector.size == 0:
        user_vector = np.zeros_like(product_embedding)
    elif user_vector.shape != product_embedding.shape:
        print(f"User {user_id} vector shape {user_vector.shape} != product embedding shape {product_embedding.shape}, skip update!")
        return
    # Cộng dồn vào user_vector theo action
    if action_type == 'view':
        user_vector += 0.2 * score * product_embedding
    elif action_type == 'add_to_cart':
        user_vector += 0.5 * score * product_embedding
    elif action_type == 'purchase':
        user_vector += 1 * score * product_embedding
    elif action_type == 'rating':
        user_vector += 0.6 * score * product_embedding
    # Cộng dồn category
    category_list = str_to_list(user_profile.get('category', '[]'))
    product_categories = product.get('category_list', [])
    if isinstance(product_categories, str):
        product_categories = eval(product_categories)
    for cat in product_categories:
        if cat not in category_list:
            category_list.append(cat)
    db.user_profiles.update_one({'user_id': user_id}, {'$set': {
        'user_vector': str(user_vector.tolist()),
        'category': str(category_list)
    }})

@app.route('/view_product', methods=['POST'])
def view_product():
    user_id = session.get('user_id')
    product_id = request.json.get('product_id')
    db.user_actions.insert_one({'user_id': user_id, 'product_id': product_id, 'action': 'view'})
    update_user_vector(user_id, product_id, 'view')
    return jsonify({'status': 'success', 'message': 'Đã ghi nhận lượt xem!'})

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    user_id = session.get('user_id')
    product_id = request.json.get('product_id')
    db.user_actions.insert_one({'user_id': user_id, 'product_id': product_id, 'action': 'add_to_cart'})
    update_user_vector(user_id, product_id, 'add_to_cart')
    return jsonify({'status': 'success', 'message': 'Đã thêm vào giỏ hàng!'})

@app.route('/buy_now', methods=['POST'])
def buy_now():
    user_id = session.get('user_id')
    product_id = request.json.get('product_id')
    db.orders.insert_one({'user_id': user_id, 'product_id': product_id})
    db.user_actions.insert_one({'user_id': user_id, 'product_id': product_id, 'action': 'purchase'})
    update_user_vector(user_id, product_id, 'purchase')
    return jsonify({'status': 'success', 'message': 'Đã mua sản phẩm!'})

@app.route('/rate_product', methods=['POST'])
def rate_product():
    user_id = session.get('user_id')
    product_id = request.json.get('product_id')
    rate = request.json.get('rate', 5)
    db.ratings.insert_one({'user_id': user_id, 'product_id': product_id, 'rate': rate})
    db.user_actions.insert_one({'user_id': user_id, 'product_id': product_id, 'action': 'rating', 'score': rate})
    update_user_vector(user_id, product_id, 'rating', score=rate)
    return jsonify({'status': 'success', 'message': 'Đã đánh giá sản phẩm!'})

if __name__ == '__main__':
    app.run(debug=True)