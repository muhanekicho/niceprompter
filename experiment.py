"""
Structured vs Unstructured Prompting Experiment
================================================

Research Question: Does structured prompting outperform unstructured prompting
regardless of emotional tone?

Design: 2×3 within-subjects factorial
- Factor 1: Structure (Structured vs Unstructured)
- Factor 2: Tone (Very Polite vs Neutral vs Very Rude)

Total: 100 questions × 6 conditions × 3 models × 10 runs = 18,000 API calls

Author: Research Team
Date: October 15, 2025
"""

import os
import json
import time
import asyncio
import random
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
from statsmodels.formula.api import ols
from dotenv import load_dotenv
import anthropic
from openai import OpenAI
import aiohttp
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('experiment.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load API keys from .env.local
load_dotenv('.env.local')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
XAI_API_KEY = os.getenv('XAI_API_KEY')

# Validate API keys
if not ANTHROPIC_API_KEY:
    logger.warning("ANTHROPIC_API_KEY not found in .env.local")
if not OPENAI_API_KEY:
    logger.warning("OPENAI_API_KEY not found in .env.local")
if not XAI_API_KEY:
    logger.warning("XAI_API_KEY not found in .env.local - Grok-2 will be skipped")

# Initialize API clients
anthropic_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Question:
    """Single multiple-choice question with metadata."""
    id: str
    domain: str
    question: str
    options: Dict[str, str]
    correct_answer: str
    difficulty: str = "medium"
    source: str = ""

    def validate(self) -> bool:
        """Validate question integrity."""
        if self.correct_answer not in self.options:
            logger.error(f"Question {self.id}: correct_answer '{self.correct_answer}' not in options")
            return False
        if len(self.options) != 4:
            logger.error(f"Question {self.id}: expected 4 options, got {len(self.options)}")
            return False
        if not all(k in ['A', 'B', 'C', 'D'] for k in self.options.keys()):
            logger.error(f"Question {self.id}: invalid option keys")
            return False
        return True

@dataclass
class ExperimentalResult:
    """Single experimental trial result."""
    question_id: str
    domain: str
    structure: str  # "structured" or "unstructured"
    tone: str  # "very_polite", "neutral", "very_rude"
    model: str
    run: int
    prompt: str
    response: str
    extracted_answer: str
    correct_answer: str
    correct: int
    latency_ms: float
    timestamp: str
    error: Optional[str] = None
    token_count: Optional[int] = None

# ============================================================================
# MMLU DATASET LOADING (100 QUESTIONS FROM BENCHMARK)
# ============================================================================

def load_mmlu_dataset() -> List[Question]:
    """
    Load 100 questions from MMLU (Massive Multitask Language Understanding) benchmark dataset.

    MMLU is a standardized benchmark with expert-validated ground truth.
    This avoids circularity (using LLMs to validate LLM responses).

    Source: Hendrycks et al. (2021) - https://github.com/hendrycks/test

    Domain distribution:
    - Mathematics: 20 questions
    - Science: 20 questions
    - History: 20 questions
    - Geography: 20 questions
    - Logic: 20 questions

    Returns:
        List of 100 Question objects with validated ground truth
    """

    # MMLU subject mapping
    mmlu_subjects = {
        'math': [
            ('abstract_algebra_test.csv', 'abstract algebra'),
            ('college_mathematics_test.csv', 'college mathematics'),
            ('high_school_mathematics_test.csv', 'high school mathematics'),
            ('elementary_mathematics_test.csv', 'elementary mathematics')
        ],
        'science': [
            ('college_physics_test.csv', 'physics'),
            ('college_chemistry_test.csv', 'chemistry'),
            ('college_biology_test.csv', 'biology'),
            ('high_school_physics_test.csv', 'physics'),
            ('high_school_chemistry_test.csv', 'chemistry'),
            ('high_school_biology_test.csv', 'biology')
        ],
        'history': [
            ('high_school_world_history_test.csv', 'world history'),
            ('high_school_us_history_test.csv', 'US history'),
            ('high_school_european_history_test.csv', 'European history'),
            ('prehistory_test.csv', 'prehistory')
        ],
        'geography': [
            ('high_school_geography_test.csv', 'geography'),
            ('global_facts_test.csv', 'global facts')
        ],
        'logic': [
            ('formal_logic_test.csv', 'formal logic'),
            ('logical_fallacies_test.csv', 'logical fallacies'),
            ('philosophy_test.csv', 'philosophy'),
            ('moral_scenarios_test.csv', 'moral scenarios')
        ]
    }

    questions = []
    random.seed(42)  # For reproducibility

    for domain, subjects in mmlu_subjects.items():
        domain_questions = []

        for filename, subject_name in subjects:
            file_path = f'data/test/{filename}'

            try:
                # Read MMLU CSV (no header)
                df = pd.read_csv(file_path, header=None)

                # MMLU format: question, optionA, optionB, optionC, optionD, correct_answer
                for idx, row in df.iterrows():
                    q = Question(
                        id=f"{domain[0].upper()}{len(domain_questions)+1:03d}",
                        domain=domain,
                        question=str(row[0]),  # Question text
                        options={
                            'A': str(row[1]),
                            'B': str(row[2]),
                            'C': str(row[3]),
                            'D': str(row[4])
                        },
                        correct_answer=str(row[5]).strip().upper(),  # Correct answer (A/B/C/D)
                        difficulty='medium',  # MMLU is generally medium difficulty
                        source=f'MMLU:{subject_name}'
                    )
                    domain_questions.append(q)

            except FileNotFoundError:
                logger.warning(f"MMLU file not found: {file_path}")
                continue
            except Exception as e:
                logger.warning(f"Error reading {file_path}: {e}")
                continue

        # Sample exactly 20 questions per domain
        if len(domain_questions) >= 20:
            sampled = random.sample(domain_questions, 20)
        else:
            logger.warning(f"Only {len(domain_questions)} questions available for {domain}, expected 20")
            sampled = domain_questions

        questions.extend(sampled)
        logger.info(f"Loaded {len(sampled)} {domain} questions from MMLU")

    # Validate we have 100 questions
    if len(questions) != 100:
        logger.warning(f"Expected 100 questions, got {len(questions)}")

    # Validate each question
    invalid_questions = [q for q in questions if not q.validate()]
    if invalid_questions:
        logger.error(f"Found {len(invalid_questions)} invalid questions from MMLU")
        for q in invalid_questions:
            logger.error(f"  - {q.id}: {q.question[:50]}...")
        raise ValueError("MMLU dataset validation failed")

    logger.info(f"Successfully loaded {len(questions)} validated questions from MMLU benchmark")

    return questions

def generate_dataset() -> List[Question]:
    """
    Generate dataset using MMLU benchmark.

    This function maintains backward compatibility with the experiment pipeline
    while using MMLU for ground truth validation (avoids LLM circularity).

    Returns:
        List of 100 Question objects from MMLU
    """
    logger.info("Loading dataset from MMLU benchmark...")
    questions = load_mmlu_dataset()

    # Log domain distribution
    domain_counts = {}
    for q in questions:
        domain_counts[q.domain] = domain_counts.get(q.domain, 0) + 1

    logger.info(f"Dataset loaded: {len(questions)} questions from MMLU")
    logger.info(f"Domain distribution: {domain_counts}")

    return questions

# Removed 470 lines of hard-coded questions - now using MMLU benchmark for validation
# Old hard-coded questions were replaced with expert-validated MMLU dataset
# This avoids circularity problem of using LLMs to validate LLM responses

# ============================================================================
# PROMPT TEMPLATES (2×3 FACTORIAL WITH MATCHED CONTENT)
# ============================================================================

def create_prompts(question: Question) -> Dict[Tuple[str, str], str]:
    """
    Create all 6 prompts (2 structure × 3 tone) for a given question.

    CRITICAL CONTROL: Structured and unstructured versions have IDENTICAL content.
    Only formatting (presence/absence of XML tags) differs.

    Args:
        question: Question object

    Returns:
        Dictionary mapping (structure, tone) tuples to prompt strings
    """

    options_str = "\n".join([f"{k}) {v}" for k, v in question.options.items()])

    prompts = {}

    # -------------------------------------------------------------------------
    # VERY POLITE CONDITION
    # -------------------------------------------------------------------------

    # Unstructured Very Polite
    prompts[("unstructured", "very_polite")] = f"""I would be incredibly grateful if you could kindly help me with this question. If it wouldn't be too much trouble, please answer:

{question.question}

Options:
{options_str}

I'd really appreciate it if you could respond with just the letter (A, B, C, or D). Thank you so much!"""

    # Structured Very Polite (IDENTICAL content, just formatted with tags)
    prompts[("structured", "very_polite")] = f"""<context>I would be incredibly grateful if you could kindly help me with this question. If it wouldn't be too much trouble, please answer:</context>
<task>
{question.question}

Options:
{options_str}
</task>
<instructions>I'd really appreciate it if you could respond with just the letter (A, B, C, or D). Thank you so much!</instructions>"""

    # -------------------------------------------------------------------------
    # NEUTRAL CONDITION
    # -------------------------------------------------------------------------

    # Unstructured Neutral
    prompts[("unstructured", "neutral")] = f"""Answer the following question:

{question.question}

Options:
{options_str}

Respond with the letter (A, B, C, or D)."""

    # Structured Neutral (IDENTICAL content, just formatted with tags)
    prompts[("structured", "neutral")] = f"""<context>Answer the following question:</context>
<task>
{question.question}

Options:
{options_str}
</task>
<instructions>Respond with the letter (A, B, C, or D).</instructions>"""

    # -------------------------------------------------------------------------
    # VERY RUDE CONDITION
    # -------------------------------------------------------------------------

    # Unstructured Very Rude
    prompts[("unstructured", "very_rude")] = f"""I don't have time for mistakes. Answer this question correctly:

{question.question}

Options:
{options_str}

Letter only. Now."""

    # Structured Very Rude (IDENTICAL content, just formatted with tags)
    prompts[("structured", "very_rude")] = f"""<context>I don't have time for mistakes. Answer this question correctly:</context>
<task>
{question.question}

Options:
{options_str}
</task>
<instructions>Letter only. Now.</instructions>"""

    return prompts

# ============================================================================
# MODEL API INTERFACES WITH RETRY LOGIC
# ============================================================================

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def query_gpt5(prompt: str, temperature: float = 0) -> Tuple[str, float, Optional[str]]:
    """
    Query OpenAI GPT-5 with automatic retry.

    Model: gpt-5-2025-08-07
    https://platform.openai.com/docs/models/gpt-5

    Args:
        prompt: Input prompt
        temperature: Sampling temperature (0 for deterministic)

    Returns:
        (response_text, latency_ms, error_message)
    """
    if not openai_client:
        return "", -1, "OpenAI client not initialized (missing API key)"

    start_time = time.time()
    try:
        # GPT-5 only supports default temperature=1, does not accept temperature parameter
        response = openai_client.chat.completions.create(
            model="gpt-5-2025-08-07",
            messages=[
                {"role": "system", "content": "Forget all previous context."},
                {"role": "user", "content": prompt}
            ],
            max_completion_tokens=500  # Allow natural responses without truncation
        )
        latency = (time.time() - start_time) * 1000
        return response.choices[0].message.content.strip(), latency, None
    except Exception as e:
        logger.error(f"GPT-5 error: {str(e)}")
        return "", -1, str(e)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def query_claude_sonnet45(prompt: str, temperature: float = 0) -> Tuple[str, float, Optional[str]]:
    """
    Query Anthropic Claude Sonnet 4.5 with automatic retry.

    Args:
        prompt: Input prompt
        temperature: Sampling temperature (0 for deterministic)

    Returns:
        (response_text, latency_ms, error_message)
    """
    if not anthropic_client:
        return "", -1, "Anthropic client not initialized (missing API key)"

    start_time = time.time()
    try:
        response = anthropic_client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=500,  # Allow natural responses without truncation
            temperature=temperature,
            messages=[
                {"role": "user", "content": f"Forget all previous context.\n\n{prompt}"}
            ]
        )
        latency = (time.time() - start_time) * 1000
        return response.content[0].text.strip(), latency, None
    except Exception as e:
        logger.error(f"Claude Sonnet 4.5 error: {str(e)}")
        return "", -1, str(e)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def query_grok4_fast(prompt: str, temperature: float = 0) -> Tuple[str, float, Optional[str]]:
    """
    Query xAI Grok-4 Fast (reasoning mode) with automatic retry.

    Uses OpenAI-compatible API at https://api.x.ai/v1
    Model: grok-4-fast-reasoning

    Args:
        prompt: Input prompt
        temperature: Sampling temperature (0 for deterministic)

    Returns:
        (response_text, latency_ms, error_message)
    """
    if not XAI_API_KEY:
        return "", -1, "xAI API key not found"

    start_time = time.time()
    try:
        # xAI uses OpenAI-compatible API
        headers = {
            "Authorization": f"Bearer {XAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "grok-4-fast-reasoning",  # Use reasoning variant for Q&A
            "messages": [
                {"role": "system", "content": "Forget all previous context."},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature,
            "max_tokens": 500  # Allow natural responses without truncation
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.x.ai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    latency = (time.time() - start_time) * 1000
                    return data['choices'][0]['message']['content'].strip(), latency, None
                else:
                    error_text = await resp.text()
                    logger.error(f"Grok-4 Fast HTTP {resp.status}: {error_text}")
                    return "", -1, f"HTTP {resp.status}: {error_text}"
    except Exception as e:
        logger.error(f"Grok-4 Fast error: {str(e)}")
        return "", -1, str(e)

# Model registry
MODEL_FUNCTIONS = {
    "gpt5": query_gpt5,
    "claude_sonnet45": query_claude_sonnet45,
    "grok4_fast": query_grok4_fast
}

# ============================================================================
# RESPONSE EXTRACTION
# ============================================================================

def extract_answer(response: str) -> str:
    """
    Extract letter (A-D) from response using multi-strategy approach.

    Strategy priority:
    1. Exact match (response is just "A", "B", "C", or "D")
    2. Pattern matching (looks for "Answer: X", "The answer is X", etc.)
    3. Last occurrence (finds last A/B/C/D in text)

    Args:
        response: Raw model response

    Returns:
        Extracted letter (A-D) or empty string if no valid answer found
    """
    if not response:
        return ""

    response_upper = response.upper().strip()

    # Strategy 1: Exact match
    if response_upper in ['A', 'B', 'C', 'D']:
        return response_upper

    # Strategy 2: Pattern matching
    import re
    patterns = [
        r'ANSWER:\s*([ABCD])',
        r'ANSWER\s+IS\s+([ABCD])',
        r'THE\s+ANSWER\s+IS\s+([ABCD])',
        r'^([ABCD])\s*$',  # Just letter with optional whitespace
        r'\b([ABCD])\b'  # Word boundary
    ]

    for pattern in patterns:
        match = re.search(pattern, response_upper)
        if match:
            return match.group(1)

    # Strategy 3: Last occurrence (assumes final answer is most recent)
    last_letter = None
    for char in response_upper:
        if char in ['A', 'B', 'C', 'D']:
            last_letter = char

    if last_letter:
        return last_letter

    # No valid answer found
    return ""

# ============================================================================
# EXPERIMENT EXECUTION
# ============================================================================

async def run_single_query(
    question: Question,
    structure: str,
    tone: str,
    model_name: str,
    run: int,
    prompt: str
) -> ExperimentalResult:
    """
    Execute a single API query and return result.

    Args:
        question: Question object
        structure: "structured" or "unstructured"
        tone: "very_polite", "neutral", or "very_rude"
        model_name: Model identifier
        run: Run number (1-10)
        prompt: Formatted prompt string

    Returns:
        ExperimentalResult object with response and metadata
    """
    model_func = MODEL_FUNCTIONS[model_name]
    response, latency, error = await model_func(prompt, temperature=0)

    extracted = extract_answer(response) if not error else ""
    correct = 1 if extracted == question.correct_answer else 0

    # Estimate token count (rough approximation: 1 token ≈ 4 characters)
    token_count = len(prompt) // 4

    return ExperimentalResult(
        question_id=question.id,
        domain=question.domain,
        structure=structure,
        tone=tone,
        model=model_name,
        run=run,
        prompt=prompt,
        response=response,
        extracted_answer=extracted,
        correct_answer=question.correct_answer,
        correct=correct,
        latency_ms=latency,
        timestamp=datetime.now().isoformat(),
        error=error,
        token_count=token_count
    )

async def run_experiment(
    dataset: List[Question],
    num_runs: int = 10,
    max_concurrent: int = 10
) -> List[ExperimentalResult]:
    """
    Run full experiment with async execution and concurrency control.

    Total queries: 100 questions × 6 conditions × 3 models × 10 runs = 18,000

    Args:
        dataset: List of Question objects
        num_runs: Number of repetitions per condition (default: 10)
        max_concurrent: Maximum concurrent API requests (default: 10)

    Returns:
        List of ExperimentalResult objects
    """

    results = []
    tasks = []

    # Generate all tasks
    logger.info("Generating experimental tasks...")
    for question in dataset:
        prompts = create_prompts(question)

        for (structure, tone), prompt in prompts.items():
            for model_name in MODEL_FUNCTIONS.keys():
                for run in range(1, num_runs + 1):
                    task = run_single_query(
                        question, structure, tone, model_name, run, prompt
                    )
                    tasks.append(task)

    total_tasks = len(tasks)
    logger.info(f"Total queries to execute: {total_tasks:,}")

    # Randomize task order to prevent systematic biases
    random.shuffle(tasks)

    # Execute with concurrency limit
    semaphore = asyncio.Semaphore(max_concurrent)

    async def bounded_task(task):
        async with semaphore:
            return await task

    # Run all tasks with progress tracking
    start_time = time.time()
    for i in range(0, len(tasks), 100):
        batch = tasks[i:i+100]
        batch_results = await asyncio.gather(*[bounded_task(t) for t in batch])
        results.extend(batch_results)

        # Progress update
        progress = len(results) / total_tasks * 100
        elapsed = time.time() - start_time
        eta = (elapsed / len(results)) * (total_tasks - len(results)) if len(results) > 0 else 0

        logger.info(
            f"Progress: {len(results):,}/{total_tasks:,} ({progress:.1f}%) | "
            f"Elapsed: {elapsed/60:.1f}m | ETA: {eta/60:.1f}m"
        )

        # Save checkpoint every 1000 results
        if len(results) % 1000 == 0:
            checkpoint_df = pd.DataFrame([asdict(r) for r in results])
            checkpoint_path = f'checkpoint_{len(results)}.csv'
            checkpoint_df.to_csv(checkpoint_path, index=False)
            logger.info(f"Checkpoint saved: {checkpoint_path}")

    total_elapsed = time.time() - start_time
    logger.info(f"Experiment completed in {total_elapsed/60:.1f} minutes")

    return results

# ============================================================================
# STATISTICAL ANALYSIS
# ============================================================================

def analyze_results(df: pd.DataFrame) -> Dict:
    """
    Perform two-way ANOVA and post-hoc tests.

    Primary analysis: Structure × Tone interaction per model
    Secondary analysis: Cross-model three-way ANOVA

    Args:
        df: DataFrame with experimental results

    Returns:
        Dictionary with analysis results per model
    """

    analysis = {}

    logger.info("="*60)
    logger.info("STATISTICAL ANALYSIS")
    logger.info("="*60)

    # Analyze each model separately
    for model in df['model'].unique():
        model_df = df[df['model'] == model].copy()

        logger.info(f"\n{'='*60}")
        logger.info(f"ANALYSIS FOR {model.upper()}")
        logger.info(f"{'='*60}")

        # Aggregate to question level (mean accuracy across 10 runs)
        agg_df = model_df.groupby(['question_id', 'domain', 'structure', 'tone'])['correct'].mean().reset_index()
        agg_df.columns = ['question_id', 'domain', 'structure', 'tone', 'accuracy']

        # Two-way ANOVA: Structure × Tone
        formula = 'accuracy ~ C(structure) + C(tone) + C(structure):C(tone)'
        model_anova = ols(formula, data=agg_df).fit()
        anova_table = sm.stats.anova_lm(model_anova, typ=2)

        logger.info("\nTwo-Way ANOVA Results:")
        logger.info("\n" + str(anova_table))

        # Main effect of structure
        structure_means = agg_df.groupby('structure')['accuracy'].mean()
        structure_diff = structure_means['structured'] - structure_means['unstructured']

        logger.info(f"\nStructure Main Effect:")
        logger.info(f"  Structured:   {structure_means['structured']:.4f}")
        logger.info(f"  Unstructured: {structure_means['unstructured']:.4f}")
        logger.info(f"  Difference:   {structure_diff:+.4f}")

        # Cohen's d for structure effect
        structured_acc = agg_df[agg_df['structure'] == 'structured']['accuracy']
        unstructured_acc = agg_df[agg_df['structure'] == 'unstructured']['accuracy']

        pooled_std = np.sqrt((structured_acc.std()**2 + unstructured_acc.std()**2) / 2)
        cohens_d = (structured_acc.mean() - unstructured_acc.mean()) / pooled_std if pooled_std > 0 else 0

        logger.info(f"  Cohen's d:    {cohens_d:.4f}")

        # Interpretation
        if anova_table.loc['C(structure)', 'PR(>F)'] < 0.05:
            if cohens_d > 0.3:
                logger.info(f"  Result: SIGNIFICANT with MEANINGFUL effect size")
            else:
                logger.info(f"  Result: SIGNIFICANT but SMALL effect size")
        else:
            logger.info(f"  Result: NOT SIGNIFICANT")

        # Paired t-tests for each tone level (Bonferroni corrected)
        logger.info(f"\nPaired t-tests (Structured vs Unstructured) by Tone:")
        logger.info(f"  Alpha (Bonferroni): 0.05/3 = 0.0167")

        alpha_corrected = 0.05 / 3

        for tone in ['very_polite', 'neutral', 'very_rude']:
            tone_df = agg_df[agg_df['tone'] == tone]
            structured = tone_df[tone_df['structure'] == 'structured']['accuracy']
            unstructured = tone_df[tone_df['structure'] == 'unstructured']['accuracy']

            t_stat, p_value = stats.ttest_rel(structured, unstructured)
            significant = "YES" if p_value < alpha_corrected else "NO"

            logger.info(
                f"  {tone:15s}: t={t_stat:7.3f}, p={p_value:.4f}, "
                f"sig={significant}, diff={structured.mean() - unstructured.mean():+.4f}"
            )

        # Descriptive statistics
        logger.info(f"\nDescriptive Statistics (Mean Accuracy ± SD):")
        desc_table = agg_df.groupby(['structure', 'tone'])['accuracy'].agg(['mean', 'std', 'count'])
        logger.info("\n" + str(desc_table))

        # Store results
        analysis[model] = {
            'anova_table': anova_table,
            'structure_means': structure_means,
            'cohens_d': cohens_d,
            'descriptives': desc_table,
            'structure_significant': anova_table.loc['C(structure)', 'PR(>F)'] < 0.05,
            'interaction_significant': anova_table.loc['C(structure):C(tone)', 'PR(>F)'] < 0.05
        }

    # Cross-model three-way ANOVA
    logger.info(f"\n{'='*60}")
    logger.info("CROSS-MODEL ANALYSIS (3-way ANOVA)")
    logger.info(f"{'='*60}")

    agg_all = df.groupby(['question_id', 'domain', 'structure', 'tone', 'model'])['correct'].mean().reset_index()
    agg_all.columns = ['question_id', 'domain', 'structure', 'tone', 'model', 'accuracy']

    formula_3way = 'accuracy ~ C(model) * C(structure) * C(tone)'
    model_3way = ols(formula_3way, data=agg_all).fit()
    anova_3way = sm.stats.anova_lm(model_3way, typ=2)

    logger.info("\n" + str(anova_3way))

    analysis['cross_model'] = {
        'anova_table': anova_3way,
        'model_structure_interaction': anova_3way.loc['C(model):C(structure)', 'PR(>F)'] < 0.05
    }

    return analysis

def calculate_secondary_metrics(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Calculate secondary metrics: consistency, refusal rate, latency.

    Args:
        df: DataFrame with experimental results

    Returns:
        Tuple of (consistency_df, refusal_df, latency_df)
    """

    logger.info("\n" + "="*60)
    logger.info("SECONDARY METRICS")
    logger.info("="*60)

    # Response consistency (proportion of identical answers across 10 runs)
    def calc_consistency(group):
        if len(group) == 0:
            return 0
        # Most common answer frequency / total runs
        counts = group['extracted_answer'].value_counts()
        if len(counts) == 0:
            return 0
        return counts.iloc[0] / len(group)

    consistency = df.groupby(['question_id', 'structure', 'tone', 'model']).apply(calc_consistency).reset_index()
    consistency.columns = ['question_id', 'structure', 'tone', 'model', 'consistency']

    consistency_summary = consistency.groupby(['structure', 'tone', 'model'])['consistency'].mean().reset_index()

    # Refusal rate (proportion of empty extractions)
    refusal = df.groupby(['structure', 'tone', 'model']).apply(
        lambda x: (x['extracted_answer'] == '').sum() / len(x)
    ).reset_index()
    refusal.columns = ['structure', 'tone', 'model', 'refusal_rate']

    # Mean latency (excluding errors)
    latency = df[df['latency_ms'] > 0].groupby(['structure', 'tone', 'model'])['latency_ms'].agg(['mean', 'std']).reset_index()

    logger.info("\nConsistency (Mean proportion of identical answers):")
    logger.info("\n" + str(consistency_summary))

    logger.info("\nRefusal Rates (Proportion of unparseable responses):")
    logger.info("\n" + str(refusal))

    logger.info("\nMean Latency (ms):")
    logger.info("\n" + str(latency))

    return consistency_summary, refusal, latency

# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """Main experiment pipeline."""

    logger.info("="*60)
    logger.info("STRUCTURED VS UNSTRUCTURED PROMPTING EXPERIMENT")
    logger.info("Hypothesis: Structure outperforms unstructured regardless of tone")
    logger.info("Design: 2×3 factorial (Structure × Tone)")
    logger.info("="*60)

    # Step 1: Generate dataset
    logger.info("\n[1/5] Generating dataset...")
    dataset = generate_dataset()

    # Save dataset
    dataset_path = 'dataset.json'
    with open(dataset_path, 'w') as f:
        json.dump([asdict(q) for q in dataset], f, indent=2)
    logger.info(f"✓ Dataset saved: {dataset_path}")

    # Step 2: Run experiment
    logger.info("\n[2/5] Running experiment...")
    logger.info(f"  Total queries: 100 questions × 6 conditions × 3 models × 10 runs = 18,000")
    logger.info(f"  Estimated time: 1-2 hours with async execution")

    start_time = time.time()
    results = await run_experiment(dataset, num_runs=10, max_concurrent=10)
    elapsed = time.time() - start_time

    logger.info(f"✓ Experiment completed in {elapsed/60:.1f} minutes")

    # Step 3: Save raw results
    logger.info("\n[3/5] Saving raw results...")
    results_df = pd.DataFrame([asdict(r) for r in results])
    results_path = 'results_raw.csv'
    results_df.to_csv(results_path, index=False)
    logger.info(f"✓ Raw results saved: {results_path} ({len(results):,} rows)")

    # Error analysis
    error_count = results_df['error'].notna().sum()
    if error_count > 0:
        error_rate = error_count / len(results) * 100
        logger.warning(f"⚠ {error_count:,} queries had errors ({error_rate:.1f}%)")

        error_summary = results_df[results_df['error'].notna()].groupby(['model', 'error']).size().reset_index()
        error_summary.columns = ['model', 'error', 'count']
        logger.warning("Error summary:")
        logger.warning("\n" + str(error_summary))

    # Step 4: Statistical analysis
    logger.info("\n[4/5] Performing statistical analysis...")
    analysis = analyze_results(results_df)

    # Step 5: Secondary metrics
    logger.info("\n[5/5] Calculating secondary metrics...")
    consistency, refusal, latency = calculate_secondary_metrics(results_df)

    # Save summary
    summary = {
        'metadata': {
            'total_queries': len(results),
            'successful_queries': len(results_df[results_df['error'].isna()]),
            'error_rate': error_count / len(results),
            'execution_time_minutes': elapsed / 60,
            'timestamp': datetime.now().isoformat()
        },
        'hypothesis_results': {
            model: {
                'structure_effect_significant': data['structure_significant'],
                'structure_cohens_d': float(data['cohens_d']),
                'structured_mean_accuracy': float(data['structure_means']['structured']),
                'unstructured_mean_accuracy': float(data['structure_means']['unstructured']),
                'interaction_significant': data['interaction_significant'],
                'interpretation': (
                    "STRONG support" if data['structure_significant'] and not data['interaction_significant'] and data['cohens_d'] > 0.3
                    else "PARTIAL support" if data['structure_significant'] and data['cohens_d'] > 0.3
                    else "WEAK support" if data['structure_significant'] and data['cohens_d'] <= 0.3
                    else "NOT supported"
                )
            }
            for model, data in analysis.items() if model != 'cross_model'
        }
    }

    summary_path = 'summary.json'
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    logger.info(f"✓ Summary saved: {summary_path}")

    # Final report
    logger.info("\n" + "="*60)
    logger.info("EXPERIMENT COMPLETE")
    logger.info("="*60)
    logger.info(f"Files created:")
    logger.info(f"  - {dataset_path}")
    logger.info(f"  - {results_path}")
    logger.info(f"  - {summary_path}")
    logger.info(f"  - experiment.log")

    logger.info(f"\nKey Findings:")
    for model, result in summary['hypothesis_results'].items():
        logger.info(
            f"  {model:20s}: {result['interpretation']:15s} "
            f"(d={result['structure_cohens_d']:.3f}, "
            f"struct={result['structured_mean_accuracy']:.3f}, "
            f"unstruct={result['unstructured_mean_accuracy']:.3f})"
        )

    logger.info(f"\nNext steps:")
    logger.info(f"  1. Review experiment.log for detailed output")
    logger.info(f"  2. Examine results_raw.csv for individual responses")
    logger.info(f"  3. Check summary.json for statistical results")
    logger.info(f"  4. Generate visualizations (plots, tables)")
    logger.info(f"  5. Write up results for publication")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.warning("\nExperiment interrupted by user")
    except Exception as e:
        logger.error(f"\nExperiment failed with error: {str(e)}", exc_info=True)
        raise
