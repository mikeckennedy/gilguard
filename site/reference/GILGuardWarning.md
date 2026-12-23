# GILGuardWarning

Emitted instead of raising when the action is `warn`.

Usage

[Source](https://github.com/mikeckennedy/gilguard/blob/main/src/gilguard/__init__.py#L247-L253)

``` python
GILGuardWarning()
```

The warning message is the same formatted report that [GILEnabledError](../reference/GILEnabledError.md#gilguard.GILEnabledError) carries. It subclasses `RuntimeWarning`, so you can filter it, log it or capture it like any other warning.
