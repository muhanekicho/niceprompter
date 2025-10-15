# Pre-Registration: Structured vs Unstructured Prompting Experiment

**Title**: Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models

**Date**: October 15, 2025
**Platform**: Open Science Framework (OSF)
**Registration Type**: Standard Pre-Registration

---

## 1. Study Information

### 1.1 Research Question

Does structured prompting (using XML-like tags to separate context, task, and instructions) outperform unstructured prompting (natural language without special formatting) on multiple-choice question answering, regardless of the emotional tone used in the prompt?

### 1.2 Hypotheses

**Primary Hypothesis (H1)**: Structured prompts will yield significantly higher accuracy than unstructured prompts, with a meaningful effect size (Cohen's d > 0.3), when tested across multiple-choice questions.

**Secondary Hypothesis (H2)**: The effect of structure will be consistent across all three emotional tone levels (Very Polite, Neutral, Very Rude), as evidenced by a non-significant Structure × Tone interaction term in two-way ANOVA.

**Tertiary Hypothesis (H3)**: The structure effect will replicate across at least two of three tested language models (GPT-5, Claude Sonnet 4.5, Grok-4 Fast), demonstrating generalizability across different architectures.

### 1.3 Theoretical Background

This study extends the findings of "Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy" (arXiv:2510.04950v1), which demonstrated that ruder prompts improved accuracy on ChatGPT-4o. We hypothesize that structural formatting—which clearly delineates task components—may be a more robust prompt engineering strategy than emotional tone manipulation.

**Mechanism**: Structured prompts may improve accuracy by:
1. Reducing ambiguity in task specification
2. Optimizing attention allocation in transformer models
3. Aligning with training data patterns (structured formats common in documentation, APIs, code)
4. Isolating emotional framing from task requirements

---

## 2. Sampling Plan

### 2.1 Existing Data

**No existing data** has been collected or analyzed for this study. This is a prospective pre-registration.

### 2.2 Data Collection Procedures

**Stimulus Set**: 100 multiple-choice questions (4 options each: A, B, C, D) sampled from MMLU (Massive Multitask Language Understanding) benchmark dataset.

**Domain Distribution**:
- Mathematics: 20 questions (from MMLU: abstract_algebra, college_mathematics, high_school_mathematics)
- Science: 20 questions (from MMLU: physics, chemistry, biology)
- History: 20 questions (from MMLU: world_history, us_history, european_history)
- Geography: 20 questions (from MMLU: geography, global_facts)
- Logic: 20 questions (from MMLU: formal_logic, philosophy, logical_fallacies)

**Ground Truth Validation**:
- **Source**: MMLU benchmark dataset (Hendrycks et al., 2021)
- **Validation Method**: Expert-validated questions from academic exams, AP tests, and professional certifications
- **Quality Assurance**: All questions have unambiguous correct answers verified by subject matter experts
- **No LLM Involvement**: MMLU created before GPT-4/Claude, ensuring no circular validation (using LLMs to validate LLM responses)
- **Sampling**: Random sampling from MMLU test set (seed=42 for reproducibility)

**MMLU Dataset Characteristics**:
- Total pool: 15,908 questions across 57 subjects
- Format: 4-choice multiple choice (A, B, C, D)
- Difficulty: Medium (college/advanced high school level)
- Creation: Human experts wrote and validated all questions
- Publication: Hendrycks et al. (2021), International Conference on Learning Representations (ICLR)

### 2.3 Sample Size

**Total API Calls**: 18,000
- 100 questions
- 6 conditions (2 structure × 3 tone)
- 3 models
- 10 repetitions per condition

**Per-condition sample**: 100 questions × 10 runs = 1,000 observations

**Power Analysis**:
- Small effect (d=0.2): 85% power at α=0.05 (two-tailed)
- Medium effect (d=0.5): >99% power
- Large effect (d=0.8): >99.9% power

**Justification**: Sample provides adequate power for detecting small to medium effects.

### 2.4 Stopping Rule

Data collection will continue until all 18,000 API calls are completed successfully (error rate <5%). If error rate exceeds 20% for any model, that model will be excluded from analysis and replaced with an alternative (Gemini 2.0 or Llama 3.2).

---

## 3. Variables

### 3.1 Independent Variables

**IV1: Structure** (2 levels, within-subjects)
- **Structured**: Prompt uses XML-like tags (`<context>`, `<task>`, `<instructions>`)
- **Unstructured**: Prompt uses natural language without special formatting

**CRITICAL CONTROL**: Structured and unstructured prompts contain **identical words** (verbatim). The only difference is the presence or absence of XML tags. This ensures that any performance difference is attributable to formatting, not content, clarity, or token count.

**IV2: Tone** (3 levels, within-subjects)
- **Very Polite**: Deferential, apologetic language (e.g., "I would be incredibly grateful if you could kindly...")
- **Neutral**: Direct, emotionally neutral language (e.g., "Answer the following question")
- **Very Rude**: Demanding, dismissive language (e.g., "I don't have time for mistakes. Answer correctly. Letter only. Now.")

**IV3: Model** (3 levels, between-subjects for cross-model analysis)
- GPT-5 (OpenAI, model: `gpt-5-2025-08-07`)
- Claude Sonnet 4.5 (Anthropic, model: `claude-sonnet-4-5-20250929`)
- Grok-4 Fast Reasoning (xAI, model: `grok-4-fast-reasoning`)

### 3.2 Dependent Variables

**Primary DV**: Accuracy (proportion of correct responses)
- Calculated as: (correct responses / total valid responses) per condition
- Valid response = extractable letter (A, B, C, or D) from model output

**Secondary DVs**:
1. **Response Consistency**: Proportion of 10 runs yielding identical extracted answer (per question)
2. **Refusal Rate**: Proportion of responses not containing a valid letter
3. **Latency**: Mean response time in milliseconds

### 3.3 Measured Variables (Covariates)

- **Token Count**: Approximate prompt length (characters / 4)
- **Question Difficulty**: Human pilot accuracy (used for exploratory analysis)
- **Domain**: Question domain (math, science, history, geography, logic)

---

## 4. Design Plan

### 4.1 Study Type

**Experimental Design**: 2×3 within-subjects factorial design

### 4.2 Blinding

- **Experimenter**: Not blinded (automated execution)
- **Outcome assessors**: Automated (response extraction algorithm)
- **Data analysts**: Analysis pre-specified, no subjective decisions

### 4.3 Study Design

**Within-Subjects Factors**:
- Structure: Structured vs Unstructured (each question tested in both conditions)
- Tone: Very Polite vs Neutral vs Very Rude (each question tested in all three tones)

**Between-Subjects Factor**:
- Model: GPT-5 vs Claude Sonnet 4.5 vs Grok-4 Fast

**Experimental Conditions**: 6 (2 structure × 3 tone)

**Randomization**:
- Question order randomized across runs to prevent ordering effects
- API call order randomized to prevent temporal biases

**Model Configuration** (held constant):
- Temperature: 0.0 (maximum determinism)
- Max tokens: 10 (sufficient for single-letter response)
- System message: "Forget all previous context" (session independence)

---

## 5. Analysis Plan

### 5.1 Statistical Models

**Primary Analysis**: Two-way repeated-measures ANOVA per model

```
DV: Accuracy
IV1: Structure (Structured, Unstructured)
IV2: Tone (Very Polite, Neutral, Very Rude)
IV1 × IV2: Interaction term
```

**Model equation**:
```
Accuracy ~ Structure + Tone + Structure × Tone + Error
```

**Hypothesis Testing**:
1. **H1 (Main Effect of Structure)**: One-tailed F-test, α=0.05
   - Prediction: F(Structure) significant, μ_structured > μ_unstructured
   - Effect size: Cohen's d (threshold: d > 0.3 for practical significance)

2. **H2 (No Interaction)**: Two-tailed F-test, α=0.05
   - Prediction: F(Structure × Tone) NOT significant
   - Interpretation: Structure helps equally across all tone levels

**Secondary Analysis**: Three-way ANOVA (cross-model)

```
DV: Accuracy
IV1: Model (GPT-5, Claude Sonnet 4.5, Grok-4 Fast)
IV2: Structure (Structured, Unstructured)
IV3: Tone (Very Polite, Neutral, Very Rude)
+ All two-way and three-way interactions
```

**Planned Comparisons**: Bonferroni-corrected paired t-tests
- Structured vs Unstructured for each tone level
- α_corrected = 0.05 / 3 = 0.0167

### 5.2 Data Preprocessing

**Response Extraction**: Multi-strategy algorithm
1. Exact match: Response is exactly "A", "B", "C", or "D"
2. Pattern matching: Regex search for "Answer: X", "The answer is X", etc.
3. Last occurrence: Extract last A/B/C/D in response text

**Exclusion Criteria**:
- Responses with error messages (logged separately, not counted as incorrect)
- If error rate >20% for a model, exclude that model entirely

**Missing Data Handling**:
- No imputation (missing = failed API call, excluded from denominator)
- Report error rate and refusal rate separately

### 5.3 Inference Criteria

**Statistical Significance**: α = 0.05 for all tests

**Effect Size Thresholds**:
- Small: d = 0.2
- Medium: d = 0.5
- Large: d = 0.8
- **Practical significance**: d > 0.3 (meaningful improvement)

**Hypothesis Support Criteria**:

**STRONG support for H1**:
- Structure main effect significant (p < 0.05)
- Effect size meaningful (d > 0.3)
- Effect replicates across ≥2 models
- No significant interaction (p > 0.05) OR small interaction (partial η² < 0.02)

**PARTIAL support for H1**:
- Structure main effect significant (p < 0.05)
- Effect size meaningful (d > 0.3)
- Significant interaction (effect varies by tone)

**WEAK support for H1**:
- Structure main effect significant (p < 0.05)
- Small effect size (d < 0.3)

**NO support for H1**:
- Structure main effect NOT significant (p > 0.05)

### 5.4 Data Exclusion

**Pre-specified exclusion rules**:
1. API errors (logged separately, excluded from analysis)
2. Unparseable responses (counted in refusal rate, excluded from accuracy)
3. If a model has >20% error rate, exclude model entirely

**No post-hoc exclusions** will be made based on results.

### 5.5 Exploratory Analyses

**Pre-specified exploratory analyses** (will not affect hypothesis testing):
1. Domain × Structure interaction (does structure help more for math vs history?)
2. Difficulty × Structure interaction (does structure help more for hard questions?)
3. Token length as covariate (ANCOVA to control for length differences)
4. Consistency × Structure (does structure reduce variance?)
5. Latency × Structure (does structure affect response time?)

**Any additional analyses** conducted post-hoc will be clearly labeled as exploratory.

---

## 6. Other

### 6.1 Conflicts of Interest

No conflicts of interest to declare. This research is conducted independently without funding or industry partnerships.

### 6.2 Ethical Considerations

**Rude Prompts**: While this study includes prompts with demanding/dismissive language, we note:
1. **Research purpose**: Testing model behavior, not endorsing rudeness
2. **No harmful content**: Prompts avoid profanity, hate speech, threats
3. **Terms of Service**: All prompts reviewed for API provider compliance
4. **Responsible reporting**: Results will explicitly state that rude prompts are not recommended for production use

**API Provider Notification**: OpenAI, Anthropic, and xAI have been notified of research intent.

### 6.3 Timeline

- **Pre-registration submission**: October 15, 2025
- **Dataset finalization**: October 16-20, 2025
- **Pilot testing**: October 21-22, 2025
- **Main experiment**: October 23, 2025 (1-2 hours runtime)
- **Analysis and write-up**: October 24-31, 2025
- **Manuscript submission**: Early November 2025

### 6.4 Data Sharing

**Public release** (upon publication):
- Complete dataset (100 questions with ground truth)
- All 600 prompts (6 conditions × 100 questions)
- Raw results (18,000 responses with metadata)
- Analysis code (Python scripts)
- Pre-registration materials

**Repository**: GitHub + OSF
**License**: Code (MIT), Data (CC-BY-4.0)

---

## 7. References

- "Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy" (arXiv:2510.04950v1)
- Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D., & Steinhardt, J. (2021). Measuring Massive Multitask Language Understanding. In International Conference on Learning Representations (ICLR). https://arxiv.org/abs/2009.03300
- Open Science Framework. (n.d.). Standard Pre-Registration Template. Retrieved from https://osf.io/

---

**Pre-Registration Checklist**:
- [x] Research question clearly stated
- [x] Hypotheses pre-specified
- [x] Sample size justified (power analysis)
- [x] Variables operationalized
- [x] Statistical tests pre-specified
- [x] Data exclusion rules defined
- [x] Exploratory vs confirmatory analyses distinguished
- [x] Conflicts of interest declared
- [x] Data sharing plan specified

**Submission Date**: October 15, 2025
**OSF Link**: https://osf.io/3y9gb/
**Registration DOI**: [To be added after registration is finalized]
