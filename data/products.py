import pandas as pd
import numpy as np

# Random seed để kết quả tái lập
np.random.seed(42)

products = [
    ("Son Dưỡng", "Son dưỡng môi chứa vitamin E và dầu thiên nhiên giúp giữ ẩm và làm mềm môi.", "dưỡng môi"),
    ("Kem Dưỡng Ẩm", "Kem dưỡng ẩm với chiết xuất từ thiên nhiên giúp cấp nước và bảo vệ làn da.", "dưỡng ẩm"),
    ("Mặt Nạ Đất Sét", "Mặt nạ đất sét với khoáng chất tự nhiên giúp hút dầu và làm sạch sâu lỗ chân lông.", "trị mụn"),
    ("Sữa Rửa Mặt", "Sữa rửa mặt dịu nhẹ với công thức làm sạch sâu và giữ độ ẩm tự nhiên cho da.", "làm sạch"),
    ("Kem Chống Nắng", "Kem chống nắng SPF50 bảo vệ da khỏi tia UVA/UVB, ngăn ngừa sạm da.", "chống nắng"),
    ("Toner Hoa Hồng", "Nước hoa hồng cân bằng độ pH và se khít lỗ chân lông.", "cân bằng da"),
    ("Serum Vitamin C", "Serum vitamin C làm sáng da và mờ thâm nám hiệu quả.", "dưỡng sáng"),
    ("Serum Hyaluronic", "Serum cấp nước với Hyaluronic Acid giữ ẩm sâu cho da.", "dưỡng ẩm"),
    ("Tinh Chất Trà Xanh", "Tinh chất trà xanh chống oxy hóa và giảm mụn.", "trị mụn"),
    ("Mặt Nạ Giấy", "Mặt nạ giấy dưỡng ẩm tức thì, cấp nước cho da khô.", "dưỡng ẩm"),
    ("Son Thỏi", "Son thỏi lì màu sắc tự nhiên, lâu trôi.", "trang điểm"),
    ("Phấn Nước Cushion", "Phấn nước che phủ tự nhiên, kiềm dầu và chống nắng.", "trang điểm"),
    ("Kem Dưỡng Trắng", "Kem dưỡng trắng da với niacinamide, làm đều màu da.", "dưỡng sáng"),
    ("Tẩy Tế Bào Chết", "Gel tẩy tế bào chết dịu nhẹ, loại bỏ da chết mà không gây khô.", "làm sạch"),
    ("Kem Mắt", "Kem dưỡng mắt làm mờ quầng thâm và nếp nhăn.", "chăm sóc mắt"),
    ("Serum Retinol", "Serum retinol giảm nếp nhăn, kích thích tái tạo da.", "chống lão hóa"),
    ("Tinh Dầu Bưởi", "Tinh dầu bưởi dưỡng tóc chắc khỏe và giảm gãy rụng.", "chăm sóc tóc"),
    ("Dầu Tẩy Trang", "Dầu tẩy trang hòa tan lớp trang điểm và bụi bẩn hiệu quả.", "làm sạch"),
    ("Xịt Khoáng", "Xịt khoáng cấp ẩm và làm dịu da ngay tức thì.", "dưỡng ẩm"),
    ("Kem Dưỡng Ban Đêm", "Kem dưỡng ban đêm tái tạo da khi ngủ, giảm căng thẳng.", "dưỡng da"),
    ("Serum Niacinamide", "Serum niacinamide kiểm soát dầu và thu nhỏ lỗ chân lông.", "trị mụn"),
    ("Sữa Tắm Dưỡng Ẩm", "Sữa tắm dịu nhẹ với chiết xuất thiên nhiên, dưỡng ẩm cho da.", "dưỡng thể"),
    ("Kem Tay", "Kem dưỡng da tay chống khô nứt, giữ da mềm mại.", "dưỡng thể"),
    ("Son Tint", "Son tint lâu trôi, màu sắc tự nhiên, không khô môi.", "trang điểm"),
    ("Phấn Má Hồng", "Phấn má hồng tự nhiên giúp gương mặt tươi tắn.", "trang điểm"),
]

# Sinh data
data = []
for i, (name, desc, cat) in enumerate(products[:25], start=1):
    data.append({
        "product_id": f"P{i:03d}",
        "product_name": name,
        "product_description": desc,
        "count_purchase": np.random.randint(1, 20),  # số lượt mua
        "rating": round(np.random.uniform(3.0, 5.0), 1),  # rating 3.0 - 5.0
        "price": np.random.randint(100000, 900000),  # giá random
        "category": cat
    })

df_products = pd.DataFrame(data)

print(df_products.head(10))


df_products.to_csv("data_products.csv", index=False)