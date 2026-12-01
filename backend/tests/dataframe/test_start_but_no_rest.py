def program():
    print("hey mate")

from collapse import collapse
from dataframe import DataFrame
from helper import get_code_info
from line import Line
from state import State
from tree_parser import parse

def test_simple():
    """Test the edge case of a DataFrame with a start but no rest"""
    root = parse(program)

    l2 = Line(2)
    l2.output = ["hey mate"]

    program_code = get_code_info(program)

    curr = 0
    evalbox = []
    code, lines, path, _ = collapse([l2], [], program_code, root)
    frame = DataFrame(
        code, lines,
        curr, State(l2.variables, curr=l2.variables), l2.output,
        path, 0, l2.counters, evalbox, None
    )

    assert frame.to_dict() == {
        "code"     : ["print(\"hey mate\")"],
        "lines"    : [2],
        "curr"     : curr,
        "vars"     : [],
        "out"      : l2.output,
        "path"     : {"start" : 0, "rest" : []},
        "counters" : [],
        "evalbox"  : evalbox,
        "call"     : None
    }
