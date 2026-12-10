class Node:
    def __init__(self, hash_value, d, elements, value, next_node=None):
        self.hash = hash_value
        self.d = d
        self.elements = elements
        self.value = value
        self.next = next_node

    def same_key(self, hash_value, d, elements):
        return self.hash == hash_value and self.d == d and self.elements == elements

class HashTable:
    def __init__(self, size=16, max_load=1.0):
        self.size = size
        self.max_load = max_load
        self.buckets = [None] * size
        self.count = 0
        self.__b = 41
        self.__q = 10 ** 9 + 9

    def hash_function(self, elements):
        h = 0
        elements_string = str(elements)
        for i in elements_string:
            h = (h * self.__b + ord(i)) % self.__q
        return h

    def put(self, d, elements, value):
        h = self.hash_function(elements)
        index = h % self.size
        node = self.buckets[index]
        while node is not None:
            if node.same_key(h, d, elements):
                node.value = value
                return
            node = node.next
        new_node = Node(h, d, elements, value, self.buckets[index])
        self.buckets[index] = new_node
        self.count += 1
        if self.count / self.size > self.max_load:
            self.grow()

    def get(self, d, elements):
        h = self.hash_function(elements)
        index = h % self.size
        node = self.buckets[index]
        while node is not None:
            if node.same_key(h, d, elements):
                return node.value
            node = node.next
        return None

    def delete(self, d, elements):
        h = self.hash_function(elements)
        index = h % self.size
        node = self.buckets[index]
        previous = None
        while node is not None:
            if node.same_key(h, d, elements):
                if previous is None:
                    self.buckets[index] = node.next
                else:
                    previous.next = node.next
                self.count -= 1
                return True
            previous = node
            node = node.next
        return False

    def grow(self):
        new_size = self.size * 2
        new_buckets = [None] * new_size
        for i in range(self.size):
            node = self.buckets[i]
            while node is not None:
                next_node = node.next
                index = node.hash % new_size
                node.next = new_buckets[index]
                new_buckets[index] = node
                node = next_node
        self.size = new_size
        self.buckets = new_buckets

def parse_integers(tokens):
    numbers = [0] * len(tokens)
    for i, token in enumerate(tokens):
        if not token.lstrip("-").isdigit():
            return None
        numbers[i] = int(token)
    return numbers

def read_integer():
    try:
        return int(input())
    except (ValueError, EOFError):
        return None

def help_command():
    print("Available commands:")
    print("PUT d a1 a2 ... a(d*d) value")
    print("    Save a numerical block of size d*d with its calculated value.")
    print("    Replace the value if the block is already stored.")
    print("GET d a1 a2 ... a(d*d)")
    print("    Retrieve the value associated with an exactly matching block.")
    print("    Print VALUE value if found, otherwise NONE.")
    print("DEL d a1 a2 ... a(d*d)")
    print("    Delete an exactly matching block from the cache.")
    print("    Print OK if deleted, otherwise Error: NOT_FOUND.")
    print("COUNT")
    print("    Print the number of distinct blocks stored in the cache.")
    return

def put_item(hash_table, string):
    parsed = parse_integers(string[1:2])
    if parsed is None or len(parsed) != 1:
        return "Error: INPUT"
    d = parsed[0]
    if d < 1 or d > 8:
        return "Error: RANGE"
    
    numbers = parse_integers(string[2:-1])
    if numbers is None:
        return "Error: INPUT"
    if len(numbers) != d**2:
        return "Error: INPUT"
    if any(num < -1000 or num > 1000 for num in numbers):
        return "Error: RANGE"
    
    parsed = parse_integers(string[-1:])
    if parsed is None or len(parsed) != 1:
        return "Error: INPUT"
    value = parsed[0]
    if value < -1000000000 or value > 1000000000:
        return "Error: RANGE"
    
    hash_table.put(d, numbers, value)
    return "OK"

def get_item(hash_table, string):
    parsed = parse_integers(string[1:2])
    if parsed is None or len(parsed) != 1:
        return "Error: INPUT"
    d = parsed[0]
    if d < 1 or d > 8:
        return "Error: RANGE"
    
    numbers = parse_integers(string[2:])
    if numbers is None:
        return "Error: INPUT"
    if len(numbers) != d**2:
        return "Error: INPUT"
    if any(num < -1000 or num > 1000 for num in numbers):
        return "Error: RANGE"
    
    value = hash_table.get(d, numbers)
    if value is not None:
        return f"VALUE {value}"
    return "NONE"

def del_item(hash_table, string):
    parsed = parse_integers(string[1:2])
    if parsed is None or len(parsed) != 1:
        return "Error: INPUT"
    d = parsed[0]
    if d < 1 or d > 8:
        return "Error: RANGE"
    
    numbers = parse_integers(string[2:])
    if numbers is None:
        return "Error: INPUT"
    if len(numbers) != d**2:
        return "Error: INPUT"
    if any(num < -1000 or num > 1000 for num in numbers):
        return "Error: RANGE"
    
    status = hash_table.delete(d, numbers)
    if status:
        return "OK"
    return "Error: NOT_FOUND"

def main():
    print("Course work for option 3.13, created by Maksim Slomchinskii.")

    stdin = read_integer()
    if stdin is None:
        print("Error: INPUT")
        return
    elif stdin != 1 and stdin != 6:
        print("Error: COMMAND")
        return
    elif stdin == 6:
        help_command()
        return
    
    q = read_integer()
    if q is None or q < 0 or q > 100000:
        print("Error: INPUT")
        return
    
    hash_table = HashTable()

    for _ in range(q):
        try:
            string = input().split()
        except (ValueError, EOFError):
            print("Error: INPUT")
            return
        if not string:
            print("Error: INPUT")
            continue

        if string[0] == "PUT":
            print(put_item(hash_table, string))
        elif string[0] == "GET":
            print(get_item(hash_table, string))
        elif string[0] == "DEL":
            print(del_item(hash_table, string))
        elif string[0] == "COUNT":
            if len(string) == 1:
                print("VALUE", hash_table.count)
            else:
                print("Error: INPUT")
        else:
            print("Error: COMMAND")

if __name__ == "__main__":
    main()