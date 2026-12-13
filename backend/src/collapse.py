from collections import OrderedDict

from config import ELLIPSE, LEADING_SPACES
from helper import uniq
from line import Line
from tree import Block, BodyBlock


def collapse(
    line_graph : list[Line], prev_context : list[Line],
    program : OrderedDict[int, str], root : BodyBlock
):
    """Collapse a program by showing indentation levels which have been
    executed.
    Return the lines of code, line numbers and rest of path indices as 
    per the data frame specification and a dictionary containing a mapping for where a raw line maps to in the filtered set"""
    show : OrderedDict[int, bool] = OrderedDict(
        (line, False) for line in range(root.start, root.end + 1)
    )

    graph = Line.to_ints(line_graph)
    prev = Line.to_ints(prev_context)

    root.show_lines(graph, show)
    root.show_lines(prev, show)

    filtered = uniq(show)

    for line in line_graph:
        line.range_filter_counters(filtered)

    # index in filtered which corresponds to shown line i
    indexed_lines = {
        line: new for new, line in enumerate(filtered) if filtered[line]
    }

    line_mapping = root.map_lines()
    code = [
        _parse_line(line, program) if shown \
        else _parse_blank(line, line_mapping) \
        for line, shown in filtered.items()
    ]
    lines = [
        line if shown else None for line, shown in filtered.items()
    ]

    return code, lines, [ indexed_lines[g] for g in graph ], indexed_lines


def _parse_line(line: int, program: OrderedDict[int, str]) -> str:
    result = program[line][LEADING_SPACES:]
    return result[:-1] if result and result[-1] == '\n' else result


def _parse_blank(line: int, line_mapping: dict[int, Block]) -> str:
    indent_level = line_mapping[line].indent_level
    return "{}{}".format(" " * (indent_level - LEADING_SPACES), ELLIPSE)
