import secrets
from cryptography.fernet import Fernet

def generate_key():
    # تولید یک کلید تصادفی 50 کاراکتری
    secret_key = ''.join(secrets.choice('abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)') for _ in range(50))
    print(secret_key)

def generate_frent_secret_key():
    fernet_key = Fernet.generate_key().decode()
    print(fernet_key)

if __name__ == "__main__":
    generate_frent_secret_key()