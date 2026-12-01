from dataclasses import dataclass

@dataclass
class FunctionCallInfo:
    # where the function was called
    entry: int 
    # the definition of the function
    target: int 
    is_return: bool

    def to_dict(self):
        return {
            "entry": self.entry,
            "target": self.target,
            "return": self.is_return
        }
