import builtins
import pytest

from main import HashTable, Node, parse_integers, put_item, get_item, del_item, main


def bucket_chain(hash_table, index):
    """Возвращает элементы одной цепочки в порядке обхода."""
    result = []
    node = hash_table.buckets[index]
    while node is not None:
        result.append(node)
        node = node.next
    return result


def check_table(hash_table):
    """Проверяет внутренние инварианты хеш-таблицы."""
    actual_count = 0
    seen_keys = set()

    for index in range(hash_table.size):
        node = hash_table.buckets[index]
        while node is not None:
            assert node.hash % hash_table.size == index
            key = (node.d, tuple(node.elements))
            assert key not in seen_keys
            seen_keys.add(key)
            actual_count += 1
            node = node.next

    assert actual_count == hash_table.count


def find_collision(hash_table, d=1):
    """Находит два разных ключа, попадающих в один bucket."""
    first_by_bucket = {}
    limit = hash_table.size * 100

    for number in range(limit):
        elements = [number]
        index = hash_table.hash_function(elements) % hash_table.size
        if index in first_by_bucket:
            previous = first_by_bucket[index]
            if previous != elements:
                return previous, elements, index
        else:
            first_by_bucket[index] = elements

    raise AssertionError("Не удалось подобрать коллизию")


class TestHashTable:
    def test_put_and_get(self):
        table = HashTable()
        table.put(1, [10], 100)
        table.put(2, [1, 2, 3, 4], 200)

        assert table.get(1, [10]) == 100
        assert table.get(2, [1, 2, 3, 4]) == 200
        assert table.get(1, [11]) is None
        assert table.count == 2
        check_table(table)

    def test_put_updates_existing_value(self):
        table = HashTable()
        table.put(1, [7], 10)
        table.put(1, [7], 0)

        assert table.get(1, [7]) == 0
        assert table.count == 1
        check_table(table)

    def test_put_same_key_updates_value(self):
        table = HashTable()
        table.put(1, [1], 10)
        table.put(1, [1], 20)

        assert table.get(1, [1]) == 20
        assert table.count == 1

    def test_collision_chain_and_search(self):
        table = HashTable()
        first, second, index = find_collision(table)

        table.put(1, first, 11)
        table.put(1, second, 22)

        chain = bucket_chain(table, index)
        assert len(chain) == 2
        assert table.get(1, first) == 11
        assert table.get(1, second) == 22
        assert table.count == 2
        check_table(table)

    def test_delete_head_of_collision_chain(self):
        table = HashTable()
        first, second, index = find_collision(table)

        # put добавляет новый узел в начало цепочки.
        table.put(1, first, 11)
        table.put(1, second, 22)

        assert table.delete(1, second) is True
        assert table.get(1, second) is None
        assert table.get(1, first) == 11
        assert len(bucket_chain(table, index)) == 1
        assert table.count == 1
        check_table(table)

    def test_delete_tail_of_collision_chain(self):
        table = HashTable()
        first, second, index = find_collision(table)

        table.put(1, first, 11)
        table.put(1, second, 22)

        assert table.delete(1, first) is True
        assert table.get(1, first) is None
        assert table.get(1, second) == 22
        assert len(bucket_chain(table, index)) == 1
        assert table.count == 1
        check_table(table)

    def test_delete_missing_key(self):
        table = HashTable()
        table.put(1, [5], 50)

        assert table.delete(1, [6]) is False
        assert table.count == 1
        assert table.get(1, [5]) == 50
        check_table(table)

    def test_delete_only_element(self):
        table = HashTable()
        table.put(1, [5], 50)

        assert table.delete(1, [5]) is True
        assert table.count == 0
        assert table.get(1, [5]) is None
        assert all(bucket is None for bucket in table.buckets)
        check_table(table)

    def test_growth_and_rehash(self):
        table = HashTable(size=2, max_load=1.0)

        records = []
        for number in range(20):
            elements = [number]
            value = number * 10
            records.append((elements, value))
            table.put(1, elements, value)
            check_table(table)

        assert table.size > 2
        assert table.count == 20

        for elements, value in records:
            assert table.get(1, elements) == value

        check_table(table)

    def test_count_after_mixed_operations(self):
        table = HashTable()
        table.put(1, [1], 10)
        table.put(1, [2], 20)
        table.put(1, [1], 15)
        assert table.count == 2

        assert table.delete(1, [2]) is True
        assert table.count == 1
        assert table.delete(1, [3]) is False
        assert table.count == 1
        check_table(table)


class TestInputProcessing:
    def test_parse_integers(self):
        assert parse_integers(["1", "-2", "0"]) == [1, -2, 0]

    @pytest.mark.parametrize(
        "tokens",
        [
            ["abc"],
            ["1.5"],
            ["+"],
            [""],
        ],
    )
    def test_parse_invalid_integers(self, tokens):
        assert parse_integers(tokens) is None

    def test_put_get_delete_item(self):
        table = HashTable()
        assert put_item(table, ["PUT", "1", "25", "100"]) == "OK"
        assert get_item(table, ["GET", "1", "25"]) == "VALUE 100"
        assert del_item(table, ["DEL", "1", "25"]) == "OK"
        assert get_item(table, ["GET", "1", "25"]) == "NONE"
        assert table.count == 0

    @pytest.mark.parametrize(
        "command, expected",
        [
            (["PUT", "0", "1", "10"], "Error: RANGE"),
            (["PUT", "9", "1", "10"], "Error: RANGE"),
            (["PUT", "1", "1001", "10"], "Error: RANGE"),
            (["PUT", "1", "1"], "Error: INPUT"),
            (["PUT", "1", "x", "10"], "Error: INPUT"),
            (["PUT", "1", "1", "1000000001"], "Error: RANGE"),
            (["GET", "1", "x"], "Error: INPUT"),
            (["GET", "1", "1001"], "Error: RANGE"),
            (["DEL", "1", "x"], "Error: INPUT"),
        ],
    )
    def test_command_validation(self, command, expected):
        table = HashTable()
        if command[0] == "GET":
            assert get_item(table, command) == expected
        elif command[0] == "DEL":
            assert del_item(table, command) == expected
        else:
            assert put_item(table, command) == expected


def run_main(monkeypatch, capsys, input_lines):
    lines = iter(input_lines)

    def fake_input():
        try:
            return next(lines)
        except StopIteration:
            raise EOFError

    monkeypatch.setattr(builtins, "input", fake_input)
    main()
    return capsys.readouterr().out


class TestMain:
    def test_put_get_delete_count_sequence(self, monkeypatch, capsys):
        output = run_main(
            monkeypatch,
            capsys,
            [
                "1",
                "7",
                "PUT 1 5 100",
                "COUNT",
                "GET 1 5",
                "PUT 1 5 0",
                "GET 1 5",
                "DEL 1 5",
                "COUNT",
            ],
        )

        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "OK",
            "VALUE 1",
            "VALUE 100",
            "OK",
            "VALUE 0",
            "OK",
            "VALUE 0",
        ]

    def test_error_does_not_change_previous_value(self, monkeypatch, capsys):
        output = run_main(
            monkeypatch,
            capsys,
            [
                "1",
                "3",
                "PUT 1 5 100",
                "PUT 1 5 -1000000001",
                "GET 1 5",
            ],
        )

        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "OK",
            "Error: RANGE",
            "VALUE 100",
        ]

    def test_unknown_command(self, monkeypatch, capsys):
        output = run_main(monkeypatch, capsys, ["1", "1", "UNKNOWN"])
        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "Error: COMMAND",
        ]

    def test_count_with_extra_argument(self, monkeypatch, capsys):
        output = run_main(monkeypatch, capsys, ["1", "1", "COUNT 1"])
        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "Error: INPUT",
        ]

    def test_help_mode(self, monkeypatch, capsys):
        output = run_main(monkeypatch, capsys, ["6"])
        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "Available commands:",
            "PUT d a1 a2 ... a(d*d) value",
            "    Save a numerical block of size d*d with its calculated value.",
            "    Replace the value if the block is already stored.",
            "GET d a1 a2 ... a(d*d)",
            "    Retrieve the value associated with an exactly matching block.",
            "    Print VALUE value if found, otherwise NONE.",
            "DEL d a1 a2 ... a(d*d)",
            "    Delete an exactly matching block from the cache.",
            "    Print OK if deleted, otherwise Error: NOT_FOUND.",
            "COUNT",
            "    Print the number of distinct blocks stored in the cache.",
        ]

    def test_invalid_mode(self, monkeypatch, capsys):
        output = run_main(monkeypatch, capsys, ["2"])
        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "Error: COMMAND",
        ]

    def test_invalid_command_count(self, monkeypatch, capsys):
        output = run_main(monkeypatch, capsys, ["1", "-1"])
        assert output.splitlines() == [
            "Course work for option 3.13, created by Maksim Slomchinskii.",
            "Error: INPUT",
        ]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
