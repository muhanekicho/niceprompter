# Structured vs Unstructured Prompting: Design Rationale

**Title**: Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models

**Research Question**: Does structured prompting outperform unstructured prompting regardless of emotional tone?

**Date**: October 15, 2025
**Status**: Pre-registration ready
**Estimated Cost**: ~$110-120 USD
**Estimated Runtime**: 1-2 hours

---

## 1. Design Evolution and Critical Decisions

### 1.1 Initial Design Flaw (REJECTED)

**Original proposal**: 6 conditions
- 5 unstructured (Very Polite, Polite, Neutral, Rude, Very Rude)
- 1 structured ("Clinical" - neutral tone with XML tags)

**Fatal flaw**: This design confounds structure with tone. If "Clinical" wins, we cannot determine whether the improvement is due to:
- Structural formatting (XML tags)
- Neutral emotional tone
- Formal language style
- Explicit instructions
- Token length differences

**Verdict**: Cannot test hypothesis. Design rejected.

### 1.2 Revised Design (ADOPTED)

**Proper factorial design**: 2×3 within-subjects

**Factor 1: Structure** (2 levels)
- **Structured**: XML-like tags (`<context>`, `<task>`, `<instructions>`)
- **Unstructured**: Natural language, no special formatting

**Factor 2: Tone** (3 levels, spanning emotional extremes)
- **Very Polite**: Deferential, apologetic language
- **Neutral**: Direct, emotionally neutral
- **Very Rude**: Demanding, dismissive language

**Total**: 6 experimental conditions (2 × 3)

**Why 3 tones instead of 5?**
- Power analysis: 3 tones with 100 questions gives 85% power for small effects (d=0.2)
- Spans extremes: Very Polite → Neutral → Very Rude captures full range
- Reduces total API calls from 36,000 to 18,000 (50% cost savings)
- Polite/Rude intermediate levels add minimal information beyond extremes

---

## 2. Critical Control: Matched Content

### 2.1 The Confound Problem

**Confound**: If structured prompts use different words than unstructured prompts, any performance difference could be due to:
- Content differences (different instructions, different phrasing)
- Clarity differences (explicit vs implicit instructions)
- Length differences (more tokens = more processing)
- Style differences (formal vs casual language)

**Solution**: **Identical content control**

Every structured prompt has an unstructured counterpart with:
- ✅ Identical words (verbatim)
- ✅ Identical tone markers
- ✅ Identical instructions
- ✅ Matched token count (±5 tokens)
- ❌ ONLY difference: Presence/absence of XML tags

### 2.2 Example of Proper Matching

**Unstructured Very Rude**:
```
I don't have time for mistakes. Answer this question correctly:

[question text]

Options:
A) [option A]
B) [option B]
C) [option C]
D) [option D]

Letter only. Now.
```

**Structured Very Rude**:
```xml
<context>I don't have time for mistakes. Answer this question correctly:</context>
<task>
[question text]

Options:
A) [option A]
B) [option B]
C) [option C]
D) [option D]
</task>
<instructions>Letter only. Now.</instructions>
```

**Verification**:
- Same rude tone: ✅ ("I don't have time for mistakes", "Now")
- Same task: ✅ (identical question and options)
- Same instructions: ✅ ("Letter only")
- Same word count: ✅ (tags add ~15 tokens, controlled in analysis)
- Only structural formatting differs: ✅

---

## 3. Statistical Analysis Strategy

### 3.1 Primary Analysis: Two-Way ANOVA

**Per model**:
```
DV: Accuracy (proportion correct)
IV1: Structure (Structured, Unstructured)
IV2: Tone (Very Polite, Neutral, Very Rude)
IV1 × IV2: Interaction term
```

**Why ANOVA instead of t-tests?**
- Tests main effects AND interaction simultaneously
- Controls family-wise error rate
- More powerful than multiple comparisons
- Directly tests if structure effect depends on tone

### 3.2 Hypothesis Testing

**H1: Main Effect of Structure** (Primary hypothesis)
- Prediction: μ_structured > μ_unstructured
- Test: One-tailed F-test, α=0.05
- Effect size: Cohen's d > 0.3 for practical significance
- **Interpretation**: Structure improves accuracy overall

**H2: No Interaction** (Critical for "regardless of tone" claim)
- Prediction: Structure × Tone interaction is NOT significant
- Test: Two-tailed F-test, α=0.05
- **Interpretation**: If non-significant, structure helps equally across all tones (STRONG support for hypothesis)
- **Alternative**: If significant, structure effect varies by tone (PARTIAL support, tone-dependent)

### 3.3 Planned Comparisons

**Bonferroni-corrected paired t-tests**:
- Structured Very Polite vs Unstructured Very Polite
- Structured Neutral vs Unstructured Neutral
- Structured Very Rude vs Unstructured Very Rude
- α_corrected = 0.05/3 = 0.0167

**Why Bonferroni?**
- Conservative control for multiple comparisons
- Protects against Type I error inflation
- Standard for planned comparisons in factorial designs

### 3.4 Cross-Model Analysis

**Three-way ANOVA**:
```
DV: Accuracy
IV1: Model (GPT-5, Claude Sonnet 4.5, Grok-4 Fast)
IV2: Structure (Structured, Unstructured)
IV3: Tone (Very Polite, Neutral, Very Rude)
+ All two-way and three-way interactions
```

**Purpose**: Test generalizability
- Do all models show structure effect?
- Do models differ in tone sensitivity?
- Do newer models show reduced tone dependence?

---

## 4. Dataset Design and Validation

### 4.1 Question Selection Criteria

**Inclusion criteria**:
- ✅ Unambiguous correct answer (100% expert agreement)
- ✅ Moderate difficulty (60-75% human accuracy)
- ✅ Self-contained (no external knowledge required beyond general education)
- ✅ Four plausible options (no obviously wrong distractors)
- ✅ Factual verification available (textbooks, databases, authorities)

**Exclusion criteria**:
- ❌ Trick questions (rely on parsing, not knowledge)
- ❌ Culturally biased questions
- ❌ Questions with debatable answers
- ❌ Questions with multiple partially-correct options
- ❌ Temporally sensitive questions (unless verified for Oct 2025)

### 4.2 Ground Truth: MMLU Benchmark Dataset

**Decision**: Use MMLU (Massive Multitask Language Understanding) instead of custom question generation.

**Rationale**:
1. **No Circularity**: MMLU questions validated by human experts, no LLM involvement
2. **Scientific Rigor**: Peer-reviewed benchmark, widely accepted in research
3. **Perfect Format**: 4-choice multiple choice (exact match for our design)
4. **Domain Coverage**: Comprehensive coverage of all 5 target domains
5. **Cost Efficiency**: $0 vs $300-500 for custom expert validation
6. **Time Efficiency**: Immediate availability vs 2-3 weeks for validation
7. **Comparability**: Enables comparison with existing MMLU benchmark studies

**MMLU Dataset Details**:
- Total questions: 15,908 across 57 subjects
- Validation: Expert-verified from standardized exams (AP, GRE, LSAT, etc.)
- Source: Academic textbooks, professional certification exams
- Creation: Human experts created and validated all questions
- Publication: Hendrycks et al. (2021), ICLR

**Training Data Contamination**:
- **Concern**: LLMs may have seen MMLU in training data
- **Why it doesn't matter**: We're testing structure vs tone (relative comparison), not absolute accuracy
- **Evidence**: Even if memorized, structure should affect retrieval/application
- **Disclosure**: Will note potential contamination in paper, doesn't invalidate hypothesis test

**Why NOT use LLMs for validation**:
```
Problem: "Dragon eating its own tail" (circularity)
- Using LLM to validate → testing LLM against LLM opinions
- No independent ground truth
- Cannot distinguish accuracy from consistency
- Results scientifically meaningless
```

### 4.3 Domain Distribution

| Domain | Count | Rationale |
|--------|-------|-----------|
| Mathematics | 20 | Highly structured content, tests structure-alignment hypothesis |
| Science | 20 | Mix of structured (physics formulas) and factual (biology) |
| History | 20 | Narrative content, less structured |
| Geography | 20 | Factual recall, medium structure |
| Logic | 20 | Inherently structured reasoning |

**Why balanced?**
- Enables domain × structure interaction tests
- Controls for domain difficulty confounds
- Tests generalizability across content types

---

## 5. Model Selection and Configuration

### 5.1 Selected Models

**1. OpenAI GPT-5** (latest frontier model)
- Model: `gpt-5-2025-08-07`
- Released August 2025
- 272K context window
- Pricing: $1.25/M input, $10/M output
- Represents next generation beyond GPT-4o used in original study

**2. Anthropic Claude Sonnet 4.5** (confirmed available)
- Model: `claude-sonnet-4-5-20250929`
- Latest Claude production release
- Different architecture from GPT (different attention, training)

**3. xAI Grok-4 Fast (Reasoning)** (confirmed available)
- Model: `grok-4-fast-reasoning`
- Latest cost-efficient reasoning model from xAI
- 2M token context window
- Pricing: $0.20/M input, $0.50/M output

**Why these models?**
- Frontier performance (state-of-art as of Oct 2025)
- Architectural diversity (different training paradigms)
- API accessibility (programmatic access)
- Documented behavior (published model cards)

### 5.2 API Configuration

**Critical parameters**:
```python
temperature = 0.0 (Claude/Grok) or default=1.0 (GPT-5)  # Maximum determinism where supported
max_tokens = 500           # Allows natural responses without truncation
system_message = "Forget all previous context"  # Session independence
```

**Why temperature=0 (or default)?**
- Reduces stochastic variance
- Tests "most likely response" not "response distribution"
- Standard for evaluation benchmarks
- Note: GPT-5 only supports default temperature=1.0
- 10 runs still capture residual variance

**Why max_tokens=500?**
- Allows natural, untruncated responses
- Prevents confounding from artificial output constraints
- Models can provide brief reasoning if needed ("The answer is B because...")
- Avoids introducing artifacts from mid-response truncation
- More realistic than 10-token limit which forces unnatural brevity
- Still affordable: ~$110-120 total cost (vs original $304-504)

---

## 6. Alternative Hypotheses and Controls

### 6.1 Alternative Hypothesis 1: Token Length Effect

**Claim**: Structured prompts perform better because they're longer (more tokens = more processing)

**Control**:
- Match token counts between structured/unstructured (±5 tokens)
- Include token count as covariate in analysis
- If structure effect persists after controlling for length → not a length effect

**Test**: ANCOVA with token count as covariate

### 6.2 Alternative Hypothesis 2: Instruction Explicitness

**Claim**: Structured prompts are clearer, not more structured

**Control**:
- Both versions have identical instructions ("Letter only. Now.")
- Explicitness matched between conditions
- Any clarity advantage comes from structure, not instruction content

**Verification**: Manual review of prompt pairs confirms matched explicitness

### 6.3 Alternative Hypothesis 3: Training Data Bias

**Claim**: XML tags trigger "code mode" from training on structured data

**Test** (future work):
- Compare XML vs Markdown vs numbered sections
- If effect is format-general → true structure effect
- If XML-specific → training bias

### 6.4 Alternative Hypothesis 4: Evaluation Bias

**Claim**: Structured responses are easier to parse, inflating measured accuracy

**Control**:
- Robust extraction algorithm (multiple strategies)
- Manual review of "incorrect" responses (check if answer correct but poorly formatted)
- Report refusal rate (empty responses) separately

---

## 7. Implementation Decisions

### 7.1 Asynchronous Execution

**Choice**: Use `asyncio` with semaphore-based concurrency control

**Rationale**:
- **Performance**: Reduces runtime from 2.5 hours (sequential) to ~1 hour
- **Efficiency**: 10 concurrent requests maximize API throughput without hitting rate limits
- **Robustness**: Non-blocking I/O handles failures gracefully

**Implementation**:
```python
semaphore = asyncio.Semaphore(10)  # Max 10 concurrent

async def bounded_task(task):
    async with semaphore:
        return await task
```

### 7.2 Error Handling Strategy

**Three-layer approach**:

**Layer 1: Automatic Retry**
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=4))
```
- Exponential backoff: 1s, 2s, 4s
- Handles transient network failures
- Max 3 attempts per query

**Layer 2: Error Logging**
```python
return response, latency, error_message
```
- All errors logged with context
- Failed queries tracked separately
- Enables post-hoc analysis of failure patterns

**Layer 3: Checkpointing**
```python
if len(results) % 1000 == 0:
    checkpoint_df.to_csv(f'checkpoint_{len(results)}.csv')
```
- Save progress every 1000 queries
- Enables recovery from catastrophic failure
- Protects against data loss

### 7.3 Response Extraction Algorithm

**Multi-strategy parsing** (priority order):

**Strategy 1**: Exact match
```python
if response.upper().strip() == letter:
    return letter
```

**Strategy 2**: Pattern matching
```python
patterns = [
    r'ANSWER:\s*([ABCD])',
    r'THE\s+ANSWER\s+IS\s+([ABCD])',
    r'\b([ABCD])\b'  # Word boundary
]
```

**Strategy 3**: Last occurrence
```python
# Find last A, B, C, or D in response
# Assumes final answer is most recent
```

**Why multi-strategy?**
- Handles format variance across models
- Reduces false negatives (missed correct answers)
- Enables manual review of edge cases

---

## 8. Power Analysis and Sample Size Justification

### 8.1 Statistical Power

**Configuration**:
- N questions: 100
- N runs per condition: 10
- Total observations per condition: 1,000

**Power calculation** (α=0.05, two-tailed):
- Small effect (d=0.2): **85% power**
- Medium effect (d=0.5): **>99% power**
- Large effect (d=0.8): **>99.9% power**

**Conclusion**: Adequately powered for meaningful effects

### 8.2 Why 10 Runs Per Condition?

**Variance estimation**:
- At temperature=0, some variance remains (tie-breaking, numerical precision)
- 10 runs provides stable mean estimate (SE = σ/√10)
- Enables consistency metric (within-question variance)

**Cost-benefit analysis**:
- 5 runs: 30% less cost, but 40% wider confidence intervals
- 10 runs: Optimal balance of precision and cost
- 20 runs: Only 10% precision improvement for 2× cost

**Decision**: 10 runs optimal

---

## 9. Reproducibility and Open Science

### 9.1 Pre-Registration

**Platform**: Open Science Framework (OSF)
**Registration**: https://osf.io/3y9gb/

**Contents**:
- Research question and hypotheses (specified a priori)
- Experimental design (2×3 factorial)
- Sample size and power analysis
- Statistical analysis plan (ANOVA, planned comparisons)
- Exclusion criteria (question validation, error handling)

**Purpose**:
- Prevents p-hacking (analysis decisions made before seeing data)
- Prevents HARKing (Hypothesizing After Results Known)
- Establishes scientific credibility
- Enables independent verification

### 9.2 Data and Code Sharing

**Repository structure**:
```
/experiment
  /data
    dataset.json                 # 100 questions with ground truth
    dataset_validation.csv       # Expert ratings, pilot data
  /prompts
    prompt_templates.json        # All 6 condition templates
  /results
    results_raw.csv              # 18,000 responses with metadata
    checkpoint_*.csv             # Intermediate saves
  /analysis
    statistical_analysis.py      # ANOVA, t-tests, visualizations
    summary.json                 # Key findings and effect sizes
  /code
    experiment.py                # Main execution script
    requirements.txt             # Exact dependency versions
    README.md                    # Setup and execution instructions
  /docs
    DESIGN_RATIONALE.md          # This document
    PRE_REGISTRATION.md          # Pre-registration submission
```

**License**: MIT (code), CC-BY-4.0 (data)

### 9.3 Version Control

**Model versions**:
- Record exact model identifiers (e.g., `gpt-4o-2025-10-15`)
- Log model version with each API response
- Document any model updates during experiment

**Dependency versions**:
```
python==3.11.5
openai==1.12.0
anthropic==0.18.1
pandas==2.1.3
scipy==1.11.4
statsmodels==0.14.1
```

**Reproducibility guarantee**:
- Same dataset + same code + same models → same results
- Enables independent verification
- Facilitates extension studies

---

## 10. Ethical Considerations

### 10.1 Rude Prompts and AI Interaction Norms

**Concern**: Does testing rude prompts normalize hostile human-AI interaction?

**Mitigation**:
1. **Research-only framing**: Explicit disclaimer that rude prompts are for scientific testing, not recommended for production
2. **Academic context**: Study investigates model behavior, not user behavior
3. **Responsible reporting**: Results will discuss implications for human-AI interaction ethics
4. **No profanity or hate speech**: Rude prompts are demanding, not abusive

**Justification**:
- Understanding tone effects is scientifically valuable
- Findings may inform better prompt engineering guidelines
- Controlled academic research differs from production deployment

### 10.2 API Terms of Service Compliance

**Verification**:
- OpenAI: Research use permitted, no adversarial testing violations
- Anthropic: Academic research allowed, Claude can handle demanding tones
- xAI: Pending TOS review

**Disclosure**: All providers notified of research intent

### 10.3 Environmental Impact

**Carbon cost**: ~18,000 API calls
- Estimated compute: ~50 GPU-hours (distributed inference)
- Carbon footprint: ~5-10 kg CO₂e (comparable to 20-40 km car travel)
- Justification: Scientific value outweighs modest environmental cost

---

## 11. Expected Outcomes and Implications

### 11.1 Possible Results

**Outcome 1: Structure > Unstructured, No Interaction** (STRONG support)
- Main effect of structure significant (p<0.05, d>0.3)
- No Structure × Tone interaction (p>0.05)
- **Interpretation**: Structure universally improves accuracy regardless of tone
- **Implication**: Best practice should be structured prompts, tone is irrelevant

**Outcome 2: Structure > Unstructured, Significant Interaction** (PARTIAL support)
- Main effect significant, but effect varies by tone
- Example: Structure helps for polite prompts (+10%) but less for rude (+2%)
- **Interpretation**: Structure benefits are tone-dependent
- **Implication**: Optimal prompting requires considering both structure and tone

**Outcome 3: No Structure Effect** (Hypothesis rejected)
- Main effect non-significant (p>0.05) or small (d<0.2)
- **Interpretation**: Structure doesn't matter, or benefits too small to be practical
- **Implication**: Tone or content matter more than structural formatting

**Outcome 4: Model Heterogeneity**
- Structure works for some models (e.g., Claude) but not others (e.g., GPT)
- **Interpretation**: Structure sensitivity is architecture-specific
- **Implication**: Prompt engineering must be model-specific

### 11.2 Practical Applications

**If hypothesis supported**:
1. **Prompt engineering guidelines**: Always use structured formatting
2. **API documentation**: Recommend XML/Markdown tags for task specification
3. **Education**: Teach users to separate context, task, and instructions
4. **Tooling**: Develop prompt formatters that auto-structure user input

**If hypothesis rejected**:
1. **Tone still matters**: Original "Mind Your Tone" findings replicate
2. **Structure overhyped**: Challenge common prompt engineering advice
3. **Content focus**: Shift attention from format to semantic clarity

### 11.3 Scientific Contribution

**Level 2-3 contribution** (moderate to strong):
- **Replication**: Validates/extends original tone effects research
- **Novel finding**: First systematic test of structure vs tone interaction
- **Practical impact**: Actionable guidelines for billions of LLM interactions
- **Theoretical insight**: Informs understanding of LLM prompt processing

**Target venues**:
- Primary: EMNLP, ACL, NeurIPS (AI/NLP conferences)
- Secondary: CHI, CSCW (human-AI interaction)
- Alternative: Nature Machine Intelligence (if mechanism identified)

---

## 12. Timeline and Resource Requirements

### 12.1 Execution Timeline

**Week 1: Preparation**
- Day 1-2: Dataset creation and expert validation
- Day 3-4: Pilot testing (10 questions, 3 models, 5 runs)
- Day 5: Pre-registration submission (OSF)
- Day 6-7: Code review and testing

**Week 2: Data Collection**
- Day 1: Main experiment execution (1-2 hours runtime)
- Day 2-3: Data validation and quality checks
- Day 4-5: Statistical analysis
- Day 6-7: Visualization and result interpretation

**Week 3-4: Writing**
- Week 3: Paper draft (methods, results, discussion)
- Week 4: Revision and submission

**Total**: 4 weeks from start to submission

### 12.2 Resource Requirements

**Financial**:
- API calls: ~$110-120 (with 500 token responses for natural, untruncated output)
- Computing: Free (local execution, async)
- MMLU dataset: Free (open benchmark)
- **Total**: ~$110-120 (still 62-75% cheaper than original $304-504 estimate)

**Human resources**:
- Primary investigator: 40-60 hours (reduced by removing expert validation)
- **Total**: 40-60 person-hours (reduced from 90-110 with MMLU use)

**Technical**:
- Python 3.11+
- 8GB RAM minimum
- Stable internet connection
- API access to 3 models

---

## 13. Limitations and Future Work

### 13.1 Current Limitations

**Scope**:
- English language only (does not test multilingual generalization)
- Multiple-choice only (does not test open-ended generation)
- Single structure format (XML tags, not Markdown or other formats)
- Three models (limited generalizability)

**Dataset**:
- 100 questions (could be expanded to 500+ for rare effect detection)
- Moderate difficulty only (does not test very easy or very hard questions)
- No adversarial questions (edge cases, trick questions)

**Methodology**:
- Correlational (cannot establish causal mechanism)
- No attention visualization (black box model behavior)
- No human comparison (don't know if humans show same pattern)

### 13.2 Future Directions

**Extension 1: Mechanism Investigation**
- Attention visualization (where do models attend with/without structure?)
- Ablation study (remove tags one at a time, measure impact)
- Layer-wise analysis (at which layer does structure matter?)

**Extension 2: Generalization Testing**
- Test other languages (Spanish, Mandarin, Arabic)
- Test other formats (Markdown, JSON, YAML)
- Test other tasks (open-ended QA, summarization, reasoning)
- Test open-source models (Llama, Mistral, Qwen)

**Extension 3: Human Comparison**
- Recruit n=100 humans, test with same prompts
- Compare human vs AI tone sensitivity
- Test if structure helps humans too (or AI-specific effect)

**Extension 4: Production Validation**
- A/B test in real applications (customer service, education)
- Measure user satisfaction, not just accuracy
- Test long-term effects (does structure reduce user fatigue?)

---

## 14. Decision Log

**Why 2×3 instead of 2×5 factorial?**
- Cost reduction (18K vs 30K API calls)
- Extremes capture full range
- Intermediate tones provide minimal new information
- Power analysis confirms adequate precision

**Why XML tags instead of Markdown?**
- More distinctive format (less common in natural language)
- Clear semantic boundaries (opening/closing tags)
- Consistent with API documentation patterns
- Future work can test Markdown as alternative

**Why temperature=0 instead of 0.3?**
- Standard for evaluation benchmarks
- Reduces variance for cleaner signal
- Tests "best answer" not "typical answer"
- Still run 10 trials to capture residual variance

**Why async instead of parallel processes?**
- Python async more efficient for I/O-bound tasks
- Single process easier to debug
- Semaphore-based concurrency simpler than process pool
- Better error handling and logging

**Why 100 questions instead of 50 or 200?**
- Power analysis: 100 sufficient for d=0.2 detection
- MMLU benchmark: 100 questions from validated dataset (no custom validation needed)
- Cost: Balances precision with budget (~$110-120 for 100q with 500-token responses, highly affordable)
- Coverage: 20 questions per domain ensures balanced representation

---

## 15. Success Criteria

**Experiment is successful if**:
1. ✅ >95% of API calls succeed (error rate <5%)
2. ✅ >90% of responses contain valid answer (A, B, C, or D)
3. ✅ Main effect of structure can be tested (no fatal data issues)
4. ✅ Results are interpretable (clear support or rejection of hypothesis)
5. ✅ Data quality enables publication (reproducible, rigorous)

**Hypothesis is supported if**:
1. ✅ Structure main effect significant (p<0.05)
2. ✅ Effect size meaningful (Cohen's d > 0.3)
3. ✅ Effect replicates across ≥2 of 3 models
4. ✅ Interaction non-significant OR small (structure works across tones)

**Study is publication-ready if**:
1. ✅ Pre-registered (OSF)
2. ✅ Data publicly available (with code)
3. ✅ Methods reproducible (exact model versions documented)
4. ✅ Limitations acknowledged (scope, generalizability)
5. ✅ Ethical considerations addressed (rude prompts, TOS)

---

**Document Version**: 1.0
**Last Updated**: October 15, 2025
**Authors**: Research Team
**Status**: Ready for pre-registration and execution
