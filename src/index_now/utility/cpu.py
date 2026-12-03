import os


def get_number_of_cpu_cores() -> int:
    return os.cpu_count() or 1
