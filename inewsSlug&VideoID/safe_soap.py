# safe_soap.py
from zeep.exceptions import Fault

class SoapEmptyBody(Exception):
    """Raised when a SOAP call succeeds but comes back with an empty body."""
    pass

def safe_call(func, func_name, *args, **kwargs):
    """
    Wrap a zeep Client.service call and translate certain Faults into SoapEmptyBody.
    """
    try:
        return func(*args, **kwargs)
    except Fault as e:
        # adjust this check depending on the exact faultcode/message your server returns
        if "Empty" in str(e) or "Unexpected" in str(e):
            raise SoapEmptyBody(f"{func_name} returned empty body")
        raise
