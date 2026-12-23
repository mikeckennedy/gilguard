# is_free_threaded_build()

Check whether this interpreter is a free-threaded build.

Usage

[Source](https://github.com/mikeckennedy/gilguard/blob/main/src/gilguard/__init__.py#L58-L79)

``` python
is_free_threaded_build()
```

A free-threaded build is one compiled with `--disable-gil`, usually installed as `python3.13t`, `python3.14t` and so on. This says nothing about whether the GIL is on right now; use [gil_enabled()](../reference/gil_enabled.md#gilguard.gil_enabled) for that.

## Returns

`bool`  
`True` on a free-threaded build, `False` on a standard build.

## Examples

``` python
import gilguard

if not gilguard.is_free_threaded_build():
    print('threads will not run Python code in parallel here')
```
