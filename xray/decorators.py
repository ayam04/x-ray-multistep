from functools import wraps
from typing import Callable
import inspect

_current_session = None


def set_current_session(session):
    global _current_session
    _current_session = session


def get_current_session():
    return _current_session


def xray_step(name: str):
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            session = get_current_session()
            if not session:
                return func(*args, **kwargs)
            
            sig = inspect.signature(func)
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            input_data = dict(bound.arguments)
            
            session.start_step(name, input_data)
            try:
                result = func(*args, **kwargs)
                if isinstance(result, dict):
                    session.set_output(result)
                else:
                    session.set_output({"result": result})
                return result
            finally:
                session.end_step()
        
        return wrapper
    return decorator
