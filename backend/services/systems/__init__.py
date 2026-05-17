from .ose import OSESystem
from .ose_advanced import OSEAdvancedSystem
from .dcc import DCCSystem
from .swn import SWNSystem
from .fgg import FGGSystem
from .ars import ARSSystem
from .osric import OSRICSystem

SYSTEMS: dict = {
    "ose":          OSESystem(),
    "ose_advanced": OSEAdvancedSystem(),
    "dcc":          DCCSystem(),
    "swn":          SWNSystem(),
    "fgg":          FGGSystem(),
    "ars":          ARSSystem(),
    "osric":        OSRICSystem(),
}


def get_system(system_id: str):
    sys = SYSTEMS.get(system_id)
    if sys is None:
        raise ValueError(f"Unknown system: {system_id!r}. Available: {list(SYSTEMS)}")
    return sys
