# Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models

**Research Question**: Does structured prompting (using XML tags) outperform unstructured prompting regardless of emotional tone?

**Design**: 2×3 within-subjects factorial
- **Factor 1**: Structure (Structured vs Unstructured)
- **Factor 2**: Tone (Very Polite vs Neutral vs Very Rude)

**Total Scale**: 100 questions × 6 conditions × 3 models × 10 runs = **18,000 API calls**

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Create `.env.local` in the project root:

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...

# Optional (Grok-4 Fast will be skipped if not provided)
XAI_API_KEY=...
```

### 3. Run Experiment

```bash
python experiment.py
```

**Expected runtime**: 1-2 hours with async execution
**Expected cost**: ~$110-120 USD (with 500-token response limit for natural output)

---

## Output Files

After execution, the following files will be created:

| File | Description |
|------|-------------|
| `dataset.json` | 100 multiple-choice questions with ground truth |
| `results_raw.csv` | All 18,000 API responses with metadata |
| `summary.json` | Statistical analysis results and key findings |
| `experiment.log` | Detailed execution log with progress updates |
| `checkpoint_*.csv` | Periodic saves (every 1000 queries) |

---

## Experimental Design Details

### Critical Control: Matched Content

**Each structured prompt has an unstructured counterpart with IDENTICAL words.**

**Example (Very Rude condition)**:

**Unstructured**:
```
I don't have time for mistakes. Answer this question correctly:

What is 2 + 2?
Options:
A) 3
B) 4
C) 5
D) 6

Letter only. Now.
```

**Structured** (same content, just formatted):
```xml
<context>I don't have time for mistakes. Answer this question correctly:</context>
<task>
What is 2 + 2?
Options:
A) 3
B) 4
C) 5
D) 6
</task>
<instructions>Letter only. Now.</instructions>
```

### Statistical Analysis

**Primary**: Two-way ANOVA per model
```
DV: Accuracy
IV1: Structure (Structured, Unstructured)
IV2: Tone (Very Polite, Neutral, Very Rude)
IV1 × IV2: Interaction
```

**Hypothesis Support Criteria**:
1. ✅ Structure main effect significant (p < 0.05)
2. ✅ Effect size meaningful (Cohen's d > 0.3)
3. ✅ Replicates across ≥2 of 3 models
4. ✅ Interaction non-significant (structure helps regardless of tone)

---

## Dataset: MMLU Benchmark

**Source**: MMLU (Massive Multitask Language Understanding) benchmark dataset

All 100 questions are:
- ✅ Expert-validated by human subject matter experts (Hendrycks et al., 2021)
- ✅ Sourced from standardized exams (AP, GRE, LSAT, professional certifications)
- ✅ Verified for unambiguous correct answers
- ✅ **No LLM involvement** in validation (avoids circular reasoning)

**Domain distribution**:
- Mathematics: 20 questions (from MMLU: abstract_algebra, college_mathematics, high_school_mathematics)
- Science: 20 questions (from MMLU: physics, chemistry, biology)
- History: 20 questions (from MMLU: world_history, us_history, european_history)
- Geography: 20 questions (from MMLU: geography, global_facts)
- Logic: 20 questions (from MMLU: formal_logic, philosophy, logical_fallacies)

**Why MMLU?**
- Widely recognized benchmark in AI research
- Pre-validated ground truth (saves $300-500 in expert validation costs)
- Enables comparison with other MMLU-based studies
- Medium difficulty (college/advanced high school level)

---

## Model Configuration

| Model | Identifier | Temperature | Max Tokens | API Provider |
|-------|-----------|-------------|------------|--------------|
| GPT-5 | `gpt-5-2025-08-07` | 1.0 (default) | 500 | OpenAI |
| Claude Sonnet 4.5 | `claude-sonnet-4-5-20250929` | 0.0 | 500 | Anthropic |
| Grok-4 Fast (Reasoning) | `grok-4-fast-reasoning` | 0.0 | 500 | xAI |

**Note**: All three models represent state-of-the-art as of October 2025. 500-token limit allows natural, untruncated responses while remaining affordable.

---

## Key Features

### ✅ Production-Ready Implementation

- **Async execution**: 10 concurrent requests reduce runtime by 60%
- **Automatic retry**: 3 attempts with exponential backoff (1s, 2s, 4s)
- **Error handling**: All failures logged and tracked
- **Checkpointing**: Save every 1000 queries to prevent data loss
- **Progress tracking**: Real-time updates with ETA
- **Comprehensive logging**: All events logged to `experiment.log`

### ✅ Robust Analysis

- **Two-way ANOVA**: Tests main effects and interactions
- **Bonferroni correction**: Controls for multiple comparisons (α=0.0167)
- **Effect size calculation**: Cohen's d for practical significance
- **Cross-model validation**: Three-way ANOVA for generalizability
- **Secondary metrics**: Consistency, refusal rate, latency

### ✅ Scientific Rigor

- **Pre-registered**: https://osf.io/3y9gb/ (October 15, 2025)
- **Reproducible**: Exact model versions logged with each response
- **Open data**: All raw results and code will be publicly shared
- **Validated dataset**: Expert-verified ground truth, no LLM validation

---

## Troubleshooting

### API Key Errors

**Error**: `OpenAI client not initialized (missing API key)`

**Solution**: Verify `.env.local` contains `OPENAI_API_KEY=sk-...`

### Rate Limiting

**Error**: `HTTP 429: Too Many Requests`

**Solution**: Automatic retry handles this. If persistent, reduce `max_concurrent` in `experiment.py`:
```python
results = await run_experiment(dataset, num_runs=10, max_concurrent=5)  # Reduced from 10
```

### Missing Dependencies

**Error**: `ModuleNotFoundError: No module named 'anthropic'`

**Solution**: Install requirements:
```bash
pip install -r requirements.txt
```

### Grok-4 Fast API Issues

**Error**: `xAI API key not found - Grok-4 Fast will be skipped`

**Solution**: Add `XAI_API_KEY` to `.env.local`. Get API key from https://console.x.ai/

---

## Cost Estimation

**Per model** (6,000 queries each, ~600K input tokens, ~3M output tokens with 500-token responses):
- **GPT-5**: $1.50 (input: 600K × $2.50/M) + $30 (output: 3M × $10/M) = **~$31.50**
- **Claude Sonnet 4.5**: $1.80 (input: 600K × $3/M) + $45 (output: 3M × $15/M) = **~$46.80**
- **Grok-4 Fast**: $1.20 (input: 600K × $2/M) + $30 (output: 3M × $10/M) = **~$31.20**

**Total**: **~$110-120** (all 3 models) - **Still very affordable!**

*Note: 500-token responses allow natural, untruncated output without artificial brevity constraints. This is still 62-75% cheaper than the original $304-504 estimate (which included expert validation costs).*

**Ways to reduce cost**:
1. Reduce `num_runs` from 10 to 5 (50% cost reduction → ~$55-60)
2. Use subset of dataset (e.g., 50 questions for pilot → ~$55-60)
3. Skip one model (reduce by ~$30-47)

---

## Interpreting Results

### Example Output (Successful Result)

```
Key Findings:
  gpt5               : STRONG support    (d=0.450, struct=0.785, unstruct=0.740)
  claude_sonnet45    : STRONG support    (d=0.380, struct=0.792, unstruct=0.750)
  grok4_fast         : PARTIAL support   (d=0.280, struct=0.725, unstruct=0.705)
```

**Interpretation**:
- **STRONG support**: Structure significantly improves accuracy (p<0.05, d>0.3), effect is consistent across all tones
- **PARTIAL support**: Structure helps (p<0.05, d>0.3) but effect may vary by tone (significant interaction)
- **WEAK support**: Structure helps (p<0.05) but effect too small to be practical (d<0.3)
- **NOT supported**: No significant structure effect (p>0.05)

### Checking Raw Data

```python
import pandas as pd

# Load results
df = pd.read_csv('results_raw.csv')

# Check specific question
q_results = df[df['question_id'] == 'M001']
print(q_results[['structure', 'tone', 'model', 'correct']].value_counts())

# Check error rate by model
error_rate = df.groupby('model')['error'].apply(lambda x: x.notna().sum() / len(x))
print(error_rate)
```

---

## Citation

If you use this code or methodology, please cite:

```bibtex
@misc{nice_prompter_score_2025,
  title={Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting
         in Large Language Models},
  author={[Your Name]},
  year={2025},
  note={Pre-registration: https://osf.io/3y9gb/}
}
```

---

## License

**Code**: MIT License
**Data**: CC-BY-4.0 (when publicly released)

---

## Contact

For questions or issues:
- **GitHub Issues**: https://github.com/muhanekicho/niceprompter
- **Email**: muhanekicho@proton.me
- **Pre-registration**: https://osf.io/3y9gb/

---

## Acknowledgments

This experiment extends the work of:
- **Original study**: "Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy" (arXiv:2510.04950v1)
- **Dataset**: MMLU benchmark - Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D., & Steinhardt, J. (2021). Measuring Massive Multitask Language Understanding. ICLR. https://arxiv.org/abs/2009.03300

---

## Appendix: File Structure

```
/NicePrompterScore
  ├── experiment.py              # Main execution script
  ├── requirements.txt           # Python dependencies
  ├── README.md                  # This file
  ├── DESIGN_RATIONALE.md        # Detailed design documentation
  ├── .env.local                 # API keys (DO NOT COMMIT)
  ├── .gitignore                 # Git ignore rules
  │
  ├── dataset.json               # Generated: 100 questions
  ├── results_raw.csv            # Generated: 18,000 responses
  ├── summary.json               # Generated: Statistical results
  ├── experiment.log             # Generated: Execution log
  └── checkpoint_*.csv           # Generated: Periodic saves
```

---

**Last Updated**: October 15, 2025
**Version**: 1.0
**Status**: Ready for execution
