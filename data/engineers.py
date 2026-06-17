from copy import deepcopy


ENGINEERS = [
    {
        "name": "Asha Raman",
        "specialties": ["Auth"],
        "capacity": 6,
        "current_load": 4,
        "timezone": "PT",
    },
    {
        "name": "Mateo Silva",
        "specialties": ["Billing"],
        "capacity": 5,
        "current_load": 3,
        "timezone": "ET",
    },
    {
        "name": "Imani Brooks",
        "specialties": ["Agent/Automation"],
        "capacity": 6,
        "current_load": 4,
        "timezone": "CT",
    },
    {
        "name": "Priya Desai",
        "specialties": ["Performance"],
        "capacity": 5,
        "current_load": 5,
        "timezone": "PT",
    },
    {
        "name": "Noah Kim",
        "specialties": ["Platform"],
        "capacity": 6,
        "current_load": 5,
        "timezone": "GMT",
    },
    {
        "name": "Sam Morgan",
        "specialties": ["General"],
        "capacity": 5,
        "current_load": 2,
        "timezone": "ET",
    },
]


def get_engineers() -> list[dict]:
    return deepcopy(ENGINEERS)
