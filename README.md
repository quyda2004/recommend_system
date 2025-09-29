# HỆ THỐNG ĐỀ XUẤT SẢN PHẨM TỪ DỮ LIỆU CÀO LAZADA

---

## 1. **Cấu trúc dữ liệu MongoDB**

### **a) Bảng `data_products`**

| Trường                | Mô tả                                                                                       |
|-----------------------|---------------------------------------------------------------------------------------------|
| `_id`                 | ObjectID tự động sinh                                                                       |
| `product_id`          | Mã sản phẩm (int hoặc string)                                                               |
| `product_name`        | Tên sản phẩm                                                                                |
| `product_description` | Mô tả sản phẩm                                                                              |
| `category`            | Ngành hàng chính                                                                            |
| `brand`               | Thương hiệu                                                                                 |
| `price`               | Giá sản phẩm                                                                                |
| `rating_value`        | Điểm đánh giá trung bình                                                                    |
| `count_purchase`      | Số lượt mua/lượt đánh giá                                                                   |
| `link_images`         | Link ảnh sản phẩm                                                                           |
| `text`                | Text gộp tên + mô tả                                                                        |
| `embeddings_df`       | Vector embedding (dạng list 768 chiều, từ PhoBERT)                                          |
| `category_list`       | List các ngành hàng chi tiết sản phẩm                                                       |
| (Các cột ngành hàng)  | Dầu gội, Mỹ phẩm, ... (giá trị 0/1, one-hot encoding)                                       |
| `weighted_score`      | Điểm tổng hợp trọng số rating                                                               |
| `price_norm`          | Giá đã chuẩn hóa                                                                            |
| `price_segment`       | Phân khúc giá: very_low, low, average, high, ...                                           |
| `embedding_sumary`    | Vector embedding tóm tắt                                                                    |
| `sumary_text`         | Text tóm tắt sản phẩm                                                                       |

---

### **b) Bảng `user_profile`**

| Trường         | Mô tả                                               |
|----------------|-----------------------------------------------------|
| `_id`          | ObjectID tự động sinh                               |
| `user_id`      | Mã người dùng                                       |
| `user_vector`  | Vector embedding biểu diễn hành vi/ngữ nghĩa của user|
| `category`     | Danh sách các ngành hàng đã từng tương tác          |

---

### **c) Bảng `chatbot_history`**

| Trường         | Mô tả                                      |
|----------------|--------------------------------------------|
| `_id`          | ObjectID tự động sinh                      |
| `user_id`      | Mã người dùng                              |
| `user_message` | Tin nhắn của người dùng                    |
| `bot_message`  | Phản hồi của chatbot                       |
| `timestamp`    | Thời gian gửi tin nhắn                     |

**Ví dụ:**

```json
{
  "_id": "68d81cfb4cbdd5772191c411",
  "user_id": "user_test",
  "user_message": "chao ban",
  "bot_message": "Chào bạn! Mình có thể giúp gì cho bạn hôm nay ạ?",
  "timestamp": "2025-09-27T17:20:59.681+00:00"
}
```

---

### **d) Bảng `user_action`**

| Trường      | Mô tả                                |
|-------------|--------------------------------------|
| `_id`       | ObjectID tự động sinh                |
| `user_id`   | Mã người dùng                        |
| `product_id`| Mã sản phẩm                          |
| `action`    | Hành động của user (view, add_to_cart, purchase, rating, ...) |

**Ví dụ:**

```json
{
  "_id": "68d6674b95379ce2827edb01",
  "user_id": "user_007",
  "product_id": "68d666a994ce69df020681f2",
  "action": "view"
}
```

---

## 2. **Luồng hệ thống**

- **Cào dữ liệu từ Lazada bằng Selenium** và lưu vào bảng `data_products`.
- **Trích xuất đặc trưng ngữ nghĩa** (PhoBERT/LLM) và lưu embedding vào MongoDB.
- **Sinh bảng hành vi user (`user_action`)**: các thao tác như view, add_to_cart, purchase, rating.
- **Lưu lịch sử chat (`chatbot_history`)** khi user tương tác với chatbot.
- **Sinh profile người dùng (`user_profile`)**: vector embedding, ngành hàng đã từng tương tác.
- **Xây dựng hệ thống đề xuất dựa trên content-based và user-profile filtering.**
- **API Flask** cung cấp các endpoint thao tác sản phẩm, hành vi và chat.

---

## 3. **Ghi chú**

- **Không lưu thư mục môi trường ảo (`.venv`) lên repo.**
- **Data được lưu trong MongoDB dạng NoSQL, mỗi bảng lưu một loại thực thể hoặc hành vi.**
- **Áp dụng các kỹ thuật feature engineering cho embedding, chuẩn hóa giá, phân khúc, weighted rating...**

---

## 4. **Demo hệ thống**

| Ảnh giao diện | Mô tả |
|--------------|-------|
| ![Hình 1: Trang Login](https://github.com/user-attachments/assets/0bc6316b-3b92-45bb-8a52-4582d473eae6) | Hình 1: Giao diện đăng nhập |
| ![Hình 2: Trang tìm kiếm](https://github.com/user-attachments/assets/b072f40c-5c0c-4c4d-bf9a-652684b1a0c6) | Hình 2: Trang tìm kiếm sản phẩm |
| ![Hình 3: Thanh tìm kiếm](https://github.com/user-attachments/assets/4af24147-ac6c-49b4-916d-07fc608f6567) | Hình 3: Sử dụng thanh tìm kiếm để tìm sản phẩm |
| ![Hình 4: Chi tiết sản phẩm](https://github.com/user-attachments/assets/74baf477-6679-4ec4-bdc0-f9f950fcbdd5) | Hình 4: Xem chi tiết sản phẩm |
| ![Hình 5: Chatbot + lịch sử](https://github.com/user-attachments/assets/37fad323-d0d8-4f78-8975-230b633e32c3) | Hình 5: Sử dụng chatbot tư vấn, nhớ lịch sử người dùng |

---


