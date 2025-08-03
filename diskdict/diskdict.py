import os
import pickle
import ast
from typing import Any, Iterator, Tuple, Optional, Union

from deeputil import Dummy
import plyvel

DUMMY_LOG = Dummy()

# export DISKDICT_DATADIR_PATH=='/home/usr/diskdict_dir_path'
DATA_FILE = os.environ.get("DISKDICT_DATADIR_PATH", "/tmp")


class DiskDict(object):
    """A dictionary-like interface for persistent storage on disk using LevelDB."""

    def __init__(
        self,
        path: str,
        create_if_missing: bool = True,
        error_if_exists: bool = False,
        paranoid_checks: Optional[bool] = None,
        write_buffer_size: Optional[int] = None,
        max_open_files: Optional[int] = None,
        lru_cache_size: Optional[int] = None,
        block_size: Optional[int] = None,
        block_restart_interval: Optional[int] = None,
        max_file_size: Optional[int] = None,
        compression: str = "snappy",
        bloom_filter_bits: int = 0,
        comparator: Optional[Any] = None,
        comparator_name: Optional[str] = None,
        log: Any = DUMMY_LOG,
    ) -> None:
        """
        Ref: https://plyvel.readthedocs.io/en/latest/api.html#DB.__init__
        >>> dd = DiskDict(DATA_FILE)
        >>> dd['deepcompute'] = 1
        """

        self._path = path
        self.log = log
        self._f = plyvel.DB(
            path,
            create_if_missing=create_if_missing,
            error_if_exists=error_if_exists,
            paranoid_checks=paranoid_checks,
            write_buffer_size=write_buffer_size,
            max_open_files=max_open_files,
            lru_cache_size=lru_cache_size,
            block_size=block_size,
            block_restart_interval=block_restart_interval,
            max_file_size=max_file_size,
            compression=compression,
            bloom_filter_bits=bloom_filter_bits,
            comparator=comparator,
            comparator_name=comparator_name,
        )

    def _enckey(self, k: Any) -> bytes:
        return repr(k).encode("utf8")

    def _deckey(self, k: bytes) -> Any:
        try:
            return ast.literal_eval(k.decode("utf8"))
        except (ValueError, SyntaxError) as e:
            raise ValueError(f"Invalid key format: {k.decode('utf8')[:50]}...") from e

    def get(self, k: Any, default: Any = None) -> Any:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> print(dd.get('deepcompute'))
        1
        """

        k = self._enckey(k)
        v = self._f.get(k, None)
        if v is None:
            return default
        try:
            return pickle.loads(v)
        except (pickle.PickleError, EOFError) as e:
            raise ValueError(f"Failed to deserialize value for key: {k[:50]}...") from e

    def __getitem__(self, k: Any) -> Any:
        return self.get(k)

    def __setitem__(self, k: Any, v: Any) -> None:
        k = self._enckey(k)
        try:
            v = pickle.dumps(v)
            self._f.put(k, v)
        except (pickle.PickleError, TypeError) as e:
            raise ValueError(f"Failed to serialize value for key: {k[:50]}...") from e

    def __delitem__(self, k: Any) -> None:
        k = self._enckey(k)
        self._f.delete(k)

    def items(self) -> Iterator[Tuple[Any, Any]]:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> print(next(dd.items()))
        ('deepcompute', 1)
        """

        for k, v in self._f:
            try:
                yield self._deckey(k), pickle.loads(v)
            except (pickle.PickleError, EOFError, ValueError):
                # Skip corrupted entries
                continue

    def values(self) -> Iterator[Any]:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> print(next(dd.values()))
        1
        """

        for _, v in self._f:
            try:
                yield pickle.loads(v)
            except (pickle.PickleError, EOFError):
                # Skip corrupted entries
                continue

    def keys(self) -> Iterator[Any]:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> print(next(dd.keys()))
        deepcompute
        """

        for k, _ in self._f:
            try:
                yield self._deckey(k)
            except ValueError:
                # Skip corrupted entries
                continue

    def flush(self) -> None:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> dd.flush()
        """

        pass

    def close(self) -> None:
        """
        >>> dd = DiskDict(DATA_FILE)
        >>> dd.close()
        """

        if self._f is not None:
            self._f.close()
            self._f = None

    def __enter__(self) -> 'DiskDict':
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        self.close()
        return False

    def __len__(self) -> int:
        """Return the number of items in the dictionary."""
        count = 0
        for _ in self._f:
            count += 1
        return count
