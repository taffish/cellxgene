"""Small runtime compatibility shims for the packaged CELLxGENE stack."""

import numpy as _np

if not hasattr(_np, "float_"):
    _np.float_ = _np.float64

try:
    import flask as _flask

    _original_make_response = _flask.make_response

    def _taffish_make_response(*args, **kwargs):
        if args and isinstance(args[0], bytearray):
            args = (bytes(args[0]), *args[1:])
        return _original_make_response(*args, **kwargs)

    _flask.make_response = _taffish_make_response
except Exception:
    pass
