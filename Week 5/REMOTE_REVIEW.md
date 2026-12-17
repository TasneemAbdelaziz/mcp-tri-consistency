# Week 5 | Remote operation review

## For authors before scoring

Open **Reference_Review_57.xlsx** only. It is a byte-identical copy of the original review workbook at 6b5d387. Avoid the prediction archives until the decisions are recorded. Check each draft against the cited source. Decide on the nine supported development drafts and the 22 holdout drafts with evidence. Leave seven rows marked no reference blank, including h05 and h45. For agreement enter Y and initials. For disagreement enter N, the replacement label and initials. Choose no reference if a citation is insufficient. Document ambiguity in the comment column. Save a separate reviewed copy.

## For the analyst

Keep the two archives separate. Remote497_Evidence_v2.zip contains the exploratory 497-tool screen and post-hoc evidence checks. Start with README_V2.md. Remote_Holdout57.zip contains the separate 57-site run, including predictions. The 33 HTTP controls test recognition of verb-based labels. Semantic accuracy and the adoption decision remain pending. The frozen detector and manuscript are unchanged.

Keep import_reviews.py beside Remote_Holdout57.zip. Use Python 3.11+ and openpyxl.

    python import_reviews.py reviewed.xlsx

The importer checks the archive digest and the workbook against the original key. It lists pending IDs without showing predictions. After all decisions are present it runs the existing scoring script in a temporary copy, preserving the original archive. It checks fields and cannot authenticate signatures. Keep reviewer comments and the original signed workbook separately. Retain the date of review and record any prediction exposure.
