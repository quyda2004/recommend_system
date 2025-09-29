import pandas as pd
import numpy as np

np.random.seed(42)
df_products = pd.read_csv("data_products.csv")
# Lấy danh sách user giả lập
users = [f"user_{i:03d}" for i in range(1, 21)]  # 20 users

# Các hành động giả lập
actions = ["view", "add_to_cart", "purchase", "rating"]

# Sinh dữ liệu hành vi
user_behaviors = []
for _ in range(100):  # tạo 100 log hành vi
    user_id = np.random.choice(users)
    product_id = np.random.choice(df_products["product_id"])
    action = np.random.choice(actions, p=[0.5, 0.2, 0.2, 0.1])  # xác suất hành động
    timestamp = pd.Timestamp("2025-01-01") + pd.to_timedelta(np.random.randint(0, 60), unit="D")
    user_behaviors.append({
        "user_id": user_id,
        "product_id": product_id,
        "action": action,
        "timestamp": timestamp
    })

df_user_behavior = pd.DataFrame(user_behaviors)

print(df_user_behavior.head(10))


df_user_behavior.to_csv("df_user_behavior.csv", index=False)