import hashlib
import random

# Для демонстрації використовуємо невеликі розрядності, щоб алгоритм працював швидко.
# У реальному DSA використовуються L = 2048/3072, N = 256.
# Для лабораторної візьмемо прості числа меншого розміру, але достатні для демонстрації.

def is_prime(n, k=5):
    """Тест Міллера-Рабіна на простоту числа"""
    if n < 2: return False
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]:
        if n % p == 0: return n == p
    s, d = 0, n - 1
    while d % 2 == 0:
        s += 1
        d //= 2
    for _ in range(k):
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True

def generate_params():
    """Генерація глобальних параметрів (p, q, g)"""
    print("Генерація параметрів (може зайняти кілька секунд)...")
    # 1. Знаходимо просте число q (наприклад, 160 біт)
    while True:
        q = random.getrandbits(160)
        if q % 2 != 0 and is_prime(q):
            break
            
    # 2. Знаходимо просте число p, таке що (p - 1) ділиться на q (p наприклад, 512 біт)
    while True:
        k = random.getrandbits(512 - 160)
        p = k * q + 1
        if is_prime(p):
            break
            
    # 3. Знаходимо генератор g
    while True:
        h = random.randint(2, p - 2)
        g = pow(h, (p - 1) // q, p)
        if g > 1:
            break
            
    return p, q, g

def generate_keys(p, q, g):
    """Генерація приватного та публічного ключів"""
    # Приватний ключ x (0 < x < q)
    x = random.randint(1, q - 1)
    # Публічний ключ y
    y = pow(g, x, p)
    return x, y

def sign(message, p, q, g, x):
    """Створення цифрового підпису (r, s)"""
    # Хешуємо повідомлення та переводимо в число
    h_obj = hashlib.sha256(message.encode('utf-8'))
    m = int(h_obj.hexdigest(), 16)
    
    while True:
        # Випадковий секретний ключ k (0 < k < q)
        k = random.randint(1, q - 1)
        
        # Обчислюємо r = (g^k mod p) mod q
        r = pow(g, k, p) % q
        if r == 0:
            continue
            
        # Обчислюємо s = (k^-1 * (m + x*r)) mod q
        try:
            # Знаходження модульного оберненого числа для k
            k_inv = pow(k, -1, q)
            s = (k_inv * (m + x * r)) % q
            if s != 0:
                break
        except ValueError:
            # Якщо k_inv не існує (вкрай рідко)
            continue
            
    return r, s

def verify(message, r, s, p, q, g, y):
    """Перевірка цифрового підпису"""
    if not (0 < r < q) or not (0 < s < q):
        return False
        
    # Хешуємо повідомлення
    h_obj = hashlib.sha256(message.encode('utf-8'))
    m = int(h_obj.hexdigest(), 16)
    
    # Обчислюємо w = s^-1 mod q
    w = pow(s, -1, q)
    
    # Обчислюємо u1 = (m * w) mod q та u2 = (r * w) mod q
    u1 = (m * w) % q
    u2 = (r * w) % q
    
    # Обчислюємо v = ((g^u1 * y^u2) mod p) mod q
    v = ((pow(g, u1, p) * pow(y, u2, p)) % p) % q
    
    # Підпис дійсний, якщо v == r
    return v == r

# --- Демонстрація роботи ---
if __name__ == "__main__":
    text = "Лабораторна робота з криптології: Алгоритм DSA"
    print(f"Повідомлення: '{text}'\n")
    
    # Крок 1: Глобальні параметри
    p, q, g = generate_params()
    print(f"Параметри згенеровано.\nРазрядність p: {p.bit_length()} біт, q: {q.bit_length()} біт")
    
    # Крок 2: Генерація ключів
    private_key, public_key = generate_keys(p, q, g)
    print(f"Приватний ключ (x): {hex(private_key)[:15]}...")
    print(f"Публічний ключ (y): {hex(public_key)[:15]}...\n")
    
    # Крок 3: Підписання
    r, s = sign(text, p, q, g, private_key)
    print(f"Цифровий підпис згенеровано:\nr = {r}\ns = {s}\n")
    
    # Крок 4: Перевірка автентичності
    is_valid = verify(text, r, s, p, q, g, public_key)
    print(f"Результат перевірки підпису для оригінального тексту: {is_valid}")
    
    # Тест на підробку тексту
    fake_text = "Лабораторна робота з криптології: Алгоритм dsa" # змінено одну літеру
    is_fake_valid = verify(fake_text, r, s, p, q, g, public_key)
    print(f"Результат перевірки підпису для зміненого тексту: {is_fake_valid}")