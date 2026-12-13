def program():
    i = 3
    if i % 2 == 0:
        print("an even")
        print("yeah")
    print("the end pal")

from analyse import smart_trace_all
from line import Line
from tree_parser import parse

def test_if_not_taken():
    root = parse(program)
    line_mapping = root.map_lines()
    execution = [[Line(1, "call"), Line(2), Line(3), Line(6)]]
    filtered, = smart_trace_all(line_mapping, execution)
    assert filtered == [
        Line(2), Line(6)
    ]
