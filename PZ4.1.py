import threading

counter = 0
lock = threading.Lock()


def add_one(x):
    return x + 1


def increment(n):
    global counter
    for _ in range(n):
        value = counter
        value = add_one(value)
        counter = value


def increment_safe(n):
    global counter
    for _ in range(n):
        with lock:
            value = counter
            value = add_one(value)
            counter = value


def run(worker, n_threads=4, n=200_000):
    global counter
    counter = 0
    threads = [threading.Thread(target=worker, args=(n,))
               for _ in range(n_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter


if __name__ == "__main__":
    expected = 4 * 200_000
    for title, worker in (("Без замка", increment),
                          ("Із замком", increment_safe)):
        print(title)
        for attempt in range(1, 4):
            result = run(worker)
            lost = expected - result
            print(f"  запуск {attempt}: {result:,} із {expected:,}, "
                  f"втрачено {lost / expected:.1%}")