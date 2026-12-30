"""Read-only snapshot integrity and cross-reference checks for this audit."""
from pathlib import Path
from collections import Counter
import csv,json,re,hashlib
out=Path(__file__).resolve().parent
root=out.parent
def rows(name):
    with (out/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def read(name):
    return (out/name).read_text(encoding='utf8')
for p in out.glob('*.json'):
    json.loads(read(p.name))
for p in out.glob('*.py'):
    compile(read(p.name),str(p),'exec')
for p in out.glob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',read(p.name)):
        if link.startswith(('https://','#')): continue
        assert (out/link).is_file(),link
inventory=rows('inventory.csv')
assert len(inventory)==116 and sum(int(row['in_git']) for row in inventory)==87
for row in inventory:
    assert hashlib.sha256((root/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
reg=rows('issue-register.csv')
assert [r['ID'] for r in reg]==[f'R{n:02}' for n in range(1,47)]
assert [r['ID'] for r in reg]==re.findall(r'^## (R\d+)$',read('issue-register.md'),re.M)
assert Counter(r['Severity'] for r in reg)==dict(CRITICAL=7,HIGH=27,MEDIUM=10,LOW=1,INFORMATIONAL=1)
assert Counter(r['Priority'] for r in reg)==dict(P0=13,P1=26,P2=5,P3=2)
for row in reg:
    assert len(row)==13 and all(row.values())
    for field in ['Finding','Evidence','Root cause','Impact','Reproduction or review','Remediation and acceptance']:
        assert row[field] in read('issue-register.md'),(row['ID'],field)
    for loc in row['Location'].split(' + '):
        path,_,numbers=loc.partition(':')
        matches=list(root.glob(path))
        assert matches and all(p.is_file() for p in matches),loc
        if numbers:
            length=len(matches[0].read_bytes().splitlines())
            assert all(int(n)<=length for n in re.findall(r'\d+',numbers)),(row['ID'],loc,length)
assert len(rows('thresholds.csv'))==135 and len(rows('fits.csv'))==80 and len(rows('replicates.csv'))==90
assert len(re.findall(r'^## \d+\.',read('REPORT.md'),re.M))==14
assert len(json.loads(read('worker.json'))['runs'])==3
assert 'built in' in read('frontend-build.txt')
print('Verified 116 source/input digests, 46 register entries, evidence shapes, 14 sections and local links.')
