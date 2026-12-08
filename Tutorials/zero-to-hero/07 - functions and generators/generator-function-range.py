import string

# char range generator function for alphabet letters
def char_range_letters(start_letter: str, end_letter: str):
    alphabet: str = string.ascii_lowercase
    start_index: int = alphabet.index(start_letter)
    end_index: int = alphabet.index(end_letter) + 1

    # printing the ordinal value of the letter, that allows to take a char and compare mathematically bigger or not
    # for letter in alphabet:
    #     print(ord(letter))

    alphabet_filtered: str = alphabet[start_index:end_index]

    for letter in alphabet_filtered:
        yield letter


for letter in char_range_letters('c', 'f'):
    print(letter)


print('\n Using ordinals ********')
# Generator function to get a char, convert to ordinal, the generate the values between (this is better because allow any alphabet and symbols)
def char_range_ordinal(start_letter: str, end_letter: str):
    start_ordinal: int = ord(start_letter)
    end_ordinal: int = ord(end_letter)

    for ordinal in range(start_ordinal, (end_ordinal + 1)):
        yield chr(ordinal)


for letter in char_range_ordinal('c', 'f'):
    print(letter)
