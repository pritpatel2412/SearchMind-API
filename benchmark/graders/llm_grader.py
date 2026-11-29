"""
Blinded LLM Grader with Deterministic Fallback.
Judges whether a retrieved snippet/answer accurately satisfies the user query without external hallucination.
"""
import os
import json
import logging
from typing import Dict, Any, Optional

try:
    from dotenv import load_dotenv
    benchmark_env = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    if os.path.exists(benchmark_env):
        load_dotenv(benchmark_env)
    else:
        load_dotenv()
except ImportError:
    pass

logger = logging.getLogger("searchmind.grader.llm")

async def grade_with_llm(
    query: str,
    gold_answer: str,
    candidate_answer: str,
    evidence_text: str
) -> Dict[str, Any]:
    """
    Evaluates factual correctness using blinded LLM verification.
    If no LLM key is set, executes rule-based lexical matching as reliable fallback.
    """
    api_key = os.getenv("BENCHMARK_LLM_API_KEY") or os.getenv("LLM_API_KEY")
    base_url = os.getenv("BENCHMARK_LLM_BASE_URL") or os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = os.getenv("BENCHMARK_LLM_MODEL") or os.getenv("LLM_MODEL", "openai/gpt-oss-120b")

    # Fallback to deterministic token containment
    if not api_key:
        target_norm = gold_answer.lower().strip()
        cand_norm = candidate_answer.lower().strip()
        evid_norm = evidence_text.lower().strip()
        
        has_direct_match = target_norm in cand_norm or target_norm in evid_norm
        return {
            "graded_by": "deterministic_rule",
            "is_correct": has_direct_match,
            "score": 1.0 if has_direct_match else 0.0,
            "reasoning": "Determined via exact/substring containment check against gold answer."
        }

    try:
        import httpx
        prompt = f"""You are an objective AI benchmark evaluator.
Determine whether the Candidate Answer and Evidence retrieved from the web correctly answers the Query according to the Ground Truth.
The candidate must not hallucinate information not supported by the evidence.

Query: {query}
Ground Truth: {gold_answer}
Candidate Answer: {candidate_answer}
Evidence: {evidence_text[:1500]}

Respond ONLY in JSON format:
{{
  "is_correct": true or false,
  "score": float between 0.0 and 1.0,
  "factual_alignment": float between 0.0 and 1.0,
  "reasoning": "concise explanation"
}}"""

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
            "temperature": 0.0
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(f"{base_url.rstrip('/')}/chat/completions", headers=headers, json=payload)
            if resp.status_code == 200:
                res_data = resp.json()["choices"][0]["message"]["content"]
                parsed = json.loads(res_data)
                parsed["graded_by"] = "llm_judge"
                return parsed
    except Exception as e:
        logger.debug("LLM grading failed, falling back to deterministic: %s", e)

    target_norm = gold_answer.lower().strip()
    cand_norm = candidate_answer.lower().strip()
    evid_norm = evidence_text.lower().strip()
    has_direct_match = target_norm in cand_norm or target_norm in evid_norm
    return {
        "graded_by": "deterministic_fallback",
        "is_correct": has_direct_match,
        "score": 1.0 if has_direct_match else 0.0,
        "reasoning": "Fallback substring evaluation."
    }
