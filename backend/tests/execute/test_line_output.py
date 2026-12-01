def program():
    i = 0
    print(f"hello: {i}")
    j = 1
    print(f"{i} + {j} = {i + j}")

from execute import trace_program
from line import Line

def test_line_output():
    lines, = trace_program(program)
    assert lines == [
        Line(1, event="call"),
        Line(2), Line(3), Line(4), Line(5), 
        Line(5, event="return")
    ]

    assert [ l.output for l in lines ] == [
        [],
        [], ["hello: 0\n"], ["hello: 0\n"], ["hello: 0\n", "0 + 1 = 1\n"],
        ["hello: 0\n0 + 1 = 1\n"]
    ]
