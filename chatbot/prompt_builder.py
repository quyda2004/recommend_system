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