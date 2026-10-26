import re


def count_words(text: str) -> dict:
    words = re.findall(r"\w+", text.lower())
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts


text = (
    "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum. Lorem ipsum. Lorem ipsum. Lorem ipsum.  "
)

word_counts = count_words(text)
print("Словник частот:", word_counts)

frequent_words = [word for word, count in word_counts.items() if count > 3]
print("Слова, що зустрічаються більше 3 разів:", frequent_words)