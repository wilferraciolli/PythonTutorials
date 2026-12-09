# 1. Define a list of strings (words), lowercase letters.
# 2. Sort this list Of words, by the number Of letters a—j in each word.

words :list[str] = ['apple', 'banana', 'strawberry', 'kiwi', 'lemon', 'watermelon']

def count_a_to_j(word: str) -> int:
    return sum(1 for ch in word if ord('a') <= ord(ch) <= ord('j'))

sorted_words : list[str] = sorted(words, key=count_a_to_j)
count_to_words: dict[int, list[str]] = {} # to hold the number of letters and how many words match it

for word in sorted_words:
    count: int = count_a_to_j(word)
    if count not in count_to_words:
        count_to_words[count] = []
    count_to_words[count].append(word)

print(sorted_words)
print(count_to_words)