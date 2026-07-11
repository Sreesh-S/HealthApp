# TODO: Fix Data Extraction Bug in Django Health App

## Approved Plan
1. Update REFERENCE_RANGES in views.py with full gender-aware ranges as specified.
2. Enhance clean_extracted_text to remove all headers/footers, patient info, lab details, and normalize text.
3. Rewrite extract_blood_values for line-based parsing: split into lines, find parameter lines, extract value from same/next line, collect all, keep latest per parameter.
4. Update normal_ranges in ml_utils.py to mirror REFERENCE_RANGES.
5. Add Thyroid group to PARAMETER_GROUPS with TSH.
6. Update TODO.md with implementation steps.
7. Test extraction with SREELAKSHMI text for correct values.
8. Verify overall prediction is Normal (100%).

## Implementation Steps
- [ ] Update REFERENCE_RANGES in reports/views.py with gender-aware ranges.
- [ ] Enhance clean_extracted_text in reports/views.py to remove headers/footers, patient/lab info.
- [ ] Rewrite extract_blood_values in reports/views.py for line-based, anchored patterns, latest occurrence.
- [ ] Update normal_ranges in reports/ml_utils.py to match REFERENCE_RANGES.
- [ ] Add Thyroid group to PARAMETER_GROUPS in reports/ml_utils.py.
- [ ] Run unit tests for extraction with SREELAKSHMI text.
- [ ] Simulate upload and verify saved values and Normal (100%) prediction.
- [ ] Confirm UI shows correct statuses.
