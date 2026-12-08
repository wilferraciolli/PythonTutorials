from enum import Enum

# 1. Sample data for Book (title, author, isbn, pages)
sample_books = [
    ("The Python Guide", "Alex Rivera", "978-0-111111-01-1", 320),
    ("Clean Code Patterns", "Samira Patel", "978-0-111111-02-8", 410),
    ("Data Structures in Practice", "Liam Chen", "978-0-111111-03-5", 285),
]

# 2. Sample data for EBook (title, author, isbn, pages, file_size_mb)
sample_ebooks = [
    ("The Python Guide", "Alex Rivera", "978-0-111111-01-1", 320, 8.4),
    ("Async Web APIs", "Elena Novak", "978-0-111111-04-2", 240, 5.2),
    ("Distributed Systems Notes", "Marcus Reid", "978-0-111111-05-9", 512, 14.7),
]

class BookSizeType(Enum):
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"

class Book:
    def __init__(self, title, author, isbn, pages):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.pages = pages

    def book_size(self) -> int:
        return

    # 1. Official string representation (for debugging / REPL / lists)
    def __repr__(self) -> str:
        return f"Book(title={self.title!r}, author={self.author!r}, isbn={self.isbn!r}, pages={self.pages!r})"

    # 2. Friendly string representation (for print() and str())
    def __str__(self) -> str:
        return f"{self.title} {self.author} {self.isbn} {self.pages}"

    # 3 eq defines what happens when you compare two objects using the == operator
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.title == other.title and self.isbn == other.isbn


class EBook(Book):
    def __init__(self, title, author, isbn, pages, files_size_mb):
        super().__init__(title, author, isbn, pages)
        self.files_size_mb = files_size_mb

    def __str__(self) -> str:
        base_str: str = super().__str__()
        return f"{base_str} ({self.files_size_mb} MB)"

    def __repr__(self) -> str:
        return f"Book(title={self.title!r}, author={self.author!r}, isbn={self.isbn!r}, pages={self.pages!r}, files_size_mb={self.files_size_mb!r}))"


hardBook: Book = Book("Harry Potter", "Someone", "123", 5000)
anotherHardBook: Book = Book("Harry Potter", "Someone", "123", 5000)
anotherOneHardBook: Book = Book("Harry Potter 2", "Someone", "abc", 5000)

ebook: EBook = EBook("Ebook", "Someone Else", "456", 5000, 14)

print(f'ToString: {hardBook}')
print(f'Equal: {hardBook.__eq__(anotherHardBook)}')
print(f'Repr: {repr(anotherOneHardBook)}')
print(f'EBook ToString: {ebook}')

# Lists of class instances
books: list[Book] = [Book(*data) for data in sample_books]
ebooks: list[EBook] = [EBook(*data) for data in sample_ebooks]

# Accepts both Book and EBook because EBook is a subclass of Book
all_media: list[Book] = books + ebooks

# helper function to return a list of books by title
def find_by_title(catalog: list[Book], title: str) -> list[Book]:
    return [item for item in catalog if item.title == title]

matches: list[Book] = find_by_title(all_media, "The Python Guide")


print(f'Matches: {len(matches)} books')