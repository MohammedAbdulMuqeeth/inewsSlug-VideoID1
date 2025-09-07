# connect_utils.py

import os
from contextlib import contextmanager

from dotenv import load_dotenv
import zeep

from safe_soap import safe_call, SoapEmptyBody

# ──────────────────────────────────────────────────────────────────────────────
# 1) Load your .env variables
load_dotenv()

# WSDL endpoints (override via .env if you like)
INEWS_WSDL_SYSTEM = os.getenv(
    "INEWS_WSDL_SYSTEM",
    "http://10.200.70.110:8080/inewswebservice/services/inewssystem?wsdl"
)
INEWS_WSDL_QUEUE = os.getenv(
    "INEWS_WSDL_QUEUE",
    "http://10.200.70.110:8080/inewswebservice/services/inewsqueue?wsdl"
)

# Credentials + server
INEWS_USERNAME = os.environ["INEWS_USERNAME"]
INEWS_PASSWORD = os.environ["INEWS_PASSWORD"]
INEWS_SERVER   = os.environ["INEWS_SERVER"]

# How many stories per batch (for inews_client.py)
MAX_BATCH = int(os.getenv("MAX_BATCH", "50"))
# ──────────────────────────────────────────────────────────────────────────────


@contextmanager
def inews_session():
    """
    Context manager to Connect → yield (system_client, queue_client) → Disconnect.
    Usage:
       with inews_session() as (sys_client, q_client):
           # … your calls …
    """
    # Create SOAP clients
    system_client = zeep.Client(INEWS_WSDL_SYSTEM)
    queue_client  = zeep.Client(INEWS_WSDL_QUEUE)

    # Connect (start session)
    try:
        safe_call(
            system_client.service.Connect,
            "Connect",
            Username=INEWS_USERNAME,
            Password=INEWS_PASSWORD,
            Servername=INEWS_SERVER
        )
    except SoapEmptyBody:
        # Some iNEWS versions return an empty body on success
        pass
    except Exception as e:
        raise RuntimeError(f"iNEWS Connect failed: {e}")

    try:
        # Yield a tuple so callers can unpack it:
        #   with inews_session() as (sys_client, q_client):
        yield system_client, queue_client

    finally:
        # Always clean up
        try:
            safe_call(system_client.service.Disconnect, "Disconnect")
        except Exception:
            # best effort only
            pass
