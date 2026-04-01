# typing.py (這是給 MicroPython 用的假模組)


class _Mock:
    """一個可以接受任何操作的萬能假物件"""

    def __getitem__(self, item):
        return self  # 支援 List[int]

    def __call__(self, *args, **kwargs):
        return self  # 支援 NewType(...)

    def __getattr__(self, item):
        return self  # 支援 List.something


# 一次定義所有常用的型別，不用每次都分開寫
# 如果以後缺什麼，直接加在這個等號後面就好
List = Dict = Set = Tuple = Optional = Union = Any = Iterable = Sequence = Callable = (
    _Mock()
)
# 針對 TYPE_CHECKING 的特殊處理
TYPE_CHECKING = False
