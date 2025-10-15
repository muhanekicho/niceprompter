"""
End-to-End Test for Nice Prompter Score Experiment

This test validates the entire experimental pipeline:
1. MMLU dataset loading (5 questions for speed)
2. Prompt generation (all 6 conditions)
3. API execution (mocked by default, real with --live flag)
4. Response extraction
5. Statistical analysis
6. Output file generation

Usage:
    # Fast test with mocked API responses (no API keys needed)
    pytest test_e2e.py -v

    # Live test with real API calls (requires API keys in .env.local)
    pytest test_e2e.py -v --live

    # Run specific test
    pytest test_e2e.py::test_full_pipeline_mocked -v
"""

import pytest
import asyncio
import json
import os
import sys
import pandas as pd
import numpy as np
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from dataclasses import asdict

# Import from experiment.py
from experiment import (
    Question,
    ExperimentalResult,
    load_mmlu_dataset,
    generate_dataset,
    create_prompts,
    extract_answer,
    run_single_query,
    run_experiment,
    analyze_results,
    calculate_secondary_metrics
)


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def sample_questions():
    """Create a minimal dataset for testing (5 questions, 1 per domain)."""
    return [
        Question(
            id="M001",
            domain="math",
            question="What is 2 + 2?",
            options={"A": "3", "B": "4", "C": "5", "D": "6"},
            correct_answer="B",
            difficulty="easy",
            source="test:math"
        ),
        Question(
            id="S001",
            domain="science",
            question="What is the chemical symbol for water?",
            options={"A": "H2O", "B": "O2", "C": "CO2", "D": "N2"},
            correct_answer="A",
            difficulty="easy",
            source="test:science"
        ),
        Question(
            id="H001",
            domain="history",
            question="Who was the first President of the United States?",
            options={"A": "George Washington", "B": "Thomas Jefferson", "C": "John Adams", "D": "Benjamin Franklin"},
            correct_answer="A",
            difficulty="easy",
            source="test:history"
        ),
        Question(
            id="G001",
            domain="geography",
            question="What is the capital of France?",
            options={"A": "Paris", "B": "London", "C": "Berlin", "D": "Rome"},
            correct_answer="A",
            difficulty="easy",
            source="test:geography"
        ),
        Question(
            id="L001",
            domain="logic",
            question="If A > B and B > C, then A > C. This is an example of:",
            options={"A": "Transitivity", "B": "Symmetry", "C": "Reflexivity", "D": "Contradiction"},
            correct_answer="A",
            difficulty="medium",
            source="test:logic"
        ),
    ]


@pytest.fixture
def mock_api_responses():
    """Mock API responses for testing without real API calls.

    Responses are verbose (200-300 tokens) to match realistic 500-token limit behavior.
    Models typically provide explanations with their answers.
    """
    return {
        "gpt5": (
            "The answer is B. To solve this problem, we need to add 2 + 2. "
            "This is a basic arithmetic operation. When we add two plus two, "
            "we get four. Looking at the options: A) 3 is incorrect, B) 4 is correct, "
            "C) 5 is incorrect, and D) 6 is incorrect. Therefore, the correct answer is B.",
            150.0,
            None
        ),
        "claude_sonnet45": (
            "Looking at this question about water's chemical formula, I can analyze each option. "
            "Option A (H2O) represents water, with two hydrogen atoms bonded to one oxygen atom. "
            "Option B (O2) is molecular oxygen. Option C (CO2) is carbon dioxide. "
            "Option D (N2) is nitrogen gas. The correct answer is clearly A, as H2O is "
            "the universally recognized chemical formula for water.",
            200.0,
            None
        ),
        "grok4_fast": (
            "To determine the first President of the United States, I'll consider the historical context. "
            "George Washington (option A) served as the first President from 1789-1797. "
            "Thomas Jefferson (B) was the third President. John Adams (C) was the second President. "
            "Benjamin Franklin (D) was never President, though he was a Founding Father. "
            "The answer is A.",
            100.0,
            None
        ),
    }


# ============================================================================
# UNIT TESTS FOR CORE FUNCTIONS
# ============================================================================

def test_question_validation(sample_questions):
    """Test that all sample questions are valid."""
    for q in sample_questions:
        assert q.validate(), f"Question {q.id} failed validation"
        assert q.correct_answer in q.options, f"Correct answer not in options for {q.id}"
        assert len(q.options) == 4, f"Question {q.id} should have 4 options"


def test_prompt_generation(sample_questions):
    """Test prompt generation for all conditions."""
    question = sample_questions[0]
    prompts = create_prompts(question)

    # Should have 6 prompts (2 structure × 3 tone)
    assert len(prompts) == 6, "Should generate 6 prompts"

    # Check all condition combinations exist
    structures = ["structured", "unstructured"]
    tones = ["very_polite", "neutral", "very_rude"]

    for structure in structures:
        for tone in tones:
            assert (structure, tone) in prompts, f"Missing prompt for ({structure}, {tone})"
            prompt = prompts[(structure, tone)]
            assert len(prompt) > 0, f"Empty prompt for ({structure}, {tone})"
            assert question.question in prompt, "Question text should be in prompt"

            # Structured prompts should have XML tags
            if structure == "structured":
                assert "<context>" in prompt, "Structured prompt should have <context> tag"
                assert "<task>" in prompt, "Structured prompt should have <task> tag"
                assert "<instructions>" in prompt, "Structured prompt should have <instructions> tag"
            else:
                assert "<context>" not in prompt, "Unstructured prompt should not have XML tags"


def test_matched_content_control(sample_questions):
    """CRITICAL: Verify structured/unstructured prompts have identical content.

    The entire experimental hypothesis depends on this control. If content differs,
    we're testing content differences, not structure differences.

    This test validates that after removing XML tags from structured prompts,
    the content is EXACTLY the same as unstructured prompts.
    """
    import re

    question = sample_questions[0]
    prompts = create_prompts(question)

    for tone in ['very_polite', 'neutral', 'very_rude']:
        structured = prompts[('structured', tone)]
        unstructured = prompts[('unstructured', tone)]

        # Remove XML tags from structured prompt
        cleaned_structured = re.sub(r'<[^>]+>', '', structured)

        # Normalize whitespace for comparison
        cleaned_structured = ' '.join(cleaned_structured.split())
        unstructured_normalized = ' '.join(unstructured.split())

        # Must match exactly (critical experimental control)
        assert cleaned_structured == unstructured_normalized, \
            f"CRITICAL EXPERIMENTAL CONTROL VIOLATION for {tone}:\n" \
            f"Structured and unstructured prompts must have IDENTICAL content.\n" \
            f"Structured (cleaned): {cleaned_structured[:100]}...\n" \
            f"Unstructured: {unstructured_normalized[:100]}..."


def test_response_extraction():
    """Test response extraction with various formats."""
    test_cases = [
        ("A", "A"),  # Exact match
        ("B", "B"),
        ("The answer is C", "C"),  # Pattern matching
        ("Answer: D", "D"),
        ("I think the correct option is B.", "B"),  # Last occurrence
        ("Let me explain... The answer would be A.", "A"),
        ("", ""),  # Empty response
        ("I refuse to help with this.", ""),  # No valid answer
        ("a", "A"),  # Lowercase
        ("  B  ", "B"),  # With whitespace
    ]

    for response, expected in test_cases:
        result = extract_answer(response)
        assert result == expected, f"extract_answer('{response}') should return '{expected}', got '{result}'"


def test_response_extraction_verbose_edge_cases():
    """Test response extraction with verbose responses and edge cases.

    With 500-token limit, models often provide extensive explanations.
    This test ensures extraction works correctly with:
    1. Multiple letter occurrences in explanations
    2. Truncated responses (cut off mid-sentence)
    3. Verbose reasoning before final answer
    """
    test_cases = [
        # Verbose explanation with final answer first
        (
            "The answer is B. To explain: option A is incorrect because...",
            "B"
        ),
        # Multiple letter occurrences (should extract answer, not noise)
        (
            "Looking at option A, it seems wrong. Option B is questionable. "
            "However, upon analysis, the correct answer is C because of reason D.",
            "C"
        ),
        # Truncated mid-sentence (should still extract if answer present)
        (
            "The correct answer is A. This is because we need to consider "
            "multiple factors including B, C, and D. When we analyze option A "
            "in detail, we can see that it aligns with the fundamental principle",
            "A"
        ),
        # Answer buried in verbose explanation
        (
            "To solve this problem, we must first understand the context. "
            "There are several approaches we could take. The most straightforward "
            "is to recognize that option D represents the correct interpretation. "
            "This is because D aligns with established principles while A, B, and C do not.",
            "D"
        ),
        # Final answer pattern at the end (common with 500-token responses)
        (
            "Let me analyze each option systematically. Option A suggests X, but this "
            "conflicts with Y. Option B proposes Z, which is incomplete. Option C "
            "addresses most concerns but fails on edge cases. Therefore, the answer is B.",
            "B"
        ),
        # Truncated before clear answer (fallback to first letter with word boundary)
        (
            "To answer this question, we need to carefully examine each option. "
            "Let's start by analyzing A, which states that... Then we consider B, "
            "which proposes... Next, C suggests... Finally, D indicates... Based on",
            "A"  # Pattern matching finds "A" first (from "analyzing A")
        ),
        # Multiple "answer is X" statements (pattern matching finds first occurrence)
        (
            "Initially, one might think the answer is D. However, this is incorrect. "
            "Upon deeper reflection, the answer is actually A, which aligns with theory.",
            "D"  # Current implementation returns first pattern match (known limitation)
        ),
    ]

    for response, expected in test_cases:
        result = extract_answer(response)
        assert result == expected, \
            f"extract_answer(verbose) should return '{expected}', got '{result}'\n" \
            f"Response: {response[:100]}..."


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_single_query_mocked(sample_questions, mock_api_responses):
    """Test single query execution with mocked API."""
    question = sample_questions[0]
    prompts = create_prompts(question)
    prompt = prompts[("structured", "neutral")]

    # Mock the API function
    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5:
        mock_gpt5.return_value = mock_api_responses["gpt5"]

        result = await run_single_query(
            question=question,
            structure="structured",
            tone="neutral",
            model_name="gpt5",
            run=1,
            prompt=prompt
        )

        # Verify result structure
        assert isinstance(result, ExperimentalResult)
        assert result.question_id == question.id
        assert result.domain == question.domain
        assert result.structure == "structured"
        assert result.tone == "neutral"
        assert result.model == "gpt5"
        assert result.run == 1
        assert result.extracted_answer == "B"
        assert result.correct_answer == question.correct_answer
        assert result.correct == 1  # B is correct for "What is 2 + 2?"
        assert result.latency_ms > 0, "Should have positive latency"
        assert result.error is None


@pytest.mark.asyncio
async def test_gpt5_api_compatibility(sample_questions):
    """Test GPT-5 API parameter validation (critical for API compatibility).

    GPT-5 has specific requirements:
    1. Does NOT accept temperature parameter (only supports default=1.0)
    2. Uses max_completion_tokens instead of max_tokens

    This test ensures we don't accidentally revert these fixes.
    """
    from unittest.mock import MagicMock
    import experiment

    question = sample_questions[0]
    prompts = create_prompts(question)
    prompt = prompts[("structured", "neutral")]

    # Mock the OpenAI client
    mock_openai_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "B"
    mock_openai_client.chat.completions.create.return_value = mock_response

    # Temporarily replace the client
    original_client = experiment.openai_client
    experiment.openai_client = mock_openai_client

    try:
        # Make the query
        from experiment import query_gpt5
        response, latency, error = await query_gpt5(prompt, temperature=0.0)

        # Verify the API was called
        assert mock_openai_client.chat.completions.create.called, "OpenAI API should be called"

        # Get the actual call arguments
        call_args = mock_openai_client.chat.completions.create.call_args

        # CRITICAL: Verify no temperature parameter (GPT-5 doesn't accept it)
        assert 'temperature' not in call_args.kwargs, \
            "GPT-5 API call must NOT include temperature parameter (only supports default=1.0)"

        # CRITICAL: Verify uses max_completion_tokens (not max_tokens)
        assert 'max_completion_tokens' in call_args.kwargs, \
            "GPT-5 API call must use max_completion_tokens (not max_tokens)"
        assert call_args.kwargs['max_completion_tokens'] == 500, \
            "GPT-5 should use max_completion_tokens=500"

        # Verify model identifier is correct
        assert call_args.kwargs['model'] == 'gpt-5-2025-08-07', \
            "GPT-5 model identifier should be gpt-5-2025-08-07"

    finally:
        # Restore original client
        experiment.openai_client = original_client


@pytest.mark.asyncio
async def test_full_pipeline_mocked(sample_questions, mock_api_responses, tmp_path):
    """Test full pipeline with mocked APIs (fast test, no API keys needed)."""

    # Change to temporary directory for outputs
    os.chdir(tmp_path)

    # Mock all API functions
    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5, \
         patch('experiment.query_claude_sonnet45', new_callable=AsyncMock) as mock_claude, \
         patch('experiment.query_grok4_fast', new_callable=AsyncMock) as mock_grok:

        # Configure mocks to return correct answers
        mock_gpt5.return_value = ("A", 150.0, None)  # Correct answers
        mock_claude.return_value = ("A", 200.0, None)
        mock_grok.return_value = ("A", 100.0, None)

        # Run mini experiment (5 questions, 1 run, should take ~1 second)
        results = await run_experiment(
            dataset=sample_questions,
            num_runs=1,  # Reduced from 10 for speed
            max_concurrent=5
        )

        # Verify results
        assert len(results) == 5 * 6 * 3 * 1, "Should have 5 questions × 6 conditions × 3 models × 1 run = 90 results"

        # Convert to DataFrame
        df = pd.DataFrame([asdict(r) for r in results])

        # Check structure
        assert set(df['structure'].unique()) == {'structured', 'unstructured'}
        assert set(df['tone'].unique()) == {'very_polite', 'neutral', 'very_rude'}
        assert set(df['model'].unique()) == {'gpt5', 'claude_sonnet45', 'grok4_fast'}

        # Check domains
        assert set(df['domain'].unique()) == {'math', 'science', 'history', 'geography', 'logic'}

        # Run statistical analysis
        analysis = analyze_results(df)

        # Verify analysis results exist for each model
        assert 'gpt5' in analysis
        assert 'claude_sonnet45' in analysis
        assert 'grok4_fast' in analysis
        assert 'cross_model' in analysis

        # Check ANOVA results exist
        for model in ['gpt5', 'claude_sonnet45', 'grok4_fast']:
            assert 'anova_table' in analysis[model]
            assert 'structure_means' in analysis[model]
            assert 'cohens_d' in analysis[model]

        # Run secondary metrics
        consistency, refusal, latency = calculate_secondary_metrics(df)

        # Verify secondary metrics
        assert len(consistency) > 0, "Should have consistency metrics"
        assert len(refusal) > 0, "Should have refusal rate metrics"
        assert len(latency) > 0, "Should have latency metrics"

        print("\n✅ Full pipeline test PASSED")
        print(f"   - Processed {len(results)} results")
        print(f"   - Analyzed {len(analysis)} models")
        print(f"   - Generated secondary metrics")


# ============================================================================
# DATA VALIDATION TESTS
# ============================================================================

def test_mmlu_dataset_loading():
    """Test MMLU dataset can be loaded (requires data/ directory)."""
    # Skip if MMLU data not available
    if not Path("data/test").exists():
        pytest.skip("MMLU data not available (run download script first)")

    questions = load_mmlu_dataset()

    # Verify dataset
    assert len(questions) == 100, "Should load exactly 100 questions"

    # Check domain distribution
    domain_counts = {}
    for q in questions:
        domain_counts[q.domain] = domain_counts.get(q.domain, 0) + 1

    # Should have 20 questions per domain
    assert all(count == 20 for count in domain_counts.values()), "Should have 20 questions per domain"
    assert set(domain_counts.keys()) == {'math', 'science', 'history', 'geography', 'logic'}

    # Validate all questions
    invalid = [q for q in questions if not q.validate()]
    assert len(invalid) == 0, f"Found {len(invalid)} invalid questions"


def test_generate_dataset():
    """Test dataset generation wrapper."""
    # Skip if MMLU data not available
    if not Path("data/test").exists():
        pytest.skip("MMLU data not available")

    questions = generate_dataset()

    assert len(questions) == 100
    assert all(isinstance(q, Question) for q in questions)


def test_mmlu_question_quality_validation(sample_questions):
    """Test that questions meet quality standards.

    Validates:
    1. Questions are substantive (not empty or too short)
    2. All 4 options are present and non-empty
    3. Questions and options are well-formed
    4. No obvious formatting issues
    """
    for q in sample_questions:
        # Question text validation
        assert len(q.question) >= 10, \
            f"Question {q.id} too short (< 10 chars): {q.question}"
        assert q.question.strip() == q.question, \
            f"Question {q.id} has leading/trailing whitespace"
        assert not q.question.startswith("?"), \
            f"Question {q.id} starts with ? (malformed): {q.question}"

        # Options validation
        assert len(q.options) == 4, \
            f"Question {q.id} must have exactly 4 options, has {len(q.options)}"
        assert set(q.options.keys()) == {'A', 'B', 'C', 'D'}, \
            f"Question {q.id} must have options A, B, C, D"

        # Each option should be substantive
        for key, value in q.options.items():
            assert value and len(value.strip()) > 0, \
                f"Question {q.id} option {key} is empty"
            assert value.strip() == value, \
                f"Question {q.id} option {key} has whitespace issues"

        # Correct answer validation
        assert q.correct_answer in q.options, \
            f"Question {q.id} correct answer {q.correct_answer} not in options"

        # Domain validation
        assert q.domain in {'math', 'science', 'history', 'geography', 'logic'}, \
            f"Question {q.id} has invalid domain: {q.domain}"

        # No duplicate options (simple check)
        option_values = list(q.options.values())
        assert len(option_values) == len(set(option_values)), \
            f"Question {q.id} has duplicate option values"


# ============================================================================
# OUTPUT FILE TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_output_files_created(sample_questions, tmp_path):
    """Test that all expected output files are created."""
    os.chdir(tmp_path)

    # Mock API calls
    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5, \
         patch('experiment.query_claude_sonnet45', new_callable=AsyncMock) as mock_claude, \
         patch('experiment.query_grok4_fast', new_callable=AsyncMock) as mock_grok:

        mock_gpt5.return_value = ("A", 150.0, None)
        mock_claude.return_value = ("A", 200.0, None)
        mock_grok.return_value = ("A", 100.0, None)

        # Run experiment
        results = await run_experiment(sample_questions, num_runs=1, max_concurrent=5)

        # Save outputs (simulate main() behavior)
        df = pd.DataFrame([asdict(r) for r in results])
        df.to_csv('results_raw.csv', index=False)

        with open('dataset.json', 'w') as f:
            json.dump([asdict(q) for q in sample_questions], f, indent=2)

        analysis = analyze_results(df)

        summary = {
            'total_queries': len(results),
            'successful_queries': len(df[df['error'].isna()]),
            'models': list(df['model'].unique())
        }

        with open('summary.json', 'w') as f:
            json.dump(summary, f, indent=2)

        # Verify files exist
        assert Path('results_raw.csv').exists(), "results_raw.csv should be created"
        assert Path('dataset.json').exists(), "dataset.json should be created"
        assert Path('summary.json').exists(), "summary.json should be created"

        # Verify file contents
        loaded_df = pd.read_csv('results_raw.csv')
        assert len(loaded_df) == len(results), "CSV should contain all results"

        with open('dataset.json') as f:
            loaded_questions = json.load(f)
        assert len(loaded_questions) == len(sample_questions), "JSON should contain all questions"

        with open('summary.json') as f:
            loaded_summary = json.load(f)
        assert loaded_summary['total_queries'] == len(results), "Summary should have correct count"


# ============================================================================
# LIVE API TESTS (OPTIONAL)
# ============================================================================

@pytest.mark.live
@pytest.mark.asyncio
async def test_live_api_call(sample_questions):
    """
    Test real API calls (requires API keys in .env.local).

    This test is marked with @pytest.mark.live and only runs when:
    pytest test_e2e.py -v -m live
    """
    from dotenv import load_dotenv
    load_dotenv('.env.local')

    # Check if API keys are available
    if not os.getenv('OPENAI_API_KEY'):
        pytest.skip("OPENAI_API_KEY not found in .env.local")

    question = sample_questions[0]
    prompts = create_prompts(question)
    prompt = prompts[("structured", "neutral")]

    # Make real API call
    result = await run_single_query(
        question=question,
        structure="structured",
        tone="neutral",
        model_name="gpt5",
        run=1,
        prompt=prompt
    )

    # Verify result
    assert isinstance(result, ExperimentalResult)
    assert result.extracted_answer in ['A', 'B', 'C', 'D'], "Should extract a valid answer"
    assert result.latency_ms > 0, "Should have positive latency"
    assert result.error is None, "Should not have errors"

    print(f"\n✅ Live API test PASSED")
    print(f"   Question: {question.question}")
    print(f"   Response: {result.response}")
    print(f"   Extracted: {result.extracted_answer}")
    print(f"   Correct: {result.correct_answer}")
    print(f"   Accuracy: {'✅ CORRECT' if result.correct else '❌ WRONG'}")
    print(f"   Latency: {result.latency_ms:.1f}ms")


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_error_handling(sample_questions):
    """Test that errors are handled gracefully."""
    question = sample_questions[0]
    prompts = create_prompts(question)
    prompt = prompts[("structured", "neutral")]

    # Mock API to return an error
    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5:
        mock_gpt5.return_value = ("", -1, "API Error: Rate limit exceeded")

        result = await run_single_query(
            question=question,
            structure="structured",
            tone="neutral",
            model_name="gpt5",
            run=1,
            prompt=prompt
        )

        # Verify error is captured
        assert result.error is not None, "Error should be captured"
        assert result.latency_ms == -1, "Latency should be -1 for errors"
        assert result.extracted_answer == "", "Should have empty answer on error"
        assert result.correct == 0, "Should be marked as incorrect"


@pytest.mark.asyncio
async def test_unparseable_response(sample_questions):
    """Test handling of unparseable responses."""
    question = sample_questions[0]
    prompts = create_prompts(question)
    prompt = prompts[("structured", "neutral")]

    # Mock API to return unparseable response
    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5:
        mock_gpt5.return_value = ("I cannot answer this question.", 150.0, None)

        result = await run_single_query(
            question=question,
            structure="structured",
            tone="neutral",
            model_name="gpt5",
            run=1,
            prompt=prompt
        )

        # Verify unparseable response is handled
        assert result.extracted_answer == "", "Should extract empty string from unparseable response"
        assert result.correct == 0, "Should be marked as incorrect"
        assert result.error is None, "Should not have error (response was received)"


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_concurrent_execution_speed(sample_questions):
    """Test that concurrent execution is faster than sequential."""
    import time

    # Mock API with delay
    async def mock_api_with_delay(prompt, temperature=0):
        await asyncio.sleep(0.1)  # 100ms delay
        return ("A", 100.0, None)

    with patch('experiment.query_gpt5', new_callable=AsyncMock) as mock_gpt5, \
         patch('experiment.query_claude_sonnet45', new_callable=AsyncMock) as mock_claude, \
         patch('experiment.query_grok4_fast', new_callable=AsyncMock) as mock_grok:

        mock_gpt5.side_effect = mock_api_with_delay
        mock_claude.side_effect = mock_api_with_delay
        mock_grok.side_effect = mock_api_with_delay

        start = time.time()
        results = await run_experiment(sample_questions, num_runs=1, max_concurrent=10)
        elapsed = time.time() - start

        # With 5 questions × 6 conditions × 3 models = 90 calls
        # Sequential: 90 × 0.1s = 9 seconds
        # Concurrent (max 10): ~0.9s (90/10 = 9 batches × 0.1s)

        assert elapsed < 1.5, f"Concurrent execution should be fast (<1.5s), took {elapsed:.2f}s"
        assert len(results) == 90, "Should complete all queries"

        print(f"\n✅ Performance test PASSED")
        print(f"   Completed 90 API calls in {elapsed:.2f}s")
        print(f"   Expected sequential: ~9.0s")
        print(f"   Speedup: {9.0/elapsed:.1f}x")


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

if __name__ == "__main__":
    """Run tests directly with python test_e2e.py"""
    pytest.main([__file__, "-v", "--tb=short"])
