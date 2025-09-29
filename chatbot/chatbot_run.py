from chatbot.config import genai, gemini_model
from chatbot.database import get_products, get_last_history, save_message
from chatbot.embedding import find_top_k_products
from chatbot.prompt_builder import build_dialogue_prompt

keywords = [
    "tìm", "kiếm", "mua", "sản phẩm", "đặt", "chọn", "order", "mua hàng",
    "tìm kiếm", "lấy", "cần mua", "muốn mua", "bán", "shop", "mặt hàng",
    "sản phẩm nào", "giá", "giá bán", "đặt hàng", "thanh toán", "giỏ hàng"
]

def advice_chat(query, user_id):
    history = get_last_history(user_id, limit=6)
    if any(kw in query.lower() for kw in keywords):
        df_products = get_products()
        df_products = df_products[df_products["embedding_sumary"].notnull()]
        top_products = find_top_k_products(query, df_products, k=3)
        prompt = build_dialogue_prompt(history, query, top_products)
        response = gemini_model.generate_content(prompt)
        bot_message = response.text
    else:
        prompt = build_dialogue_prompt(history, query)
        response = gemini_model.generate_content(prompt)
        bot_message = response.text
    save_message(user_id, query, bot_message)
    return bot_message