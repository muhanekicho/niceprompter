# OSF Upload Guide

**Project Link**: https://osf.io/3y9gb/

---

## Files to Upload

### **Core Pre-Registration Materials** (Upload First)

1. **PRE_REGISTRATION.md**
   - Primary pre-registration protocol
   - Required for OSF registration
   - Upload to: `/` (project root)

2. **DESIGN_RATIONALE.md**
   - Supporting documentation
   - Detailed design decisions
   - Upload to: `/docs/`

### **Code and Implementation**

3. **experiment.py**
   - Executable experiment code
   - Upload to: `/code/`

4. **requirements.txt**
   - Python dependencies
   - Upload to: `/code/`

5. **README.md**
   - Setup and replication guide
   - Upload to: `/` (project root) or `/code/`

### **Optional Supporting Materials**

6. **test_api_connectivity.py** (if created)
   - API testing script
   - Upload to: `/code/`

7. **OSF_SUBMISSION_CHECKLIST.md**
   - Verification document
   - Upload to: `/docs/`

---

## Where to Upload on OSF

### Step-by-Step Upload Process

**1. Navigate to Your Project**
- Go to https://osf.io/3y9gb/
- Click on the "Files" tab

**2. Create Folder Structure** (Recommended)
```
/NicePrompterScore (root)
├── PRE_REGISTRATION.md          ← Main pre-registration
├── README.md                     ← Project overview
├── /docs/
│   ├── DESIGN_RATIONALE.md      ← Design documentation
│   └── OSF_SUBMISSION_CHECKLIST.md
└── /code/
    ├── experiment.py             ← Main experiment
    ├── requirements.txt          ← Dependencies
    └── test_api_connectivity.py  ← Testing script
```

**3. Upload Files**

**Option A: Drag and Drop**
- Click "OSF Storage" in the Files panel
- Drag files from your computer directly into the browser
- Upload into appropriate folders

**Option B: Upload Button**
- Click "Upload" button in Files panel
- Select files from your computer
- Choose destination folder

**4. Create Folders**
- In Files panel, click "Create Folder"
- Name folders: `docs`, `code`
- Upload files into respective folders

---

## Recommended Upload Order

### **Phase 1: Pre-Registration Materials** (Do This First)
1. Upload `PRE_REGISTRATION.md` to root
2. Upload `DESIGN_RATIONALE.md` to `/docs/`

### **Phase 2: Create Registration**
1. Go to "Registrations" tab
2. Click "New Registration"
3. Choose "OSF Preregistration" template
4. Fill in the form (can reference uploaded PRE_REGISTRATION.md)
5. Submit registration

**Important**: Once registered, the registration snapshot is frozen and timestamped.

### **Phase 3: Code and Documentation**
1. Upload `experiment.py` to `/code/`
2. Upload `requirements.txt` to `/code/`
3. Upload `README.md` to root
4. Upload `test_api_connectivity.py` to `/code/` (optional)

---

## OSF Registration Process

### **Creating the Formal Registration**

After uploading files, create the official pre-registration:

1. **Navigate to Registrations Tab**
   - Click "Registrations" in your project

2. **Start New Registration**
   - Click "New Registration"
   - Choose template: **"OSF Preregistration"**

3. **Fill Out Template**

   The OSF template has these sections (you can copy from PRE_REGISTRATION.md):

   - **Study Information**
     - Title: "Nice Prompter Score: Evaluating Structured Versus Unstructured Prompting in Large Language Models"
     - Description: Copy from PRE_REGISTRATION.md Section 1.1

   - **Hypotheses**
     - Copy H1, H2, H3 from Section 1.2

   - **Design Plan**
     - Study Type: Experimental, 2×3 factorial
     - Blinding: None (automated)
     - Copy from Section 4

   - **Sampling Plan**
     - Sample size: 18,000 API calls
     - Data collection: Copy from Section 2

   - **Variables**
     - Copy IV1, IV2, IV3, DV from Section 3

   - **Analysis Plan**
     - Statistical models: Two-way ANOVA
     - Copy from Section 5

   - **Other**
     - Upload supplementary files (link to uploaded docs)

4. **Review and Submit**
   - Preview registration
   - Click "Register" to create timestamped, frozen registration
   - **This creates the DOI** (update PRE_REGISTRATION.md with DOI once generated)

---

## After Registration

### **What Gets Timestamped**
- The registration form responses (frozen, immutable)
- Linked files at time of registration (snapshot)
- Registration DOI generated

### **What You Can Still Update**
- Files in the main project (not the registration)
- Project wiki and description
- Add new files (results, analysis) after experiment

### **Update DOI in Documents**
Once registration is complete, OSF will generate a DOI like:
`10.17605/OSF.IO/3Y9GB`

Update this in:
- PRE_REGISTRATION.md (line 328)
- README.md citation
- DESIGN_RATIONALE.md

---

## Visibility and Permissions

### **Recommended Settings**

**Before Registration:**
- Project visibility: **Private** or **Public** (your choice)
- Files: Can be private until registration

**After Registration:**
- Registration: **Public** (standard for pre-registration)
- Make registration public immediately after submitting

**After Experiment:**
- Upload results to project (not registration)
- Make all data public upon publication

---

## Post-Experiment Data Upload

### **After Running Experiment** (Later)

Create new folders and upload:

```
/data/
├── dataset.json              ← 100 questions
├── results_raw.csv           ← 18,000 responses
└── summary.json              ← Statistical results

/analysis/
├── statistical_analysis.py   ← Analysis code
└── figures/                  ← Visualization outputs
```

---

## Checklist

### **Before Registration**
- [ ] Upload PRE_REGISTRATION.md
- [ ] Upload DESIGN_RATIONALE.md
- [ ] Upload experiment.py
- [ ] Upload requirements.txt
- [ ] Upload README.md
- [ ] Verify all files uploaded correctly
- [ ] Check folder organization

### **Registration**
- [ ] Click "Registrations" tab
- [ ] Create new registration (OSF Preregistration template)
- [ ] Fill out all required fields
- [ ] Link to uploaded supporting documents
- [ ] Preview registration
- [ ] Submit registration
- [ ] Make registration public
- [ ] Copy generated DOI

### **After Registration**
- [ ] Update PRE_REGISTRATION.md with DOI
- [ ] Update README.md citation with DOI
- [ ] Verify registration is public and accessible
- [ ] Test that all links work

---

## Common Questions

**Q: Can I update files after registration?**
A: You can update files in the main project, but the registration snapshot is frozen. This is by design - the registration preserves your pre-experiment plans.

**Q: Should I make files public immediately?**
A: Your choice before registration. The registration itself should be public. Make all files public by publication time.

**Q: What if I find an error after registering?**
A: You can add an addendum to the registration explaining any updates. The original stays frozen for transparency.

**Q: Do I need to upload data before registering?**
A: No! You're pre-registering BEFORE collecting data. Upload results after the experiment.

---

## Quick Reference

**Your OSF Project**: https://osf.io/3y9gb/

**Upload Locations**:
- Root: PRE_REGISTRATION.md, README.md
- `/docs/`: DESIGN_RATIONALE.md
- `/code/`: experiment.py, requirements.txt

**Next Steps**:
1. Upload files to project
2. Create formal registration
3. Submit and make public
4. Update documents with DOI
5. Run experiment
6. Upload results

---

**Need Help?**
- OSF Support: https://help.osf.io/
- OSF Guides: https://help.osf.io/hc/en-us/categories/360001530634-Registrations
