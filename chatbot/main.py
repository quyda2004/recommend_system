from chatbot_run.chatbot import advice_chat

if __name__ == "__main__":
    user_id = input("Nhập user_id: ")
    while True:
        query = input("Bạn hỏi gì? ")
        if query.lower() in ["quit", "exit"]:
            break
        reply = advice_chat(query, user_id)
        print("Bot:", reply)