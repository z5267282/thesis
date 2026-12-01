def program():
    name = "Bob"
    money = 10
    print(f"{name} has {money} dollars")

from collapse import collapse
from dataframe import DataFrame
from helper import get_code_info
from state import State
from tree_parser import parse

def test_first_frame():
    root = parse(program)
    program_code = get_code_info(program)

    code, lines, path, _ = collapse([], [], program_code, root)
    frame = DataFrame(
        code, lines, None, State({}, curr={}), [], path, None, [], [], None
    )
    print(path)

    assert frame.to_dict() == {
        "code"     : [
            "name = \"Bob\"",
            "money = 10",
            "print(f\"{name} has {money} dollars\")"
        ],
        "lines"    : [2, 3, 4],
        "curr"     : None,
        "vars"     : [],
        "out"      : [],
        # the first dataframe has no previously traced lines
        "path"     : None,
        "counters" : [],
        "evalbox"  : [] ,
        "call"     : None 
    }
