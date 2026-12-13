from collections import OrderedDict
from copy import copy, deepcopy
from dataclasses import dataclass, field
from io import StringIO
import sys
from types import FrameType, FunctionType
from typing import Any, Callable

from contextlib import contextmanager
from helper import get_code_info, get_stripped_line
from line import Line
from stack import Stack
from state import State


def trace_program(program: Callable) -> list[list[Line]]:
    """Get the execution path of a program with state information at each line.
    Return a list of contexts. Each context represents code run within a 
    function, represented as a list of Line objects."""
    tracer : Tracer = Tracer(get_code_info(program), program.__code__.co_filename)

    with _trace_and_restore(tracer):
        program()

    lines : list[list[Line]] = tracer.lines
    _fix_states(lines)
    # the last line needs the output after the program ends
    #   - a ramification of this is that the last dataframe's output will be 
    #     the entire raw string of buffered output (as opposed to string-diffed 
    #     over consecutive lines)
    lines[-1][-1].output = [tracer.buffer.getvalue()]
    return lines


@dataclass
class Tracer:
    """All of the state needed while tracing a program."""
    code    : OrderedDict[int, str]
    # only frames from this file are traced
    #   - sys.settrace is global, so without this we would also trace frames
    #     such as contextlib's __exit__ that run while tracing is active
    filename: str
    buffer  : StringIO = field(default_factory=StringIO)
    lines   : list[list[Line]] = field(default_factory=list)
    curr    : list[Line] = field(default_factory=list)
    output  : list[str] = field(default_factory=list)
    printed : State[str] = field(default_factory=lambda: State("", curr=""))
    # the last traced line, if one exists
    last    : Line | None = None

    def _wrapper(self, frame : FrameType, event : str, arg : Any):
        # returning None on a "call" event also disables tracing of that frame
        if frame.f_code.co_filename != self.filename:
            return None
        self._trace_line(frame, event, arg)
        return self._wrapper

    def _trace_line(self, frame : FrameType, event : str, _ : Any):
        # when we call a function that indicates we should start a new subsection in tracing
        match event:
            case "line":
                # ignore the execution of function definitions as statements
                if get_stripped_line(self.code[frame.f_lineno]).startswith("def"):
                    return
            case "call":
                # we should ignore the first run line - this is the call to program()
                if frame.f_lineno != 1:
                    _add_func_subsection(self.lines, self.curr)
                # need to do stuff for return, but it happens after the line has been registered
            case "return":
                pass
            case _:
                return

        # state related steps
        variables: dict[str, Any] = {
            var : deepcopy(value) for var, value in frame.f_locals.items() \
                if not isinstance(value, FunctionType) 
        }

        self.printed.prev = self.printed.curr
        self.printed.curr = self.buffer.getvalue()
        diff: str = _string_diff(self.printed.prev, self.printed.curr)

        if diff:
            self.output.append(diff)
        
        # manage previous state
        # note a "previous" state needs to exist (ie. line > starting)
        if self.last:
            self.last.output.extend(self.output)

        line : Line = Line(frame.f_lineno, event, variables)
        self.curr.append(line)
        if event == "return":
            _add_func_subsection(self.lines, self.curr)
        
        self.last = line


@contextmanager
def _trace_and_restore(tracer: Tracer):
    """Allow for safe tracing in a with statement. Upon exiting the with, the 
    previous output and tracer is restored."""
    old_trace = sys.gettrace()
    old_stdout = sys.stdout
    sys.stdout = tracer.buffer
    sys.settrace(tracer._wrapper)
    try:
        yield
    finally:
        sys.settrace(old_trace)
        sys.stdout = old_stdout


def _add_func_subsection(lines : list[list[Line]], curr : list[Line]):
    """Add a contiguous subsection of a execution within a function.
    This could be:
        - [call, ...]
        - [..., return], [...]
        - [...], [call, ...]
    """
    lines.append(copy(curr))
    curr.clear()


def _string_diff(prev: str, curr: str) -> str:
    """Given that prev is a prefix of curr, obtain the difference:
    curr - prev"""
    return curr[len(prev):]

def _fix_states(lines : list[list[Line]]):
    """Fix the program state recorded in each Line object.
    sys.settrace runs when a line is entered, not left so state lags behind.
    Account for this between function call regions as well."""
    # the last run line in the current function region
    # want to be able to modify by reference so use singleton lists
    calls : Stack[list[Line]] = Stack()
    for region in lines:
        for curr in region:
            match curr.event:
                case "call":
                    calls.push([])
                case "return":
                    calls.pop()
                case "line":
                    _fix_line(curr, calls)

def _fix_line(curr : Line, calls : Stack[list[Line]]):
    """Give the state of the current line to the one before"""
    # if there is something inside the singleton list, it is the last run line
    top : list[Line] = calls.peek()
    # we are on the line just after the call
    # no state has been updated so we can't fix anything yet
    if not top:
        top.append(curr)
        return

    top[0].variables = curr.variables
    top[0] = curr
