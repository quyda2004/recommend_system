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

## 2. **Luồng hoạt động hệ thống**

1. **Cào dữ liệu sản phẩm Lazada bằng Selenium**
   - **Lý do chọn Selenium:** Lazada là website chạy bằng JavaScript, nếu dùng BeautifulSoup thì chỉ lấy được HTML tĩnh, không lấy được dữ liệu động (data từ JS). Selenium sử dụng webdriver như một user thật, đợi trang web render xong mới lấy được data đầy đủ.
   - **Các feature cào:** Tên sản phẩm, mô tả, giá, rating, lượt rating, link ảnh.
   - **Kết quả:** Lưu dữ liệu thô ra file CSV.

2. **Trích xuất đặc trưng ngữ nghĩa bằng LLM (Gemini-1.5-Flash/PhoBERT)**
   - Sử dụng LLM để trích xuất các đặc trưng: tên sản phẩm, mô tả, giá, thương hiệu, loại sản phẩm, rating, lượt rating, link sản phẩm, link ảnh.
   - Lưu kết quả vào **bảng data sản phẩm** (file CSV).

3. **Sinh bảng hành vi user (user_behavior)**
   - Ghép user với sản phẩm dựa trên Id.
   - Sinh hành động random: view, add_to_cart, purchase, rating.
   - Quy tắc: Nếu user đã rating thì chắc chắn đã thực hiện lần lượt các bước: view → add_to_cart → purchase → rating.
   - Lưu vào **file CSV hành vi user**.

4. **Xử lý feature engineering**
   - Đọc file data sản phẩm đã cào.
   - Xử lý cột tên sản phẩm và mô tả bằng PhoBERT để chuyển thành vector embedding (768 chiều).
   - Chuẩn hóa giá bằng minmaxscaler, phân khúc giá: 0-100k (cực thấp), 100-500k (thấp), 500k-2tr (trung bình), >2tr (cao).
   - Tính weighted rating bằng công thức: `weighted_rating = v/(v+m) * R + m/(v+m) * C`
   - One-hot category cho các loại sản phẩm.

5. **Sinh bảng user_profile**
   - Tính vector embedding của user dựa trên hành động với sản phẩm:
     - Sản phẩm A có embedding, nếu user có hành động view thì nhân trọng số view với embedding sản phẩm, cộng dồn cho các sản phẩm từng tương tác, chia cho tổng số thao tác của user.
   - Lưu lại các loại sản phẩm mà user từng tương tác.
   - Lưu ra file CSV.

6. **Đẩy dữ liệu đã xử lý xuống MongoDB (NoSQL)**
   - Lưu toàn bộ bảng sản phẩm, user_profile, user_action, chatbot_history, v.v.

7. **Hệ thống đề xuất**
   - Sử dụng content-based filtering và user-profile filtering.

8. **API Flask (REST API)**
   - Cung cấp các endpoint RESTful:
     - (GET) `/` → login.html
     - (POST) `/do_login` → xác thực user
     - (GET) `/recommend_search_page` → giao diện tìm kiếm
     - (GET) `/recommend_search` → tìm kiếm sản phẩm cho user
     - (GET) `/product/<product_id>` → trang chi tiết sản phẩm
     - (GET) `/top_products` → trả về top sản phẩm
     - (GET) `/chatbot_ui` → giao diện chat
     - (POST) `/chatbot` → trả về câu trả lời của chatbot
     - (POST) `/view_product` → log hành vi xem sản phẩm, update user vector
     - (POST) `/add_to_cart` → log hành vi add_to_cart, update user vector
     - (POST) `/buy_now` → log hành vi mua hàng, update user vector
     - (POST) `/rate_product` → log hành vi rating, update user vector

9. **Chatbot (RAG)**
   - Tích hợp cơ chế Retrieval-Augmented Generation: Khi có keyword đặc biệt, chatbot sẽ xử lý logic theo RAG.

---

**Tóm tắt:**  
Luồng hoạt động: Cào dữ liệu → Xử lý đặc trưng → Sinh hành vi user → Feature engineering → Sinh user profile → Lưu xuống database → Đề xuất & API Flask → Chatbot RAG.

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


