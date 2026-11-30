"""
Package init for benchmark runners.
"""
def get_search_runner():
    from benchmark.runners.search_benchmark import execute_search_benchmark
    return execute_search_benchmark

def get_extraction_runner():
    from benchmark.runners.extraction_benchmark import run_extraction_benchmark
    return run_extraction_benchmark

def get_load_test_runner():
    from benchmark.runners.load_test import execute_full_load_test
    return execute_full_load_test
