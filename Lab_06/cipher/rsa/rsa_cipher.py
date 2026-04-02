import rsa
import os

# Đảm bảo thư mục lưu trữ khóa tồn tại
KEY_PATH = 'cipher/rsa/keys'
if not os.path.exists(KEY_PATH):
    os.makedirs(KEY_PATH)

class RSACipher:
    def __init__(self):
        self.public_key_path = os.path.join(KEY_PATH, 'publicKey.pem')
        self.private_key_path = os.path.join(KEY_PATH, 'privateKey.pem')

    # Kiểm tra xem cặp khóa đã tồn tại hay chưa
    def keys_exist(self):
        return os.path.exists(self.public_key_path) and os.path.exists(self.private_key_path)

    # Tạo khóa và lưu vào file
    def generate_keys(self):
        (public_key, private_key) = rsa.newkeys(1024) # Bạn có thể đổi thành 2048 để bảo mật hơn
        with open(self.public_key_path, 'wb') as p:
            p.write(public_key.save_pkcs1('PEM'))
        with open(self.private_key_path, 'wb') as p:
            p.write(private_key.save_pkcs1('PEM'))
        print("Đã tạo và lưu cặp khóa thành công.")

    # Tải khóa từ file
    def load_keys(self):
        if not self.keys_exist():
            raise FileNotFoundError("Không tìm thấy file khóa. Hãy chạy generate_keys() trước.")
            
        with open(self.public_key_path, 'rb') as p:
            public_key = rsa.PublicKey.load_pkcs1(p.read())
        with open(self.private_key_path, 'rb') as p:
            private_key = rsa.PrivateKey.load_pkcs1(p.read())
        return private_key, public_key

    # Mã hóa
    def encrypt(self, message, key):
        return rsa.encrypt(message.encode('ascii'), key)

    # Giải mã
    def decrypt(self, ciphertext, key):
        try:
            return rsa.decrypt(ciphertext, key).decode('ascii')
        except rsa.DecryptionError:
            return False

    # Ký số (Sử dụng SHA-256)
    def sign(self, message, key):
        return rsa.sign(message.encode('ascii'), key, 'SHA-256')

    # Xác thực chữ ký
    def verify(self, message, signature, key):
        try:
            # Sửa lỗi: Nếu ký bằng SHA-256 thì kết quả trả về của verify sẽ là 'SHA-256'
            return rsa.verify(message.encode('ascii'), signature, key) == 'SHA-256'
        except rsa.VerificationError:
            return False

# --- ĐOẠN CODE CHẠY THỬ (DEMO) ---
if __name__ == "__main__":
    cipher = RSACipher()

    # 1. Kiểm tra/Tạo khóa
    if not cipher.keys_exist():
        cipher.generate_keys()
    
    priv_key, pub_key = cipher.load_keys()

    # 2. Test Mã hóa & Giải mã
    msg = "Hello World"
    encrypted = cipher.encrypt(msg, pub_key)
    decrypted = cipher.decrypt(encrypted, priv_key)

    print(f"Gốc: {msg}")
    print(f"Mã hóa (hex): {encrypted.hex()[:30]}...")
    print(f"Giải mã: {decrypted}")

    # 3. Test Ký số & Xác thực
    signature = cipher.sign(msg, priv_key)
    is_valid = cipher.verify(msg, signature, pub_key)

    print(f"Chữ ký hợp lệ: {is_valid}")