"""Offline regression checks. No actual author decisions or model calls."""
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from evaluate_qwen import evaluate, score, reviewed

root, archive = map(Path,sys.argv[1:])
report = evaluate(root,archive)
assert report == json.loads(Path('qwen_summary.json').read_text())
assert report['semantic_scores'] is None
assert report['coverage']['semantic']['E3A+V']['resolved']==20
assert report['coverage']['paired']['E5+V']['resolved']==17
assert report['mask_changes']==['h10']
template = root/'data/results/remote_poc/reference_review_sheet.xlsx'
import openpyxl
ids = {r[0] for r in list(openpyxl.load_workbook(template)['Holdout (B)'].values)[1:]}
try:
    reviewed(template,template,ids)
except ValueError as e:
    assert 'Incomplete' in str(e)
else:
    raise AssertionError('Accepted drafts')
s = score({'x','y','z'},{'x':'read','y':'write','z':'delete'},
          {'x':'read','y':'write_non_additive'})
assert s['accuracy']==1 and s['correct_coverage']==2/3 and s['errors']['delete']['fn']==1
with TemporaryDirectory() as tmp:
    bad = Path(tmp)/'bad.zip'
    with ZipFile(archive) as src, ZipFile(bad,'w') as out:
        for name in src.namelist():
            data=src.read(name)
            if name=='E5_predictions.jsonl':
                data+=data.splitlines(keepends=True)[0]
            out.writestr(name,data)
    try:
        evaluate(root,bad)
    except ValueError as e:
        assert str(e)=='IDs E5'
    else:
        raise AssertionError('Accepted duplicate IDs')
print('Offline checks passed')
