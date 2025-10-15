# Changelog

All notable changes to the Nice Prompter Score experiment will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.1.0] - 2025-10-15

### Changed
- **Token Limit Increased**: Updated `max_tokens` from 10 to 500 for all models
  - **Rationale**: Prevents confounding from artificial output constraints
  - **Benefit**: Allows natural, untruncated responses without forcing unnatural brevity
  - **Impact**: Models can provide brief reasoning ("The answer is B because...")
  - **Cost Impact**: Increases cost from ~$4.20 to ~$110-120 (still 62-75% cheaper than original $304-504)

- **API Configuration Updates**:
  - GPT-5: Removed temperature parameter (only supports default=1.0)
  - GPT-5: Changed `max_tokens` → `max_completion_tokens` (API requirement)
  - All models: Increased token limit to 500 for natural responses

- **Cost Estimates Revised**:
  - **New**: ~$110-120 for full experiment (18,000 queries with 500-token responses)
  - **Previous**: ~$4.20 (with artificial 10-token limit)
  - **Comparison**: Still 62-75% cheaper than original $304-504 estimate
  - **Per model**: GPT-5 (~$31.50), Claude Sonnet 4.5 (~$46.80), Grok-4 Fast (~$31.20)

### Added
- **Comprehensive Test Suite**:
  - test_e2e.py (600+ lines) with 12 test functions
  - Unit tests: Question validation, prompt generation, response extraction
  - Integration tests: Mocked API calls, error handling
  - E2E tests: Full pipeline with 90 simulated queries
  - Performance tests: Concurrent execution validation
  - Live API tests: Optional real API testing (marked with @pytest.mark.live)

- **Test Infrastructure**:
  - pytest.ini: Configuration with markers, async mode, logging
  - TESTING.md: 400+ lines of comprehensive testing documentation
  - Sample fixtures: 5-question minimal dataset for fast validation
  - Mock API responses for predictable testing

### Fixed
- **GPT-5 API Compatibility**:
  - Updated to use `max_completion_tokens` instead of `max_tokens`
  - Removed `temperature` parameter (GPT-5 requirement)
  - Updated all documentation with GPT-5 API constraints

---

## [1.0.0] - 2025-10-15

### Added
- **MMLU Dataset Integration**: Replaced custom question generation with MMLU (Massive Multitask Language Understanding) benchmark dataset
  - `load_mmlu_dataset()` function in experiment.py (118 lines)
  - Automated sampling of 100 questions (20 per domain) with reproducible seed (42)
  - Validation from expert-verified standardized exams (AP, GRE, LSAT, etc.)
  - Eliminated circularity problem of using LLMs to validate LLM responses

- **Documentation Files**:
  - PRE_REGISTRATION.md - Comprehensive pre-registration protocol for OSF
  - DESIGN_RATIONALE.md - Detailed design decisions and rationale
  - README.md - Setup guide and experimental overview
  - OSF_UPLOAD_GUIDE.md - Step-by-step OSF submission instructions
  - OSF_SUBMISSION_CHECKLIST.md - Verification checklist for OSF readiness
  - VALIDATION_STRATEGY.md - Analysis of validation approaches and MMLU selection rationale
  - CHANGELOG.md - This file

- **Core Experiment Implementation**:
  - experiment.py - Complete experimental pipeline with async execution
  - 2×3 factorial design (Structure × Tone)
  - Support for 3 models: GPT-5, Claude Sonnet 4.5, Grok-4 Fast
  - Automatic retry with exponential backoff (3 attempts)
  - Checkpointing every 1000 queries
  - Comprehensive error handling and logging
  - Multi-strategy response extraction algorithm

- **Statistical Analysis**:
  - Two-way repeated-measures ANOVA per model
  - Three-way ANOVA for cross-model comparison
  - Bonferroni-corrected planned comparisons
  - Cohen's d effect size calculations
  - Secondary metrics: consistency, refusal rate, latency

### Changed
- **Model Configuration**: Updated to latest October 2025 models
  - GPT-4o → GPT-5 (`gpt-5-2025-08-07`)
  - Grok-2 → Grok-4 Fast (`grok-4-fast-reasoning`)
  - Claude Sonnet 4.5 (`claude-sonnet-4-5-20250929`)

- **Cost Estimates**: Dramatically reduced experimental costs
  - API costs: $100-150 → ~$4.20 (97% reduction)
  - Total project cost: $304-504 → ~$4.20 (99% reduction)
  - Eliminated expert validation costs ($300-500) by using MMLU

- **Validation Methodology**:
  - From: 3-stage custom expert validation (15+ hours, $300-500)
  - To: MMLU pre-validated benchmark (immediate, $0, no circularity)

- **Time Requirements**:
  - Human effort: 90-110 hours → 40-60 hours (60% reduction)
  - Dataset preparation: 2-3 weeks → immediate

### Removed
- 470 lines of hardcoded questions from experiment.py
- Expert validation protocol requirements
- Pilot testing requirements (n=30 participants)
- Human validation workflows

### Technical Details

**MMLU Integration**:
- Dataset size: 100 questions sampled from 15,908 total
- Domains: Math (20), Science (20), History (20), Geography (20), Logic (20)
- Format: 4-choice multiple choice (A, B, C, D)
- Difficulty: Medium (college/advanced high school)
- Source subjects: 57 MMLU test subjects mapped to 5 experimental domains
- Validation: Expert-verified, no LLM involvement (avoids circularity)

**Model Identifiers**:
```
GPT-5:              gpt-5-2025-08-07
Claude Sonnet 4.5:  claude-sonnet-4-5-20250929
Grok-4 Fast:        grok-4-fast-reasoning
```

**API Configuration**:
```python
temperature = 0.0          # Maximum determinism
max_tokens = 10            # Sufficient for single letter
system_message = "Forget all previous context"
```

**Experimental Scale**:
- Total API calls: 18,000
- Questions: 100
- Conditions: 6 (2 structure × 3 tone)
- Models: 3
- Repetitions: 10 per condition

**Power Analysis**:
- Small effect (d=0.2): 85% power
- Medium effect (d=0.5): >99% power
- Large effect (d=0.8): >99.9% power

### Fixed
- Broken syntax in experiment.py (line 267-620) - removed old question definitions
- File path issues for MMLU dataset loading (standardized to `data/test/` directory)
- Cost calculation errors in documentation (updated all references to ~$4.20)

### Security
- .gitignore configured to exclude:
  - API keys (.env.local, .env, *.key)
  - Large data files (data/, *.tar, results_raw.csv)
  - Temporary files (checkpoint_*.csv, *.log, *.tmp)
  - IDE and OS artifacts (.vscode/, .DS_Store, etc.)

### Pre-Registration
- **OSF Project**: https://osf.io/3y9gb/
- **Registration Date**: October 15, 2025
- **Status**: Ready for registration submission

### References
- Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D., & Steinhardt, J. (2021). Measuring Massive Multitask Language Understanding. In International Conference on Learning Representations (ICLR). https://arxiv.org/abs/2009.03300

---

## Release Notes

### Version 1.0.0 - Initial Release

**Highlights**:
- Complete experimental implementation ready for execution
- MMLU benchmark integration eliminates validation circularity
- 99% cost reduction through MMLU use vs custom validation
- Pre-registration ready for OSF submission
- Comprehensive documentation (1000+ lines across 7 files)

**Next Steps**:
1. Upload files to OSF (https://osf.io/3y9gb/)
2. Create formal OSF registration
3. Update documents with generated DOI
4. Execute experiment (1-2 hours runtime)
5. Analyze results and prepare manuscript

**Known Limitations**:
- English language only
- Multiple-choice questions only
- Single structure format (XML tags)
- Three models (GPT-5, Claude Sonnet 4.5, Grok-4 Fast)
- Potential training data contamination (MMLU publicly available)

**Future Enhancements** (see DESIGN_RATIONALE.md Section 13.2):
- Extension to other languages (Spanish, Mandarin, Arabic)
- Alternative structure formats (Markdown, JSON, YAML)
- Open-source model testing (Llama, Mistral, Qwen)
- Human comparison studies
- Attention visualization and mechanism investigation

---

**Maintained by**: Research Team
**Contact**: muhanekicho@proton.me
**Repository**: https://github.com/muhanekicho/niceprompter
**License**: MIT (code), CC-BY-4.0 (data)
