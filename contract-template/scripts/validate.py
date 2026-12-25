"""Validate specification structure, not business behavior. Requires Python 3 and Ruby YAML."""
from pathlib import Path
import json,re,subprocess,sys
root=Path(__file__).resolve().parent.parent
files=list(root.rglob('*.md'));targets={p.relative_to(root).with_suffix('').as_posix():p for p in files}
ids={};errors=[]
examples={};reals={}
def load_yaml(text):
    return json.loads(subprocess.check_output(['ruby','-ryaml','-rjson','-e','puts JSON.generate(YAML.safe_load(STDIN.read, permitted_classes: [], aliases: false))'],input=text,text=True))
def resolve(target):
    target=target.split('|')[0].split('#')[0].replace('\\','/').strip()
    if not target:return True
    if (root/target).is_file() or target in targets:return True
    return sum(p.stem==target for p in files)==1
for p in files:
    text=p.read_text()
    if not text.startswith('---\n') and re.match(r'^(RULE|FLOW|TERM|ENT|REL|STATE|Q)-',p.stem):
        errors.append(f'Missing frontmatter in {p.relative_to(root)}: an ID note without frontmatter escapes validation and every property view')
    if text.startswith('---\n'):
        try:
            props=load_yaml(text.split('---\n',2)[1]);id=props.get('id')
            if id:
                if id in ids:errors.append(f'Duplicate ID {id}')
                ids[id]=p
                if p.stem!=id:errors.append(f'ID/filename mismatch: {p}')
                if not props.get('type') or not props.get('title'):errors.append(f'Missing metadata: {p}')
                if props.get('type') and props['type'] not in ('term','entity','relationship','state','rule','flow','question'):errors.append(f'Invalid type: {p}')
                if props.get('decision') and props['decision'] not in ('proposed','approved','superseded'):errors.append(f'Invalid decision: {p}')
                if props.get('delivery') and props['delivery'] not in ('not checked','missing','partial','implemented','verified'):errors.append(f'Invalid delivery: {p}')
                if props.get('type')=='question' and props.get('status') and props['status'] not in ('open','deferred','resolved'):errors.append(f'Invalid status: {p}')
                (examples if props.get('example') else reals).setdefault(p.parent,set()).add(p)
                related=props.get('related')
                if related:
                    for link in (related if isinstance(related,list) else [related]):
                        inner=re.match(r'\[\[([^\]]+)\]\]',str(link).strip())
                        if not inner:errors.append(f'Related entry without wikilink in {p.relative_to(root)}: {link}');continue
                        target=inner.group(1).split('|')[0].split('#')[0].strip()
                        if target==p.stem:errors.append(f'Self-link in {p.relative_to(root)}: {link}')
                for line in text.splitlines():
                    rm=re.match(r'^Related:\s*(.+)$',line)
                    if rm:
                        for link in re.findall(r'\[\[([^\]]+)\]\]',rm.group(1)):
                            if link.split('|')[0].split('#')[0].strip()==p.stem:errors.append(f'Self-link in {p.relative_to(root)}: [[{link}]]')
                body=None
                for line in text.splitlines():
                    m=re.match(r'^(Decision(?: status)?|Status):\s*(.+)$',line)
                    if m:
                        value=re.split(r'affects\s*:',m.group(2).strip(),maxsplit=1,flags=re.I)[0]
                        word=re.split(r'\s*->\s*',value.strip())[-1]
                        w=re.match(r'[A-Za-z]+',word)
                        if w:
                            body=(m.group(1),w.group(0));break
                if body:
                    key='decision' if body[0].startswith('Decision') else 'status'
                    want=str(props.get(key,'')).lower()
                    got=body[1].lower()
                    if want and want!=got:errors.append(f'Status mismatch in {p.relative_to(root)}: frontmatter {key}={want}, body says {got}')
                for line in text.splitlines():
                    dm=re.match(r'^Delivery:\s*(.+)$',line)
                    if dm:
                        raw=dm.group(1).strip()
                        val=re.split(r'\s*[—–]|\(|;\s|\.\s',raw)[0].strip().rstrip('.').lower()
                        if val not in ('not checked','missing','partial','implemented','verified'):errors.append(f'Invalid body delivery value in {p.relative_to(root)}: {raw}')
                        elif props.get('delivery') and str(props['delivery']).lower()!=val:errors.append(f'Delivery mismatch in {p.relative_to(root)}: frontmatter {props["delivery"]}, body says {val}')
                        break
        except Exception as e:errors.append(f'YAML error {p}: {e}')
    for target in re.findall(r'\[\[([^\]]+)\]\]',text):
        if not resolve(target):errors.append(f'Broken link in {p.relative_to(root)}: {target}')
vpath=root/'values.yaml'
if vpath.is_file():
    for line in vpath.read_text().splitlines():
        m=re.search(r'#.*?\b(RULE-\w+)\s+(?:is\s+)?pending\b|#.*?\bpending\s+(?:on|for)\s+(RULE-\w+)\b',line,re.I)
        if m:
            rid=(m.group(1) or m.group(2)).upper()
            owner=ids.get(rid)
            if owner and (root/owner).is_file():
                oprops=load_yaml((root/owner).read_text().split('---\n',2)[1])
                if oprops.get('decision')=='approved':errors.append(f'Pending marker not reconciled in {vpath.relative_to(root)}: entry still says pending for {rid}, which is approved')
            else:errors.append(f'Pending marker names unknown rule ID {rid} in {vpath.relative_to(root)}')
for p in list(root.glob('*.yaml'))+list(root.rglob('*.base')):
    try:load_yaml(p.read_text())
    except Exception as e:errors.append(f'YAML error {p}: {e}')
for p in root.rglob('*.canvas'):
    c=json.loads(p.read_text());nodes=c.get('nodes',[]);edges=c.get('edges',[])
    all_ids=[x['id'] for x in nodes+edges];node_ids={x['id'] for x in nodes}
    if len(all_ids)!=len(set(all_ids)):errors.append(f'Duplicate Canvas IDs: {p}')
    for n in nodes:
        if n['type']=='file' and not (root/n['file']).is_file():errors.append(f'Canvas missing file: {n}')
    for e in edges:
        if e['fromNode'] not in node_ids or e['toNode'] not in node_ids:errors.append(f'Canvas dangling edge: {e}')
for d in reals:
    for p in sorted(examples.get(d,())):errors.append(f'Unreplaced template example: {p.relative_to(root)} (real notes exist in this folder; replace or remove the example)')
index_for={'rules':'rules.md','questions':'rules.md','flows':'flows.md','terms':'glossary.md','domain':'domain.md'}
index_text={}
for name in set(index_for.values()):
    ip=root/name
    if ip.is_file():index_text[name]=ip.read_text()
for stem,owner in ids.items():
    idx=index_for.get(owner.parent.name)
    if idx and idx in index_text and f'[[{stem}' not in index_text[idx]:errors.append(f'Index missing note in {idx}: [[{stem}]]')
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(ids)} unique specification IDs; frontmatter, vocabularies, indexes, YAML, wikilinks and Canvas references resolve in {root.name}.')
