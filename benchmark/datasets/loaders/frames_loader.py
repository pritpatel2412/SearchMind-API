"""
FRAMES (Fact Retrieval And Multi-hop Evidence Synthesis) Benchmark Loader.
Demands resolving dependencies across multiple disparate documents.
"""
from typing import List, Dict, Any

SAMPLE_FRAMES = [
    {
        "id": "frames_001",
        "query": "What is the capital of the country that won the 2022 FIFA World Cup?",
        "gold_answer": "Buenos Aires",
        "acceptable_alternatives": ["Buenos Aires, Argentina"],
        "reasoning_hops": ["Identify 2022 World Cup winner -> Argentina", "Identify capital of Argentina -> Buenos Aires"]
    },
    {
        "id": "frames_002",
        "query": "Who is the CEO of the company that developed the Blackwell GPU architecture?",
        "gold_answer": "Jensen Huang",
        "acceptable_alternatives": ["Jen-Hsun Huang"],
        "reasoning_hops": ["Identify creator of Blackwell GPU -> NVIDIA", "Identify CEO of NVIDIA -> Jensen Huang"]
    },
    {
        "id": "frames_003",
        "query": "What river flows through the city where the Maastricht Treaty was signed?",
        "gold_answer": "Meuse River",
        "acceptable_alternatives": ["Meuse", "Maas"],
        "reasoning_hops": ["Locate Maastricht -> City in Netherlands", "Identify river running through Maastricht -> Meuse"]
    },
    {
        "id": "frames_004",
        "query": "Who was the president of the United States when Apollo 11 landed on the moon?",
        "gold_answer": "Richard Nixon",
        "acceptable_alternatives": ["Nixon"],
        "reasoning_hops": ["Find Apollo 11 landing date -> July 20, 1969", "Identify US President on July 20, 1969 -> Richard Nixon"]
    },
    {
        "id": "frames_005",
        "query": "What is the stock ticker symbol of the parent company that owns Waymo?",
        "gold_answer": "GOOG / GOOGL",
        "acceptable_alternatives": ["GOOG", "GOOGL", "Alphabet"],
        "reasoning_hops": ["Identify owner of Waymo -> Alphabet Inc.", "Find Alphabet stock ticker -> GOOG / GOOGL"]
    },
    {
        "id": "frames_006",
        "query": "What is the currency of the country where CERN's Large Hadron Collider is primarily based?",
        "gold_answer": "Swiss Franc",
        "acceptable_alternatives": ["CHF", "Euro and Swiss Franc"],
        "reasoning_hops": ["Locate CERN LHC -> Switzerland/France border (Geneva)", "Identify currency of Switzerland -> Swiss Franc"]
    },
    {
        "id": "frames_007",
        "query": "What company acquired the creator of TypeScript?",
        "gold_answer": "None (Microsoft created TypeScript)",
        "acceptable_alternatives": ["Microsoft", "Developed by Microsoft"],
        "reasoning_hops": ["Identify creator of TypeScript -> Microsoft", "Check acquisition status -> Microsoft is the originator"]
    },
    {
        "id": "frames_008",
        "query": "Who composed the score for the film directed by Christopher Nolan that won Best Picture in 2024?",
        "gold_answer": "Ludwig Göransson",
        "acceptable_alternatives": ["Ludwig Goransson"],
        "reasoning_hops": ["Identify Nolan film winning Best Picture in 2024 -> Oppenheimer", "Identify composer for Oppenheimer -> Ludwig Göransson"]
    },
    {
        "id": "frames_009",
        "query": "What is the primary language spoken in the country where Angkor Wat is situated?",
        "gold_answer": "Khmer",
        "acceptable_alternatives": ["Cambodian"],
        "reasoning_hops": ["Identify location of Angkor Wat -> Cambodia", "Identify official language of Cambodia -> Khmer"]
    },
    {
        "id": "frames_010",
        "query": "What is the national animal of the country that borders the United States immediately to the north?",
        "gold_answer": "North American Beaver",
        "acceptable_alternatives": ["Beaver", "Castor canadensis"],
        "reasoning_hops": ["Identify country north of USA -> Canada", "Identify national animal of Canada -> North American Beaver"]
    }
]

def load_frames(limit: int = 10) -> List[Dict[str, Any]]:
    """Loads standardized FRAMES benchmark questions."""
    return SAMPLE_FRAMES[:limit]
