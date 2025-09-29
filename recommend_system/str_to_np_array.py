import numpy as np

def str_to_np_array(s):
    s = str(s).strip()
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1]
    # Tách theo dấu phẩy nếu có, nếu không tách theo khoảng trắng
    if "," in s:
        arr = np.array([float(x) for x in s.split(",") if x.strip() != ""])
    else:
        arr = np.array([float(x) for x in s.split() if x.strip() != ""])
    return arr