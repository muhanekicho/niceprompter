# OSF Submission Checklist

**Submission Date**: October 15, 2025
**Study Title**: Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models

---

## ✅ Document Updates Completed

### 1. PRE_REGISTRATION.md
- ✅ Updated title to "Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models"
- ✅ Updated date from placeholder to "October 15, 2025"
- ✅ Corrected model names:
  - GPT-4o → GPT-5 (`gpt-5-2025-08-07`)
  - Grok-2 → Grok-4 Fast (`grok-4-fast-reasoning`)
- ✅ Updated all model references in hypotheses and statistical analysis sections

### 2. DESIGN_RATIONALE.md
- ✅ Added study title as subtitle
- ✅ Updated estimated cost from $100-150 to ~$4.20
- ✅ Corrected model names in three-way ANOVA section
- ✅ Updated total budget from $400-650 to $304-504
- ✅ Updated cost justification in decision log

### 3. README.md
- ✅ Updated main title to new study name
- ✅ Updated expected cost from $100-150 to ~$4.20
- ✅ Changed "Grok-2" references to "Grok-4 Fast"
- ✅ Updated citation BibTeX with new title and key

### 4. experiment.py
- ✅ Already uses correct model identifiers:
  - `gpt-5-2025-08-07`
  - `claude-sonnet-4-5-20250929`
  - `grok-4-fast-reasoning`
- ✅ No title changes needed (no hardcoded references)

### 5. requirements.txt
- ✅ No changes needed (dependency versions correct)

---

## 📋 Model Configuration (Verified)

| Model | Identifier | API Provider | Status |
|-------|-----------|--------------|--------|
| GPT-5 | `gpt-5-2025-08-07` | OpenAI | ✅ Correct |
| Claude Sonnet 4.5 | `claude-sonnet-4-5-20250929` | Anthropic | ✅ Correct |
| Grok-4 Fast (Reasoning) | `grok-4-fast-reasoning` | xAI | ✅ Correct |

---

## 💰 Cost Summary (Updated)

**Per-model costs** (~6,000 queries each):
- GPT-5: ~$1.35
- Claude Sonnet 4.5: ~$2.70
- Grok-4 Fast: ~$0.15

**Total experiment cost**: ~$4.20 USD

**Total project cost** (with expert validation): $304-504 USD

---

## 📝 Timestamp Information

**Question**: Should we note the submission time, or is that timestamped within the OSF system?

**Answer**: OSF automatically timestamps all submissions with the exact date and time when you upload the pre-registration. You only need to include the date (October 15, 2025) in your documents - the platform will record the precise submission time automatically.

**Standard Practice**: Pre-registration documents typically include only the date, not the time, as the OSF system provides the authoritative timestamp.

---

## 🎯 Ready for OSF Submission

All five documents are now:
- ✅ Using the correct study title
- ✅ Using the correct model identifiers
- ✅ Using the correct submission date (October 15, 2025)
- ✅ Displaying accurate cost estimates
- ✅ Internally consistent across all files

### Files to Upload to OSF:

1. **PRE_REGISTRATION.md** - Primary pre-registration protocol
2. **DESIGN_RATIONALE.md** - Supporting documentation for design decisions
3. **experiment.py** - Executable experiment code
4. **requirements.txt** - Dependency specifications
5. **README.md** - Setup and replication guide

### Additional Recommendations:

- **Before submitting**: Test API connectivity with `python3 test_api_connectivity.py` (if user approves running it)
- **After pre-registration**: Run pilot study with 20 questions to validate setup
- **OSF organization**: Create project with clear folder structure (code/, docs/, data/)
- **License**: Specify MIT for code, CC-BY-4.0 for data in OSF project settings

---

---

## 🔗 OSF Registration Information

**OSF Project Link**: https://osf.io/3y9gb/
**Registration Date**: October 15, 2025
**Registration DOI**: [Will be generated after registration is finalized]

**Link documented in**:
- ✅ PRE_REGISTRATION.md (bottom of document)
- ✅ DESIGN_RATIONALE.md (Section 9.1)
- ✅ README.md (Citation, Contact, Scientific Rigor sections)
- ✅ OSF_SUBMISSION_CHECKLIST.md (this document)

---

**Status**: ✅ **PRE-REGISTERED ON OSF**

All documents are up-to-date, consistent, and properly formatted with OSF registration link included.
