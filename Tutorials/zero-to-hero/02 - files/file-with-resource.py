import sys

# class to represent how to implement with resource management by implementing the dunder enter and exit methods
class FileWithResource:
    def __init__(self, filename):
        self.filename = filename

    def __enter__(self):
        self.file = open(self.filename, 'w')

        self.old_stdout = sys.stdout
        sys.stdout = self.file

    def __exit__(self, exc_type, exc_val, traceback):
        sys.stdout = self.old_stdout
        self.file.close()

        return self


with FileWithResource('file-with-resource.txt') as file:
    # enter dunder method ran
    print('hello')
    print('hello again')
    # exit dunder method ran