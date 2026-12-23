# uninstall()

Stop guarding imports.

Usage

[Source](https://github.com/mikeckennedy/gilguard/blob/main/src/gilguard/__init__.py#L600-L625)

``` python
uninstall()
```

This removes gilguard's import hook and restores `warnings.showwarning`. Later imports can turn the GIL on without a report. Call [install()](../reference/install.md#gilguard.install) to start guarding again.

## Examples

``` python
import gilguard

gilguard.uninstall()
import legacy_thing  # unguarded: if this flips the GIL, nothing is reported

gilguard.install()
```
