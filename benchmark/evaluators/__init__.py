"""
Package init for evaluators.
"""
from benchmark.evaluators.economics import calculate_economics
from benchmark.evaluators.schema import evaluate_extracted_schema
from benchmark.evaluators.extraction import evaluate_extraction_quality
from benchmark.evaluators.crawling import evaluate_mapping
from benchmark.evaluators.browser import evaluate_action_grounding
