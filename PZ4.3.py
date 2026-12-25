import threading, time

class Account:
    def __init__(self, id, balance):
        self.id, self.balance = id, balance
        self.lock = threading.Lock()

def transfer(src, dst, amount):
    first, second = sorted((src, dst), key=lambda x: x.id)
    with first.lock:
        time.sleep(0.1)
        with second.lock:
            src.balance -= amount
            dst.balance += amount

a, b = Account(1, 100), Account(2, 100)
t1 = threading.Thread(target=transfer, args=(a, b, 10))
t2 = threading.Thread(target=transfer, args=(b, a, 20))
t1.start()
t2.start()
t1.join()
t2.join()

print("deadlock:", t1.is_alive() or t2.is_alive())
print(a.balance, b.balance)