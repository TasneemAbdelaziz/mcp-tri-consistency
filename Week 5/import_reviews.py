"""Run beside the original Remote_Holdout57.zip. Requires Python 3.11+ and openpyxl."""
import csv, hashlib, io, sys, zipfile, tempfile, subprocess, shutil
from pathlib import Path
import openpyxl
ROOT=Path(__file__).resolve().parent
SHA='f68a7a1eb5536ab61a68c7f869779ddcde2908747ecd78a9843af0868058f9bd'
labels={'read','write_additive','write_non_additive','delete','execute','network_only','no reference'}
def check(ok,msg):
    if not ok: raise ValueError(msg)
def validate(workbook,reference):
    rows={r['op_id']:r for r in csv.DictReader(io.StringIO(reference))}
    seen=set()
    pending=[]
    for tab,part in [('Development (A)','A development'),('Holdout (B)','B holdout')]:
        lines=iter(workbook[tab].values)
        headers=next(lines)
        check(headers[:11]==('op_id','repo','call','draft_label','provenance','evidence_kind','endpoint','source','quote','note','check_first'),'Unexpected fields')
        check(headers[11:14]==('author_confirm (Y/N)','author_label_if_N','author_initials'),'Decision columns changed')
        for line in lines:
            if not any(line):continue
            i=line[0]
            check(i in rows and i not in seen,'Unknown or duplicate row '+str(i))
            seen.add(i)
            r=rows[i]
            check(r['part']==part and all((v or '')==r[k] for k,v in zip(headers[:11],line)),f'{i} altered source or draft')
            confirm,alt,initials=[str(v or '').strip() for v in line[11:14]]
            confirm=confirm.upper()
            if r['draft_label']=='no reference':
                check(not confirm and not alt,i+' has no reference. Leave decision blank')
                continue
            if not confirm:
                check(not alt,i+' missing decision')
                pending.append(i)
                continue
            check(confirm in {'Y','N'} and initials and initials[0].isalpha(),i+' decision and initials required')
            check((confirm=='Y' and not alt) or (confirm=='N' and alt in labels),i+' incorrect alternative')
            r.update(zip(headers[11:14],[confirm,alt,initials]))
    check(seen==rows.keys(),'Missing rows')
    return list(rows.values()),pending
def main():
    archive=ROOT/'Remote_Holdout57.zip'
    check(hashlib.sha256(archive.read_bytes()).hexdigest()==SHA,'Archive changed')
    sheet=Path(sys.argv[1])
    with zipfile.ZipFile(archive) as z:
        rows,pending=validate(openpyxl.load_workbook(sheet),z.read('reference_review_sheet.csv').decode('utf-8-sig'))
        if pending:
            print('Awaiting decisions',len(pending),', '.join(pending))
            return
        dest=ROOT/('reviewed_'+hashlib.sha256(sheet.read_bytes()).hexdigest()[:12])
        check(not dest.exists(),'Output already exists')
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            z.extractall(tmp)
            with (Path(tmp)/'approved.csv').open('w',newline='',encoding='utf8') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            subprocess.run([sys.executable,'score.py','approved.csv'],cwd=tmp,check=True)
            dest.mkdir()
            for name in ['approved.csv','coverage.csv','metrics.csv','effects.csv','result.json']:
                shutil.copyfile(Path(tmp)/name,dest/name)
if __name__=='__main__':main()
