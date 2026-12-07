"""
Built-in Types and Functions for Gulf of Mexico

Defines all value types, variables, and built-in functions available in Gulf of Mexico.

Value Types:
    - GulfOfMexicoNumber: Numeric values with indexing support
    - GulfOfMexicoString: Strings with fractional indexing
    - GulfOfMexicoList: Lists with -1 based indexing
    - GulfOfMexicoBoolean: Three-valued logic (true/false/maybe)
    - GulfOfMexicoFunction: User-defined and async functions
    - GulfOfMexicoObject: Class instances with namespaces
    - GulfOfMexicoMap: Key-value dictionaries
    - GulfOfMexicoPromise: Async value placeholders
    - GulfOfMexicoKeyword: Reserved language keywords
    - GulfOfMexicoUndefined: Undefined/null value

Variable System:
    - Variable: Probabilistic values with confidence levels
    - VariableLifetime: Temporal and line-based expiration
    - Name: Immutable named values

Key Features:
    - Fractional indexing: insert between elements (list[0.5] = x)
    - -1 indexing: arrays start at -1 instead of 0
    - Three-valued boolean logic for uncertainty
    - Confidence-based variable lifetimes
    - Mutable vs immutable modifiers (const/var)

Built-in Functions:
    - Type conversions: Number(), String(), Boolean()
    - I/O: print(), read(), write()
    - Control: sleep(), exit()
    - Data structures: Map(), use() for signals
    - Regex: regex_match(), regex_findall(), regex_replace()
    - Word numbers: one, two, twenty, thirty, etc.
"""

from __future__ import annotations

import math as _math
import random as _random
import time
from abc import ABCMeta, abstractmethod
from dataclasses import dataclass, field
from time import sleep
from typing import Callable, Optional, Union

from gulfofmexico.base import NonFormattedError
from gulfofmexico.processor.syntax_tree import CodeStatement

__all__ = [
    "GulfOfMexicoFunction",
    "BuiltinFunction",
    "GulfOfMexicoList",
    "GulfOfMexicoNumber",
    "GulfOfMexicoString",
    "GulfOfMexicoBoolean",
    "GulfOfMexicoUndefined",
    "GulfOfMexicoSpecialBlankValue",
    "GulfOfMexicoObject",
    "GulfOfMexicoPendingInit",
    "GulfOfMexicoMap",
    "GulfOfMexicoKeyword",
    "GulfOfMexicoPromise",
]

FLOAT_TO_INT_PREC = 0.00000001


def is_int(x: Union[float, int]) -> bool:
    return min(x % 1, 1 - x % 1) < FLOAT_TO_INT_PREC


def db_not(x: GulfOfMexicoBoolean) -> GulfOfMexicoBoolean:
    if x.value is None:
        return GulfOfMexicoBoolean(None)
    return GulfOfMexicoBoolean(not x.value)


def db_list_push(self: GulfOfMexicoList, val: GulfOfMexicoValue) -> None:
    self.values.append(val)
    self._rebuild_indexer()
    self.create_namespace()  # update the length


def db_list_pop(
    self: GulfOfMexicoList,
    index: Union[GulfOfMexicoNumber, GulfOfMexicoSpecialBlankValue],
) -> GulfOfMexicoValue:
    if isinstance(index, GulfOfMexicoSpecialBlankValue):
        if not self.values:
            raise NonFormattedError("Cannot pop from an empty list.")
        retval = self.values.pop()
        self._rebuild_indexer()
        self.create_namespace()
        return retval
    elif not isinstance(index, GulfOfMexicoNumber) or not is_int(index.value):
        raise NonFormattedError("Expected integer for list popping.")
    elif not -1 <= index.value <= len(self.values) - 2:
        raise NonFormattedError("Indexing out of list bounds.")
    retval = self.values.pop(round(index.value) + 1)
    self._rebuild_indexer()
    self.create_namespace()
    return retval


def db_str_push(self: GulfOfMexicoString, val: GulfOfMexicoValue) -> None:
    val_str = db_to_string(val).value
    max_user_index = max(self.indexer.keys()) if self.indexer else -2
    if len(val_str) > 1:
        self.indexer[max_user_index + 1] = (len(self.value) - 1, val_str[1:])
    else:
        self.indexer[max_user_index + 1] = (len(self.value) - 1, "")
    self.value += val_str
    self.create_namespace()  # update the length


def db_str_pop(
    self: GulfOfMexicoString,
    index: Union[GulfOfMexicoNumber, GulfOfMexicoSpecialBlankValue],
) -> GulfOfMexicoValue:
    if isinstance(index, GulfOfMexicoSpecialBlankValue):
        if not self.value:
            raise NonFormattedError("Cannot pop from an empty string.")
        retval = self.value[-1]
        self.value = self.value[:-1]
        self._rebuild_indexer()
        self.create_namespace()
        return GulfOfMexicoString(retval)
    elif not isinstance(index, GulfOfMexicoNumber) or not is_int(index.value):
        raise NonFormattedError("Expected integer for string popping.")
    elif not -1 <= index.value <= len(self.value) - 2:
        raise NonFormattedError("Indexing out of string bounds.")
    index_val = round(index.value) + 1
    retval = self.value[index_val]
    self.value = self.value[:index_val] + self.value[index_val + 1:]
    self._rebuild_indexer()
    self.create_namespace()
    return GulfOfMexicoString(retval)


def values_equal(left: GulfOfMexicoValue, right: GulfOfMexicoValue) -> bool:
    """Structural equality used by list/map lookups (numbers compare exactly)."""
    if type(left) is not type(right):
        return False
    match left:
        case GulfOfMexicoNumber():
            assert isinstance(right, GulfOfMexicoNumber)
            return abs(left.value - right.value) < FLOAT_TO_INT_PREC
        case GulfOfMexicoString():
            assert isinstance(right, GulfOfMexicoString)
            return left.value == right.value
        case GulfOfMexicoBoolean():
            assert isinstance(right, GulfOfMexicoBoolean)
            return left.value == right.value
        case GulfOfMexicoUndefined():
            return True
        case GulfOfMexicoList():
            assert isinstance(right, GulfOfMexicoList)
            return len(left.values) == len(right.values) and all(
                values_equal(a, b) for a, b in zip(left.values, right.values)
            )
        case GulfOfMexicoMap():
            assert isinstance(right, GulfOfMexicoMap)
            return left.self_dict.keys() == right.self_dict.keys() and all(
                values_equal(left.self_dict[k], right.self_dict[k]) for k in left.self_dict
            )
    return left is right


def _sort_key(value: GulfOfMexicoValue) -> tuple[int, float, str]:
    match value:
        case GulfOfMexicoNumber():
            return (0, float(value.value), "")
        case GulfOfMexicoString():
            return (1, 0.0, value.value)
        case GulfOfMexicoBoolean():
            return (2, 0.0 if value.value is None else float(bool(value.value)), "")
    return (3, 0.0, db_to_string(value).value)


# ── list methods ────────────────────────────────────────────────────────

def db_list_index_of(self: GulfOfMexicoList, value: GulfOfMexicoValue) -> GulfOfMexicoValue:
    for real_index, item in enumerate(self.values):
        if values_equal(item, value):
            return GulfOfMexicoNumber(real_index - 1)
    return GulfOfMexicoUndefined()


def db_list_contains(self: GulfOfMexicoList, value: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return GulfOfMexicoBoolean(any(values_equal(item, value) for item in self.values))


def db_list_slice(
    self: GulfOfMexicoList, start: GulfOfMexicoValue, end: GulfOfMexicoValue
) -> GulfOfMexicoList:
    if not isinstance(start, GulfOfMexicoNumber) or not isinstance(end, GulfOfMexicoNumber):
        raise NonFormattedError("slice() expects two numeric indices.")
    if not is_int(start.value) or not is_int(end.value):
        raise NonFormattedError("slice() expects integer indices.")
    last = len(self.values) - 2
    first_index = max(-1, min(round(start.value), last))
    last_index = max(first_index, min(round(end.value), last))
    return GulfOfMexicoList(
        list(self.values[first_index + 1 : last_index + 2])
    )


def db_list_join(self: GulfOfMexicoList, separator: GulfOfMexicoValue | None = None) -> GulfOfMexicoString:
    sep = "" if separator is None else db_to_string(separator).value
    return GulfOfMexicoString(sep.join(db_to_string(item).value for item in self.values))


def db_list_insert(
    self: GulfOfMexicoList, index: GulfOfMexicoValue, value: GulfOfMexicoValue
) -> None:
    if not isinstance(index, GulfOfMexicoNumber) or not is_int(index.value):
        raise NonFormattedError("insert() expects an integer index.")
    position = max(0, min(round(index.value) + 1, len(self.values)))
    self.values.insert(position, value)
    self._rebuild_indexer()
    self.create_namespace()


def db_list_sort(self: GulfOfMexicoList) -> None:
    self.values.sort(key=_sort_key)


def db_list_reverse(self: GulfOfMexicoList) -> None:
    self.values.reverse()
    self.create_namespace()


# ── string methods ──────────────────────────────────────────────────────

def db_str_split(self: GulfOfMexicoString, separator: GulfOfMexicoValue) -> GulfOfMexicoList:
    sep = db_to_string(separator).value
    if sep == "":
        parts = list(self.value)
    else:
        parts = self.value.split(sep)
    return GulfOfMexicoList([GulfOfMexicoString(part) for part in parts])


def db_str_upper(self: GulfOfMexicoString) -> GulfOfMexicoString:
    return GulfOfMexicoString(self.value.upper())


def db_str_lower(self: GulfOfMexicoString) -> GulfOfMexicoString:
    return GulfOfMexicoString(self.value.lower())


def db_str_trim(self: GulfOfMexicoString) -> GulfOfMexicoString:
    return GulfOfMexicoString(self.value.strip())


def db_str_replace(
    self: GulfOfMexicoString, old: GulfOfMexicoValue, new: GulfOfMexicoValue
) -> GulfOfMexicoString:
    return GulfOfMexicoString(
        self.value.replace(db_to_string(old).value, db_to_string(new).value)
    )


def db_str_contains(self: GulfOfMexicoString, part: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return GulfOfMexicoBoolean(db_to_string(part).value in self.value)


def db_str_starts_with(self: GulfOfMexicoString, part: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return GulfOfMexicoBoolean(self.value.startswith(db_to_string(part).value))


def db_str_ends_with(self: GulfOfMexicoString, part: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return GulfOfMexicoBoolean(self.value.endswith(db_to_string(part).value))


def db_str_index_of(self: GulfOfMexicoString, part: GulfOfMexicoValue) -> GulfOfMexicoValue:
    position = self.value.find(db_to_string(part).value)
    if position < 0:
        return GulfOfMexicoUndefined()
    return GulfOfMexicoNumber(position - 1)


# ── map methods ─────────────────────────────────────────────────────────

def map_key(value: GulfOfMexicoValue) -> Union[str, int, float]:
    """Normalise a map key the way indexing does."""
    if isinstance(value, (GulfOfMexicoString, GulfOfMexicoNumber)):
        return value.value
    raise NonFormattedError("Keys of a map must be an index or a number.")


def db_map_keys(self: GulfOfMexicoMap) -> GulfOfMexicoList:
    keys: list[GulfOfMexicoValue] = []
    for key in self.self_dict:
        keys.append(
            GulfOfMexicoString(key) if isinstance(key, str) else GulfOfMexicoNumber(key)
        )
    return GulfOfMexicoList(keys)


def db_map_values(self: GulfOfMexicoMap) -> GulfOfMexicoList:
    return GulfOfMexicoList(list(self.self_dict.values()))


def db_map_has(self: GulfOfMexicoMap, key: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return GulfOfMexicoBoolean(map_key(key) in self.self_dict)


def db_map_delete(self: GulfOfMexicoMap, key: GulfOfMexicoValue) -> None:
    self.self_dict.pop(map_key(key), None)
    self.create_namespace()


# Note: Consider metaclass approach for future extensibility
# class Value(metaclass=ABCMeta):   # Could allow for more objects without much complexity
#     @abstractmethod
#     def to_bool(self) -> Value: pass
#     @abstractmethod
#     def to_num(self) -> Value: pass
#     @abstractmethod
#     def to_str(self) -> Value: pass


class GulfOfMexicoValue:  # base class for shit
    pass


class GulfOfMexicoMutable(GulfOfMexicoValue):  # mutable values
    pass


class GulfOfMexicoIndexable(GulfOfMexicoValue, metaclass=ABCMeta):
    @abstractmethod
    def access_index(self, index: GulfOfMexicoValue) -> GulfOfMexicoValue:
        pass

    @abstractmethod
    def assign_index(self, index: GulfOfMexicoValue, val: GulfOfMexicoValue) -> None:
        pass


class GulfOfMexicoNamespaceable(GulfOfMexicoValue, metaclass=ABCMeta):
    namespace: dict[str, Union[Name, Variable]]


@dataclass
class GulfOfMexicoFunction(GulfOfMexicoValue):
    args: list[str]
    code: list[tuple[CodeStatement, ...]]
    is_async: bool


@dataclass
class BuiltinFunction(GulfOfMexicoValue):
    arg_count: int
    function: Callable
    modifies_caller: bool = False
    #: Instance this method belongs to, for read-only methods such as
    #: ``"abc".upper()``. The receiver is prepended to the arguments at call
    #: time, so the callee signature is ``(self, *args)``. Unlike
    #: ``modifies_caller`` this needs no write permission on the binding.
    receiver: GulfOfMexicoValue | None = field(default=None, compare=False, repr=False)


@dataclass
class GulfOfMexicoList(
    GulfOfMexicoIndexable,
    GulfOfMexicoNamespaceable,
    GulfOfMexicoMutable,
    GulfOfMexicoValue,
):
    values: list[GulfOfMexicoValue]
    indexer: dict[float, int] = field(init=False)  # used for converting the user decimal indecies to the real indecies
    namespace: dict[str, Union[Name, Variable]] = field(default_factory=dict, compare=False)

    def __post_init__(self):
        self.create_namespace(False)
        self.indexer = dict()
        # Initialize indexer with -1 based indexing per spec
        # User index -1 = first element (real 0), 0 = second (real 1), etc.
        list_len = len(self.values)
        for i in range(list_len):
            self.indexer[i - 1] = i  # user (i-1) → real i

    def _rebuild_indexer(self) -> None:
        """Recompute the -1 based index map after the element count changes.

        Mutations used to leave ``indexer`` stale, so a later valid index could
        point past the end of ``values`` or miss an element entirely.
        """
        self.indexer = {i - 1: i for i in range(len(self.values))}

    def create_namespace(self, is_update: bool = True) -> None:
        def method(name: str, arg_count: int, func: Callable) -> Name:
            return Name(name, BuiltinFunction(arg_count, func, receiver=self))

        if not is_update:
            self.namespace = {
                "push": Name("push", BuiltinFunction(2, db_list_push, True)),
                "pop": Name("pop", BuiltinFunction(2, db_list_pop, True)),
                "insert": Name("insert", BuiltinFunction(3, db_list_insert, True)),
                "sort": Name("sort", BuiltinFunction(1, db_list_sort, True)),
                "reverse": Name("reverse", BuiltinFunction(1, db_list_reverse, True)),
                "indexOf": method("indexOf", 2, db_list_index_of),
                "contains": method("contains", 2, db_list_contains),
                "slice": method("slice", 3, db_list_slice),
                "join": method("join", 2, db_list_join),
                "length": Name("length", GulfOfMexicoNumber(len(self.values))),
            }
        elif is_update:
            self.namespace |= {
                "length": Name("length", GulfOfMexicoNumber(len(self.values))),
            }

    def access_index(self, index: GulfOfMexicoValue) -> GulfOfMexicoValue:
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a list with a non-number value.")
        list_len = len(self.values)
        # -1 based: valid range is -1 to list_len - 2
        if not -1 <= index.value <= list_len - 2:
            raise NonFormattedError("Indexing out of list bounds.")
        elif index.value not in self.indexer:
            raise NonFormattedError("No value assigned to that index")  # if inbounds index doesnt have assigned val
        user_index = index.value
        realIndex = self.indexer.get(user_index)
        if realIndex is None:
            raise NonFormattedError("Index not found")
        return self.values[round(realIndex)]

    def assign_index(self, index: GulfOfMexicoValue, val: GulfOfMexicoValue) -> None:
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a list with a non-number value.")
        list_len = len(self.values)
        if index.value in self.indexer:
            # -1 based: valid range is -1 to list_len - 2
            if not -1 <= index.value <= list_len - 2:
                raise NonFormattedError("Indexing out of list bounds.")
            real_idx = self.indexer.get(index.value)
            if real_idx is None:
                raise NonFormattedError("Index not found")
            self.values[round(real_idx)] = val
        else:  # assign in the middle of the array (fractional indexing)
            if not -1 <= index.value <= list_len - 2:
                raise NonFormattedError("Indexing out of list bounds.")
            # Convert -1-based user index to real position: real = user + 1
            nearest_int_down = round(max((index.value + 2) // 1, 0))
            self.values[nearest_int_down:nearest_int_down] = [val]
            self.indexer[index.value] = nearest_int_down
            self.create_namespace()
            # all real indexes after the inserted item need 1 to be added to them
            for user_index in list(self.indexer.keys()):
                if user_index > index.value:
                    self.indexer[user_index] += 1


@dataclass(unsafe_hash=True)
class GulfOfMexicoNumber(GulfOfMexicoIndexable, GulfOfMexicoMutable, GulfOfMexicoValue):
    value: Union[int, float]

    def _get_self_str(self) -> str:
        return str(self.value).replace(".", "").replace("-", "")

    def access_index(self, index: GulfOfMexicoValue) -> GulfOfMexicoValue:
        self_val_str = self._get_self_str()
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a number with a non-number value.")
        if not is_int(index.value):
            raise NonFormattedError("Expected integer for number indexing.")
        elif not -1 <= index.value <= len(self_val_str) - 2:
            raise NonFormattedError("Indexing out of number bounds.")
        return GulfOfMexicoNumber(int(self_val_str[round(index.value) + 1]))

    def assign_index(self, index: GulfOfMexicoValue, val: GulfOfMexicoValue) -> None:
        self_val_str = self._get_self_str()
        if not is_int(self.value):
            raise NonFormattedError("Cannot assign into a non-integer number.")
        if self.value == 0:
            sign = 1
        else:
            sign = int(self.value / abs(self.value))
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a number with a non-number value.")
        if not isinstance(val, GulfOfMexicoNumber) or not is_int(val.value) or not 0 <= val.value <= 9:
            raise NonFormattedError("Cannot assign into a number with a non-integer value.")
        if is_int(index.value):
            if not -1 <= index.value <= len(self_val_str) - 2:
                raise NonFormattedError("Indexing out of number bounds.")
            index_num = round(index.value) + 1
            self.value = sign * int(self_val_str[:index_num] + str(round(val.value)) + self_val_str[index_num + 1:])
        else:  # assign in the middle of the array
            index_num = round(max((index.value + 2) // 1, 0))
            self.value = sign * int(self_val_str[:index_num] + str(round(val.value)) + self_val_str[index_num:])


@dataclass(unsafe_hash=True)
class GulfOfMexicoString(
    GulfOfMexicoIndexable,
    GulfOfMexicoNamespaceable,
    GulfOfMexicoMutable,
    GulfOfMexicoValue,
):
    value: str = field(hash=True)
    indexer: dict[float, tuple] = field(
        init=False, hash=False
    )  # used for converting the user decimal indecies to the real indecies
    # tuple stores the real index in the first slot and any extra characters in the second
    namespace: dict[str, Union[Name, Variable]] = field(
        default_factory=dict, hash=False, compare=False
    )

    def __post_init__(self):
        self.create_namespace(False)
        self.indexer = dict()
        for index in range(len(self.value)):
            self.indexer[index - 1] = (index - 1, "")

    def _rebuild_indexer(self) -> None:
        """Recompute the -1 based index map after the string changes length."""
        self.indexer = {index - 1: (index - 1, "") for index in range(len(self.value))}

    def create_namespace(self, is_update: bool = True):
        def method(name: str, arg_count: int, func: Callable) -> Name:
            return Name(name, BuiltinFunction(arg_count, func, receiver=self))

        if not is_update:
            self.namespace |= {
                "push": Name("push", BuiltinFunction(2, db_str_push, True)),
                "pop": Name("pop", BuiltinFunction(2, db_str_pop, True)),
                "split": method("split", 2, db_str_split),
                "upper": method("upper", 1, db_str_upper),
                "lower": method("lower", 1, db_str_lower),
                "trim": method("trim", 1, db_str_trim),
                "replace": method("replace", 3, db_str_replace),
                "contains": method("contains", 2, db_str_contains),
                "startsWith": method("startsWith", 2, db_str_starts_with),
                "endsWith": method("endsWith", 2, db_str_ends_with),
                "indexOf": method("indexOf", 2, db_str_index_of),
                "length": Name("length", GulfOfMexicoNumber(len(self.value))),
            }
        else:
            self.namespace["length"] = Name("length", GulfOfMexicoNumber(len(self.value)))

    def access_index(self, index: GulfOfMexicoValue) -> GulfOfMexicoValue:
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a string with a non-number value.")
        # Note: fractional indices are intentionally permitted for assignment
        # (insertion between characters); for access the index must refer to a
        # previously assigned position (checked against self.indexer below).
        if not -1 <= index.value <= len(self.value) - 2:
            raise NonFormattedError("Indexing out of string bounds.")
        elif index.value not in self.indexer:
            raise NonFormattedError("No value assigned to that index")  # if inbounds index doesnt have assigned val
        user_index = index.value
        index_data = self.indexer[user_index]
        real_index = index_data[0]
        extra_characters = index_data[1]
        return GulfOfMexicoString(self.value[real_index + 1] + extra_characters)

    def assign_index(self, index: GulfOfMexicoValue, val: GulfOfMexicoValue) -> None:
        if not isinstance(index, GulfOfMexicoNumber):
            raise NonFormattedError("Cannot index a string with a non-number value.")
        val_str = db_to_string(val).value
        if index.value in self.indexer:
            # # add, when modifying, reduce user indexes by the length of the replaced index's extra characters
            indexer_data = self.indexer[index.value]
            index_num = indexer_data[0] + 1
            excess_length = len(indexer_data[1])
            self.value = self.value[:index_num] + val_str + self.value[index_num + excess_length + 1:]
            if len(val_str) > 1:
                indexer_data = (indexer_data[0], val_str[:-1])
            else:
                indexer_data = (indexer_data[0], "")
            self.indexer[index.value] = indexer_data
            # Net shift = len(val_str) - (excess_length + 1); subsequent real indices must reflect this.
            adjustment = len(val_str) - excess_length - 1
            for user_index in list(self.indexer.keys()):
                if user_index > index.value:
                    indexer_data = self.indexer[user_index]
                    self.indexer[user_index] = (indexer_data[0] + adjustment, indexer_data[1])
            self.create_namespace()

        else:  # assign in the middle of the array
            if not -1 <= index.value <= len(self.value) - 2:
                raise NonFormattedError("Indexing out of string bounds.")
            index_num = round(max((index.value + 2) // 1, 0))
            self.value = self.value[:index_num] + val_str + self.value[index_num:]
            if len(val_str) > 1:
                indexer_data = (index_num - 1, val_str[1:])
            else:
                indexer_data = (index_num - 1, "")
            self.indexer[index.value] = indexer_data
            for user_index in list(self.indexer.keys()):
                if user_index > index.value:
                    indexer_data = self.indexer[user_index]
                    self.indexer[user_index] = (indexer_data[0] + len(val_str), indexer_data[1])
            self.create_namespace()


@dataclass
class GulfOfMexicoBoolean(GulfOfMexicoValue):
    value: Optional[bool]  # none represents maybe?


@dataclass
class GulfOfMexicoUndefined(GulfOfMexicoValue):
    pass


@dataclass
class GulfOfMexicoSpecialBlankValue(GulfOfMexicoValue):
    pass


@dataclass
class GulfOfMexicoObject(GulfOfMexicoNamespaceable, GulfOfMexicoValue):
    class_name: str
    namespace: dict[str, Union[Name, Variable]] = field(default_factory=dict)
    # Identity of the class declaration that produced this object/instance.
    # Nested classes with the same name get distinct ids, so the
    # one-instance-per-class rule is scoped to the declaration.
    class_id: int = 0


@dataclass(unsafe_hash=True)
class GulfOfMexicoPendingInit(GulfOfMexicoValue):
    """Wrapper for newly created object with pending init call."""

    instance: GulfOfMexicoObject
    init_args: tuple[GulfOfMexicoValue, ...]


@dataclass
class GulfOfMexicoMap(GulfOfMexicoIndexable, GulfOfMexicoNamespaceable, GulfOfMexicoValue):
    self_dict: dict[Union[int, float, str], GulfOfMexicoValue]
    namespace: dict[str, Union[Name, Variable]] = field(
        default_factory=dict, hash=False, compare=False
    )

    def __post_init__(self) -> None:
        self.create_namespace()

    def create_namespace(self, is_update: bool = True) -> None:
        def method(name: str, arg_count: int, func: Callable) -> Name:
            return Name(name, BuiltinFunction(arg_count, func, receiver=self))

        self.namespace = {
            "keys": method("keys", 1, db_map_keys),
            "values": method("values", 1, db_map_values),
            "has": method("has", 2, db_map_has),
            "delete": Name("delete", BuiltinFunction(2, db_map_delete, True)),
            "length": Name("length", GulfOfMexicoNumber(len(self.self_dict))),
        }

    def access_index(self, index: GulfOfMexicoValue) -> GulfOfMexicoValue:
        if not isinstance(index, (GulfOfMexicoString, GulfOfMexicoNumber)):
            raise NonFormattedError("Keys of a map must be an index or a number.")
        if index.value not in self.self_dict:
            raise NonFormattedError(f"Key '{index.value}' not found in map.")
        return self.self_dict[index.value]

    def assign_index(self, index: GulfOfMexicoValue, val: GulfOfMexicoValue) -> None:
        if not isinstance(index, (GulfOfMexicoString, GulfOfMexicoNumber)):
            raise NonFormattedError("Keys of a map must be an index or a number.")
        self.self_dict[index.value] = val
        self.create_namespace()


@dataclass
class GulfOfMexicoKeyword(GulfOfMexicoValue):
    value: str


@dataclass
class GulfOfMexicoPromise(GulfOfMexicoValue):
    value: Optional[GulfOfMexicoValue]


@dataclass
class Name:
    name: str
    value: GulfOfMexicoValue


@dataclass
class VariableLifetime:
    value: GulfOfMexicoValue
    lines_left: int
    confidence: int
    can_be_reset: bool
    can_edit_value: bool
    creation_time: float = field(default_factory=time.time)
    is_temporal: bool = False
    temporal_duration: float = 0.0


@dataclass
class Variable:
    name: str
    lifetimes: list[VariableLifetime]
    prev_values: list[GulfOfMexicoValue]

    def __init__(
        self,
        name: str,
        lifetimes: list[VariableLifetime],
        prev_values: list[GulfOfMexicoValue],
    ):
        self.name = name
        self.lifetimes = lifetimes
        self.prev_values = prev_values

    @property
    def can_be_reset(self) -> bool:
        if self.lifetimes:
            return self.lifetimes[0].can_be_reset
        raise NonFormattedError("Variable is undefined.")

    @property
    def can_edit_value(self) -> bool:
        if self.lifetimes:
            return self.lifetimes[0].can_edit_value
        raise NonFormattedError("Variable is undefined.")

    def add_lifetime(
        self,
        value: GulfOfMexicoValue,
        confidence: int,
        duration: int,
        can_be_reset: bool,
        can_edit_value: bool,
        is_temporal: bool = False,
        temporal_duration: float = 0.0,
    ) -> None:
        # Insert sorted by *descending* confidence so lifetimes[0] is the
        # highest-priority value (more !'s = higher priority per spec).
        new_lt = VariableLifetime(
            value,
            duration,
            confidence,
            can_be_reset,
            can_edit_value,
            is_temporal=is_temporal,
            temporal_duration=temporal_duration,
        )
        inserted = False
        for i in range(len(self.lifetimes)):
            if confidence >= self.lifetimes[i].confidence:
                if i == 0:
                    self.prev_values.append(self.value)
                self.lifetimes.insert(i, new_lt)
                inserted = True
                break
        if not inserted:
            self.lifetimes.append(new_lt)

    def clear_outdated_lifetimes(self) -> None:
        remove_indeces = []
        current_time = time.time()
        for i, lt in enumerate(self.lifetimes):
            if lt.lines_left == 0 or (lt.is_temporal and current_time - lt.creation_time >= lt.temporal_duration):
                remove_indeces.append(i)
        for i in reversed(remove_indeces):
            del self.lifetimes[i]

    @property
    def value(self) -> GulfOfMexicoValue:
        if self.lifetimes:
            return self.lifetimes[0].value
        raise NonFormattedError("Variable is undefined.")


def all_function_keywords() -> list[str]:
    # this code boutta be crazy
    # i refuse to use the builtin combinations
    keywords = set()
    for f_ in range(2):
        for u_ in range(2):
            for n_ in range(2):
                for c_ in range(2):
                    for t_ in range(2):
                        for i_ in range(2):
                            for o_ in range(2):
                                for n2_ in range(2):
                                    kw = "" .join(
                                        [
                                            ch * flag
                                            for ch, flag in zip(
                                                "function",
                                                [f_, u_, n_, c_, t_, i_, o_, n2_],
                                            )
                                        ]
                                    ) or "fn"
                                    keywords.add(kw)
    return list(keywords)


FUNCTION_KEYWORDS = all_function_keywords()
_KEYWORD_LIST = [
    "class",
    "className",
    "after",
    "const",
    "var",
    "when",
    "if",
    "else",
    "async",
    "return",
    "delete",
    "await",
    "previous",
    "next",
    "reverse",
    "export",
    "import",
    "to",
] + FUNCTION_KEYWORDS

KEYWORDS = {
    kw: Name(kw, GulfOfMexicoKeyword(kw))
    for kw in _KEYWORD_LIST
}


def db_identity(val: GulfOfMexicoValue) -> GulfOfMexicoValue:
    return val


def db_new(val: GulfOfMexicoValue, *args: GulfOfMexicoValue) -> GulfOfMexicoValue:
    """Instantiate a new object from a class object.

    If the input is a GulfOfMexicoObject (class), create a fresh instance with
    the same class_name and a deep-copied namespace so instances don't share
    mutable state. If additional arguments are provided and an 'init' method
    exists, returns a PendingInit wrapper for the interpreter to process.
    Otherwise, behave like identity.
    """
    from copy import deepcopy

    if isinstance(val, GulfOfMexicoObject):
        # Deep copy the namespace entries into a brand new object
        new_namespace: dict[str, Union[Name, Variable]] = {}
        for key, entry in val.namespace.items():
            if isinstance(entry, Variable):
                # Copy current lifetime value and preserve permissions/confidence
                if not entry.lifetimes:
                    continue
                top = entry.lifetimes[0]
                copied_value = deepcopy(top.value)
                new_var = Variable(key, [], [])
                new_var.add_lifetime(
                    copied_value,
                    top.confidence,
                    100000000000,  # effectively infinite
                    entry.can_be_reset,
                    entry.can_edit_value,
                )
                new_namespace[key] = new_var
            elif isinstance(entry, Name):
                new_namespace[key] = Name(key, deepcopy(entry.value))

        instance = GulfOfMexicoObject(val.class_name, new_namespace, val.class_id)

        # If args provided and init exists, return pending init wrapper
        if args and "init" in new_namespace:
            return GulfOfMexicoPendingInit(instance, args)

        return instance

    # Fallback to identity for non-class values
    return val


def db_map() -> GulfOfMexicoMap:
    return GulfOfMexicoMap({})


def db_to_boolean(val: GulfOfMexicoValue) -> GulfOfMexicoBoolean:
    return_bool = None
    match val:
        case GulfOfMexicoString():
            return_bool = bool(val.value)
        case GulfOfMexicoNumber():
            if abs(val.value) < FLOAT_TO_INT_PREC:
                return_bool = False
            elif abs(val.value - 1) < FLOAT_TO_INT_PREC:
                return_bool = True
            else:
                return_bool = None
        case GulfOfMexicoList():
            return_bool = bool(val.values)
        case GulfOfMexicoMap():
            return_bool = bool(val.self_dict)
        case GulfOfMexicoBoolean():
            return_bool = val.value
        case GulfOfMexicoUndefined():
            return_bool = False
        case GulfOfMexicoFunction() | GulfOfMexicoObject() | GulfOfMexicoKeyword():
            return_bool = None  # maybe for these cause im mischevious
    return GulfOfMexicoBoolean(return_bool)


def db_to_string(val: GulfOfMexicoValue) -> GulfOfMexicoString:
    return_string = str(val)
    match val:
        case GulfOfMexicoString():
            return_string = val.value
        case GulfOfMexicoList():
            return_string = f"[{', '.join([db_to_string(v).value for v in val.values])}]"
        case GulfOfMexicoBoolean():
            return_string = "true" if val.value else "maybe" if val.value is None else "false"
        case GulfOfMexicoNumber():
            return_string = str(val.value)
        case GulfOfMexicoFunction():
            return_string = f"<function ({', '.join(val.args)})>"
        case GulfOfMexicoObject():
            return_string = f"<object {val.class_name}>"
        case GulfOfMexicoUndefined():
            return_string = "undefined"
        case GulfOfMexicoKeyword():
            return_string = val.value
        case GulfOfMexicoMap():
            return_string = f'{{{", ".join([f"{k}: {db_to_string(v).value}" for k, v in val.self_dict.items()])}}}'
        case GulfOfMexicoPromise():
            return_string = (
                "undefined" if val.value is None else db_to_string(val.value).value
            )
    return GulfOfMexicoString(return_string)


# Buffer for debug messages. We collect debug-related messages here and only
# flush them to stderr when an unexpected error occurs (or when the
# GULFOFMEXICO_DEBUG env var is explicitly set).
_DEBUG_LOGS: list[str] = []


def db_print(*vals: GulfOfMexicoValue) -> None:
    """Primary print function exposed to GOM programs.

    This prints program output to stdout immediately. Debug metadata that was
    previously written to stderr (the "[DB_PRINT] ..." lines) is now buffered
    in `_DEBUG_LOGS`. The buffer is flushed to stderr only when an error
    occurs or when the environment variable `GULFOFMEXICO_DEBUG` is set.
    """
    import os
    import sys

    output = " ".join([db_to_string(v).value for v in vals])
    print(output)
    sys.stdout.flush()

    # Prepare debug entry
    debug_entry = f"[DB_PRINT] Called with: {repr(output)}"

    # If explicit debug mode is enabled, write immediately. Otherwise buffer.
    if os.environ.get("GULFOFMEXICO_DEBUG"):
        sys.stderr.write(debug_entry + "\n")
        sys.stderr.flush()
    else:
        _DEBUG_LOGS.append(debug_entry)


def flush_debug_logs() -> None:
    """Flush buffered debug messages to stderr.

    Called by the interpreter when an exception occurs so the developer can see
    the recent internal debug lines that led up to the failure.
    """
    import sys

    if not _DEBUG_LOGS:
        return

    # If the user explicitly asked for debug, we may have already written lines.
    # Still write any buffered messages to stderr for completeness.
    for entry in _DEBUG_LOGS:
        sys.stderr.write(entry + "\n")
    sys.stderr.flush()
    _DEBUG_LOGS.clear()


def db_to_number(val: GulfOfMexicoValue) -> GulfOfMexicoNumber:
    return_number: int | float = 0
    match val:
        case GulfOfMexicoNumber():
            return_number = val.value
        case GulfOfMexicoString():
            try:
                return_number = float(val.value)
            except ValueError as exc:
                raise NonFormattedError(f"Cannot convert string '{val.value}' to a number.") from exc
        case GulfOfMexicoUndefined():
            return_number = 0
        case GulfOfMexicoBoolean():
            return_number = int(val.value is not None and val.value) + (val.value is None) * 0.5
        case GulfOfMexicoList():
            if val.values:
                raise NonFormattedError("Cannot turn a non-empty list into a number.")
            return_number = 0
        case GulfOfMexicoMap():
            if val.self_dict:
                raise NonFormattedError("Cannot turn a non-empty map into a number.")
            return_number = 0
        case _:
            raise NonFormattedError(f"Cannot turn type {type(val).__name__} into a number.")
    return GulfOfMexicoNumber(return_number)


def db_signal(starting_value: GulfOfMexicoValue) -> GulfOfMexicoValue:
    obj = Name("", starting_value)

    def signal_func(*args: GulfOfMexicoValue) -> Optional[GulfOfMexicoValue]:
        nonlocal obj
        if not args or isinstance(args[0], GulfOfMexicoSpecialBlankValue):
            return obj.value
        else:
            obj.value = args[0]
            return None

    return BuiltinFunction(-1, signal_func)


def db_sleep(t: GulfOfMexicoValue) -> None:
    if not isinstance(t, GulfOfMexicoNumber):
        raise NonFormattedError("'sleep' function requires numerical input.")
    sleep(max(0.0, t.value) / 1000.0)


def db_read(prompt: GulfOfMexicoValue | None = None) -> GulfOfMexicoString:
    """Read a line from stdin with an optional prompt per spec."""
    if prompt is None or isinstance(prompt, GulfOfMexicoSpecialBlankValue):
        prompt_str = ""
    elif not isinstance(prompt, GulfOfMexicoString):
        raise NonFormattedError("'read' function requires argument to be a string")
    else:
        prompt_str = prompt.value
    try:
        result = input(prompt_str)
    except EOFError:
        result = ""
    return GulfOfMexicoString(result)


def db_readfile(path: GulfOfMexicoValue) -> GulfOfMexicoString:
    """Read contents of a file and return as a string."""
    if not isinstance(path, GulfOfMexicoString):
        raise NonFormattedError("'readfile' function requires argument to be a string")
    try:
        with open(path.value, encoding="utf-8") as f:
            s = f.read()
    except FileNotFoundError as exc:
        raise NonFormattedError(f"File not found: '{path.value}'") from exc
    except PermissionError as exc:
        raise NonFormattedError(f"Permission denied: '{path.value}'") from exc
    except OSError as exc:
        raise NonFormattedError(f"Error reading file '{path.value}': {exc}") from exc
    return GulfOfMexicoString(s)


def db_regex_match(arg: GulfOfMexicoString) -> GulfOfMexicoBoolean:
    if not isinstance(arg, GulfOfMexicoString):
        raise NonFormattedError("regex_match requires pattern,string")

    parts = arg.value.split(",", 1)
    if len(parts) != 2:
        raise NonFormattedError("regex_match requires pattern,string")

    pattern, string = parts
    import re

    try:
        return GulfOfMexicoBoolean(bool(re.search(pattern, string)))
    except re.error as e:
        raise NonFormattedError(f"Invalid regex pattern: {e}") from e


def db_regex_findall(arg: GulfOfMexicoString) -> GulfOfMexicoList:
    if not isinstance(arg, GulfOfMexicoString):
        raise NonFormattedError("regex_findall requires pattern,string")

    parts = arg.value.split(",", 1)
    if len(parts) != 2:
        raise NonFormattedError("regex_findall requires pattern,string")

    pattern, string = parts
    import re

    try:
        matches = re.findall(pattern, string)
        return GulfOfMexicoList([GulfOfMexicoString(match) for match in matches])
    except re.error as e:
        raise NonFormattedError(f"Invalid regex pattern: {e}") from e


def db_regex_replace(arg: GulfOfMexicoString) -> GulfOfMexicoString:
    if not isinstance(arg, GulfOfMexicoString):
        raise NonFormattedError("regex_replace: pattern,replacement,string")

    parts = arg.value.split(",", 2)
    if len(parts) != 3:
        raise NonFormattedError("regex_replace: pattern,replacement,string")

    pattern, replacement, string = parts
    import re

    try:
        result = re.sub(pattern, replacement, string)
        return GulfOfMexicoString(result)
    except re.error as e:
        raise NonFormattedError(f"Invalid regex pattern: {e}") from e


def db_write(path: GulfOfMexicoValue, content: GulfOfMexicoValue) -> None:
    if not isinstance(path, GulfOfMexicoString):
        raise NonFormattedError("'write' requires path to be a string")
    content_str = db_to_string(content).value
    try:
        with open(path.value, "w", encoding="utf-8") as f:
            f.write(content_str)
    except PermissionError as exc:
        raise NonFormattedError(f"Permission denied: '{path.value}'") from exc
    except OSError as exc:
        raise NonFormattedError(f"Error writing file '{path.value}': {exc}") from exc


def db_exit() -> None:
    import sys as _sys  # pylint: disable=import-outside-toplevel
    _sys.exit()


def __number_function_maker(num: int) -> BuiltinFunction:
    def the_func(n: GulfOfMexicoNumber) -> GulfOfMexicoNumber:
        nonlocal num
        if not isinstance(n, GulfOfMexicoNumber):
            raise NonFormattedError(f"Expected a number in the ones digit. Instead received a " f"{type(n).__name__}")
        return GulfOfMexicoNumber(num + n.value)

    return BuiltinFunction(1, the_func)


def __number_function_maker_mult(multiplier: int) -> BuiltinFunction:
    def the_func(n: GulfOfMexicoNumber) -> GulfOfMexicoNumber:
        if not isinstance(n, GulfOfMexicoNumber):
            raise NonFormattedError(f"Expected a number. Instead received a {type(n).__name__}")
        return GulfOfMexicoNumber(n.value * multiplier)

    return BuiltinFunction(1, the_func)


# Date.now() support
class DateObject:
    """Provides Date.now() functionality per spec."""
    _time_offset: float = 0.0

    @classmethod
    def now(cls) -> GulfOfMexicoNumber:
        return GulfOfMexicoNumber(int(time.time() * 1000) + int(cls._time_offset))

    @classmethod
    def set_offset(cls, offset: float) -> None:
        cls._time_offset = offset


def db_date_now() -> GulfOfMexicoNumber:
    return DateObject.now()


# Create a Date object with now() method
_date_obj = GulfOfMexicoObject("Date", {})
_date_obj.namespace["now"] = Name("now", BuiltinFunction(0, db_date_now))


# ---------------------------------------------------------------------------
# Math function helpers
# ---------------------------------------------------------------------------

def _math_unary(n: GulfOfMexicoValue, fn: Callable) -> GulfOfMexicoNumber:
    if not isinstance(n, GulfOfMexicoNumber):
        raise NonFormattedError(f"Expected a number, got {type(n).__name__}")
    try:
        return GulfOfMexicoNumber(fn(n.value))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        raise NonFormattedError(f"Cannot compute that: {exc}") from exc


def _math_binary(a: GulfOfMexicoValue, b: GulfOfMexicoValue, fn: Callable) -> GulfOfMexicoNumber:
    if not isinstance(a, GulfOfMexicoNumber) or not isinstance(b, GulfOfMexicoNumber):
        raise NonFormattedError("Expected numbers for math function")
    try:
        return GulfOfMexicoNumber(fn(a.value, b.value))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        raise NonFormattedError(f"Cannot compute that: {exc}") from exc


BUILTIN_FUNCTION_KEYWORDS = {
    "new": Name("new", BuiltinFunction(-1, db_new)),  # Variadic - accepts class + optional init args
    "current": Name("current", BuiltinFunction(1, db_identity)),
    "Map": Name("Map", BuiltinFunction(0, db_map)),
    "Boolean": Name("Boolean", BuiltinFunction(1, db_to_boolean)),
    "String": Name("String", BuiltinFunction(1, db_to_string)),
    "print": Name("print", BuiltinFunction(-1, db_print)),
    "exit": Name("exit", BuiltinFunction(0, db_exit)),
    "Number": Name("Number", BuiltinFunction(1, db_to_number)),
    "use": Name("use", BuiltinFunction(1, db_signal)),
    "sleep": Name("sleep", BuiltinFunction(1, db_sleep)),
    "read": Name("read", BuiltinFunction(-1, db_read)),
    "readfile": Name("readfile", BuiltinFunction(1, db_readfile)),
    "write": Name("write", BuiltinFunction(2, db_write)),
    "regex_match": Name("regex_match", BuiltinFunction(1, db_regex_match)),
    "regex_findall": Name("regex_findall", BuiltinFunction(1, db_regex_findall)),
    "regex_replace": Name("regex_replace", BuiltinFunction(1, db_regex_replace)),
    # Math functions per spec
    "abs": Name("abs", BuiltinFunction(1, lambda n: _math_unary(n, abs))),
    "floor": Name("floor", BuiltinFunction(1, lambda n: _math_unary(n, _math.floor))),
    "ceil": Name("ceil", BuiltinFunction(1, lambda n: _math_unary(n, _math.ceil))),
    "round": Name("round", BuiltinFunction(1, lambda n: _math_unary(n, round))),
    "sqrt": Name("sqrt", BuiltinFunction(1, lambda n: _math_unary(n, _math.sqrt))),
    "sin": Name("sin", BuiltinFunction(1, lambda n: _math_unary(n, _math.sin))),
    "cos": Name("cos", BuiltinFunction(1, lambda n: _math_unary(n, _math.cos))),
    "tan": Name("tan", BuiltinFunction(1, lambda n: _math_unary(n, _math.tan))),
    "log": Name("log", BuiltinFunction(1, lambda n: _math_unary(n, _math.log))),
    "exp": Name("exp", BuiltinFunction(1, lambda n: _math_unary(n, _math.exp))),
    "degrees": Name("degrees", BuiltinFunction(1, lambda n: _math_unary(n, _math.degrees))),
    "radians": Name("radians", BuiltinFunction(1, lambda n: _math_unary(n, _math.radians))),
    "pow": Name("pow", BuiltinFunction(2, lambda a, b: _math_binary(a, b, lambda x, y: x ** y))),
    "min": Name("min", BuiltinFunction(2, lambda a, b: _math_binary(a, b, min))),
    "max": Name("max", BuiltinFunction(2, lambda a, b: _math_binary(a, b, max))),
    "random": Name("random", BuiltinFunction(0, lambda: GulfOfMexicoNumber(_random.random()))),
    "randomInt": Name(
        "randomInt",
        BuiltinFunction(2, lambda a, b: _math_binary(
            a, b, lambda x, y: _random.randint(int(x), int(y))
        )),
    ),
}
BUILTIN_VALUE_KEYWORDS = {
    "true": Name("true", GulfOfMexicoBoolean(True)),
    "maybe": Name("maybe", GulfOfMexicoBoolean(None)),
    "false": Name("false", GulfOfMexicoBoolean(False)),
    "undefined": Name("undefined", GulfOfMexicoUndefined()),
    "": Name("", GulfOfMexicoSpecialBlankValue()),
    "Date": Name("Date", _date_obj),
    "noop": Name("noop", GulfOfMexicoString("noop")),  # per spec: noop is just a string taking up a line
}
NUMBER_NAME_KEYWORDS = {
    name: Name(name, GulfOfMexicoNumber(num))
    for num, name in enumerate(
        [
            "zero",
            "one",
            "two",
            "three",
            "four",
            "five",
            "six",
            "seven",
            "eight",
            "nine",
            "ten",
            "eleven",
            "twelve",
            "thirteen",
            "fourteen",
            "fifteen",
            "sixteen",
            "seventeen",
            "eighteen",
            "nineteen",
        ]
    )
} | {
    name: Name(name, __number_function_maker(num))
    for num, name in zip(
        range(20, 100, 10),
        ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"],
    )
} | {
    # Multiplier names as functions: hundred(5) = 500, thousand(2) = 2000
    "hundred": Name("hundred", __number_function_maker_mult(100)),
    "thousand": Name("thousand", __number_function_maker_mult(1000)),
    "million": Name("million", __number_function_maker_mult(1000000)),
    # Fraction names per spec ("Gulf of Mexico proudly supports fractions!")
    "half": Name("half", GulfOfMexicoNumber(0.5)),
    "third": Name("third", GulfOfMexicoNumber(1 / 3)),
    "quarter": Name("quarter", GulfOfMexicoNumber(0.25)),
}  # this is so cursed

KEYWORDS |= BUILTIN_FUNCTION_KEYWORDS | BUILTIN_VALUE_KEYWORDS | NUMBER_NAME_KEYWORDS
