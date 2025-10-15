# Ground Truth Validation Strategy

**Question**: Should we use LLMs for validation, or use pre-defined datasets?

---

## The Circularity Problem ("Dragon Eating Its Tail")

### **Using LLMs for Validation = Circular Reasoning**

**The Problem**:
```
1. Use LLM to determine "correct" answers
2. Test LLM accuracy against those "correct" answers
3. Conclude that LLM performs well
4. But we only know answers are "correct" because an LLM said so!
```

**Why This Is Fatal**:
- You're measuring "LLM agreement with LLMs" not "LLM accuracy"
- Cannot distinguish between:
  - LLM being correct
  - LLM being consistently wrong
- No independent ground truth
- Results are meaningless for scientific claims

**Example of Circularity**:
```
Question: "What is the capital of Fantasia?"
LLM Answer: "Imaginationville"
LLM Validation: "Correct! ✓"
Result: 100% accuracy (but Fantasia is fictional - there's no correct answer!)
```

**Verdict**: ❌ **DO NOT use LLMs as sole validation source**

---

## Solution: Pre-Validated Benchmark Datasets

### **Recommended Approach**: Use Existing Academic Benchmarks

These datasets have **human-validated ground truth** and are widely used in LLM evaluation research.

### **Top Candidate Datasets**

#### **1. MMLU (Massive Multitask Language Understanding)** ⭐ BEST CHOICE
- **Questions**: 15,908 multiple-choice questions across 57 subjects
- **Validation**: Expert-verified from exam questions and textbooks
- **Domains**: Math, science, history, geography, humanities, social sciences
- **Format**: 4-choice multiple choice (A, B, C, D) ✅ Perfect match!
- **Source**: Academic exams, AP tests, professional certifications
- **Citation**: Hendrycks et al. (2021)
- **Link**: https://github.com/hendrycks/test

**Why MMLU is ideal**:
- ✅ Covers all 5 of your target domains
- ✅ Already 4-choice format (matches your design)
- ✅ Expert-validated (no LLM involvement)
- ✅ Widely recognized benchmark (enables comparison with other studies)
- ✅ Large pool (can select 100 balanced questions)
- ✅ Public domain with citations

**MMLU Domain Mapping**:
```
Your Domain         → MMLU Subjects
Mathematics (20q)   → abstract_algebra, college_mathematics, high_school_mathematics
Science (20q)       → physics, chemistry, biology, astronomy
History (20q)       → world_history, us_history, european_history
Geography (20q)     → geography (may need supplementation)
Logic (20q)         → formal_logic, logical_fallacies, philosophy
```

#### **2. ARC (AI2 Reasoning Challenge)**
- **Questions**: 7,787 science questions (Challenge set: 2,590)
- **Validation**: Grade-school science exams
- **Format**: 3-5 choice multiple choice
- **Best for**: Science domain
- **Link**: https://allenai.org/data/arc

#### **3. OpenBookQA**
- **Questions**: 5,957 elementary science questions
- **Validation**: Crowdsourced with expert review
- **Format**: 4-choice multiple choice ✅
- **Best for**: Science domain

#### **4. CommonsenseQA**
- **Questions**: 12,247 commonsense reasoning questions
- **Validation**: Crowdsourced with validation
- **Format**: 5-choice multiple choice
- **Best for**: Logic domain

#### **5. TriviaQA / Natural Questions**
- **Questions**: 95,000+ trivia questions
- **Validation**: Human-verified from trivia sources
- **Best for**: History, geography domains

---

## Recommended Implementation Strategy

### **Option A: Pure MMLU Approach** (Simplest, Most Rigorous)

**Advantages**:
- ✅ Single source = consistent validation methodology
- ✅ No need for expert panel (already validated)
- ✅ Widely recognized benchmark
- ✅ Perfect format match (4-choice)
- ✅ Enables direct comparison with other MMLU studies

**Process**:
1. Download MMLU dataset
2. Select 20 questions from each domain:
   - Math: `abstract_algebra.csv`, `college_mathematics.csv`
   - Science: `physics.csv`, `chemistry.csv`, `biology.csv`
   - History: `world_history.csv`, `us_history.csv`
   - Geography: `geography.csv` + `world_history.csv` (location questions)
   - Logic: `formal_logic.csv`, `philosophy.csv`
3. Filter for moderate difficulty (avoid too easy/hard)
4. Use MMLU's provided correct answers (no additional validation needed)

**Implementation**:
```python
def load_mmlu_questions() -> List[Question]:
    """Load 100 questions from MMLU dataset."""

    domain_sources = {
        'math': ['abstract_algebra', 'college_mathematics', 'high_school_mathematics'],
        'science': ['physics', 'chemistry', 'biology'],
        'history': ['world_history', 'us_history', 'european_history'],
        'geography': ['geography', 'world_geography'],
        'logic': ['formal_logic', 'logical_fallacies', 'philosophy']
    }

    questions = []
    for domain, subjects in domain_sources.items():
        # Load 20 questions per domain
        domain_questions = sample_from_subjects(subjects, n=20)
        questions.extend(domain_questions)

    return questions
```

**Citation Update**:
```
Dataset: MMLU (Hendrycks et al., 2021)
Ground Truth: Expert-validated exam questions from academic sources
Validation: No additional validation required (pre-validated)
```

### **Option B: Hybrid Multi-Dataset Approach**

Use best-in-class dataset for each domain:

| Domain | Dataset | Rationale |
|--------|---------|-----------|
| Math | MMLU (mathematics) | Expert-validated, appropriate difficulty |
| Science | ARC (challenge set) | Science-specific, rigorous validation |
| History | MMLU (history) | Exam-based, factual accuracy |
| Geography | TriviaQA (filtered) | Geographic facts, human-verified |
| Logic | MMLU (formal logic) | Logic-specific, academic rigor |

**Advantages**:
- ✅ Best dataset for each domain
- ✅ Domain-specific validation

**Disadvantages**:
- ❌ More complex implementation
- ❌ Mixed validation methodologies
- ❌ Harder to justify in paper

### **Option C: LLM-Assisted Validation (With Safeguards)**

**ONLY if you must create custom questions**:

Use LLMs as ONE validator among MANY sources:

```
Validation Pipeline (5-stage):
1. Expert Panel (3 domain experts) → 100% agreement required
2. External Sources (textbooks, databases) → Cross-reference
3. LLM Consensus (GPT-4, Claude, Gemini) → 100% agreement
4. Human Pilot (n=30) → Difficulty calibration
5. Final Expert Review → Resolve any discrepancies
```

**Safeguards**:
- LLM is only 1 of 5 validation sources
- Requires agreement with human experts AND external sources
- Any LLM disagreement → question excluded
- LLM used for efficiency, not ground truth

**Verdict**: ⚠️ **Use only if custom questions required**

---

## Recommendation: Use MMLU

### **Why MMLU is the Best Choice**

1. **No Circularity**: Human-validated, no LLM involvement
2. **Scientific Rigor**: Established benchmark, peer-reviewed
3. **Perfect Format**: 4-choice multiple choice (exact match)
4. **Domain Coverage**: All 5 domains well-represented
5. **Cost Savings**: $0 for validation (vs $300-500 for expert panel)
6. **Time Savings**: Immediate access (vs weeks for expert validation)
7. **Comparability**: Can compare results with other MMLU studies
8. **Publication Value**: Using MMLU increases paper credibility

### **Addressing Training Data Contamination**

**Concern**: LLMs may have seen MMLU in training data

**Mitigation**:
1. **Not a problem for this study**: You're testing structure vs tone, not absolute accuracy
2. **Relative comparison**: Even if contaminated, structured vs unstructured comparison is still valid
3. **Disclosure**: Note potential contamination in paper
4. **Alternative**: Use MMLU + verify sample with new questions

**Why contamination doesn't invalidate the study**:
```
Hypothesis: "Structured > Unstructured (regardless of tone)"

Scenario 1: Questions are novel (not in training)
- Result: Tests genuine reasoning ability
- Structure effect: Valid conclusion

Scenario 2: Questions are in training data
- Result: Tests retrieval/application ability
- Structure effect: Still valid conclusion!
- Why: Structure should help BOTH novel and familiar questions
```

---

## Implementation Changes

### **Update experiment.py**

Replace current `generate_dataset()` with:

```python
import pandas as pd
from pathlib import Path

def load_mmlu_dataset() -> List[Question]:
    """
    Load 100 questions from MMLU benchmark dataset.

    Returns questions with expert-validated ground truth.
    No additional validation required.
    """

    # MMLU subject mapping
    mmlu_subjects = {
        'math': [
            'abstract_algebra',
            'college_mathematics',
            'high_school_mathematics',
            'high_school_statistics'
        ],
        'science': [
            'college_physics',
            'college_chemistry',
            'college_biology',
            'high_school_physics',
            'high_school_chemistry',
            'high_school_biology'
        ],
        'history': [
            'world_history',
            'us_history',
            'european_history',
            'prehistory'
        ],
        'geography': [
            'geography',
            'world_religions',  # Often location-based
            'global_facts'
        ],
        'logic': [
            'formal_logic',
            'logical_fallacies',
            'philosophy',
            'moral_scenarios'
        ]
    }

    questions = []

    for domain, subjects in mmlu_subjects.items():
        domain_questions = []

        for subject in subjects:
            # Load MMLU CSV file
            df = pd.read_csv(f'mmlu_data/{subject}_test.csv', header=None)
            df.columns = ['question', 'A', 'B', 'C', 'D', 'answer']

            # Convert to Question objects
            for idx, row in df.iterrows():
                q = Question(
                    id=f"{domain[0].upper()}{len(domain_questions)+1:03d}",
                    domain=domain,
                    question=row['question'],
                    options={
                        'A': row['A'],
                        'B': row['B'],
                        'C': row['C'],
                        'D': row['D']
                    },
                    correct_answer=row['answer'],
                    difficulty='medium',  # MMLU is generally medium difficulty
                    source=f'MMLU:{subject}'
                )
                domain_questions.append(q)

        # Sample 20 questions per domain
        import random
        random.seed(42)  # Reproducibility
        sampled = random.sample(domain_questions, min(20, len(domain_questions)))
        questions.extend(sampled)

    return questions[:100]  # Ensure exactly 100 questions

# Update main function
def generate_dataset() -> List[Question]:
    """
    Generate dataset using MMLU benchmark.
    Ground truth is pre-validated by MMLU creators.
    """
    logger.info("Loading MMLU dataset...")
    questions = load_mmlu_dataset()
    logger.info(f"Loaded {len(questions)} questions from MMLU")

    # Save dataset
    dataset_dict = [
        {
            'id': q.id,
            'domain': q.domain,
            'question': q.question,
            'options': q.options,
            'correct_answer': q.correct_answer,
            'difficulty': q.difficulty,
            'source': q.source
        }
        for q in questions
    ]

    with open('dataset.json', 'w') as f:
        json.dump(dataset_dict, f, indent=2)

    return questions
```

### **Update PRE_REGISTRATION.md**

**Section 2.2 - Data Collection Procedures**:

Replace current validation protocol with:

```markdown
**Stimulus Set**: 100 multiple-choice questions (4 options each: A, B, C, D) sampled from MMLU (Massive Multitask Language Understanding) benchmark dataset.

**Domain Distribution**:
- Mathematics: 20 questions (from MMLU: abstract_algebra, college_mathematics, high_school_mathematics)
- Science: 20 questions (from MMLU: physics, chemistry, biology)
- History: 20 questions (from MMLU: world_history, us_history, european_history)
- Geography: 20 questions (from MMLU: geography, global_facts)
- Logic: 20 questions (from MMLU: formal_logic, philosophy, logical_fallacies)

**Ground Truth Validation**:
- Source: MMLU benchmark dataset (Hendrycks et al., 2021)
- Validation: Expert-validated questions from academic exams, AP tests, and professional certifications
- Quality: All questions have unambiguous correct answers verified by subject matter experts
- **No LLM involvement** in ground truth determination (MMLU created before GPT-4/Claude)

**Question Selection Criteria**:
- Random sampling from MMLU test set (seed=42 for reproducibility)
- Balanced across 5 domains (20 questions each)
- 4-choice format (A, B, C, D)
- Medium difficulty level (college/advanced high school)
```

**Section 7 - References**:

Add:
```markdown
- Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D., & Steinhardt, J. (2021).
  Measuring Massive Multitask Language Understanding.
  In International Conference on Learning Representations (ICLR).
  https://arxiv.org/abs/2009.03300
```

### **Update DESIGN_RATIONALE.md**

**Section 4.2 - Ground Truth Validation Protocol**:

Replace with:

```markdown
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
```

---

## Cost and Time Comparison

| Approach | Cost | Time | Rigor | Circularity Risk |
|----------|------|------|-------|-----------------|
| **Custom + Expert Panel** | $300-500 | 2-3 weeks | High | None |
| **Custom + LLM Validation** | $50 | 1 day | Low | **HIGH** ❌ |
| **MMLU Benchmark** | **$0** | **Immediate** | **Very High** | **None** ✅ |
| **Hybrid Multi-Dataset** | $0 | 2-3 days | High | None |

---

## Final Recommendation

### **Use MMLU Benchmark Dataset**

**Action Items**:
1. Download MMLU dataset: https://github.com/hendrycks/test
2. Update `experiment.py` with `load_mmlu_dataset()` function
3. Update PRE_REGISTRATION.md Section 2.2
4. Update DESIGN_RATIONALE.md Section 4.2
5. Add Hendrycks et al. (2021) citation
6. Note MMLU usage in abstract/introduction

**Benefits**:
- ✅ Zero cost, immediate availability
- ✅ No circularity (human-validated)
- ✅ Scientifically rigorous
- ✅ Enables benchmark comparison
- ✅ Perfect format match
- ✅ All domains covered

**Trade-offs**:
- ⚠️ Possible training data contamination (doesn't invalidate hypothesis)
- ⚠️ Cannot customize difficulty (MMLU is medium-hard)

---

## Implementation Checklist

- [ ] Download MMLU dataset
- [ ] Implement `load_mmlu_dataset()` in experiment.py
- [ ] Test dataset loading (verify 100 questions, 20 per domain)
- [ ] Update PRE_REGISTRATION.md validation section
- [ ] Update DESIGN_RATIONALE.md validation section
- [ ] Add MMLU citation to references
- [ ] Update OSF files with new validation approach
- [ ] Re-register on OSF (or add addendum if already registered)
