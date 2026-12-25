import threading, time

class Account:
    def __init__(self, balance):
        self.balance = balance
        self.lock = threading.Lock()

def transfer(src, dst, amount):
    with src.lock:
        time.sleep(0.1)
        with dst.lock:
            src.balance -= amount
            dst.balance += amount

a, b = Account(100), Account(100)
t1 = threading.Thread(target=transfer, args=(a, b, 10), daemon=True)
t2 = threading.Thread(target=transfer, args=(b, a, 20), daemon=True)
t1.start()
t2.start()
t1.join(timeout=2)
t2.join(timeout=2)

print("deadlock:", t1.is_alive() and t2.is_alive())  
print(a.balance, b.balance)