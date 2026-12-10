import json, os

BASE = os.path.expanduser('~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-factorial')
TARGET = 35000
LONGEST = [8, 9, 10, 21, 26, 30, 36, 39, 41, 53, 54, 71, 72, 82, 86]

data = json.load(open('/tmp/CUAD_v1.json'))['data']

def split_chunks(text, target):
    paras = text.split('\n\n')
    chunks, cur = [], ''
    for p in paras:
        if len(p) > target:
            # flush current, then hard-split the over-long paragraph
            if cur:
                chunks.append(cur)
                cur = ''
            for s in range(0, len(p), target):
                chunks.append(p[s:s + target])
            continue
        sep = '\n\n' if cur else ''
        if len(cur) + len(sep) + len(p) <= target:
            cur += sep + p
        else:
            chunks.append(cur)
            cur = p
    if cur:
        chunks.append(cur)
    return chunks

os.makedirs(os.path.join(BASE, 'chunks_35k'), exist_ok=True)
manifest = {}
for i in LONGEST:
    title = data[i]['title']
    text = data[i]['paragraphs'][0]['context']
    chunks = split_chunks(text, TARGET)
    # sanity: chunks rejoin to the original text (hard-split pieces excepted:
    # verify total chars instead)
    assert sum(len(c) for c in chunks) + 2 * (len(chunks) - 1) >= len(text) - 5
    files = []
    for j, c in enumerate(chunks):
        fn = f'c{i}_chunk{j}.txt'
        with open(os.path.join(BASE, 'chunks_35k', fn), 'w') as f:
            f.write(c)
        files.append(fn)
    manifest[str(i)] = {
        'title': title,
        'chars': len(text),
        'n_chunks': len(chunks),
        'chunk_chars': [len(c) for c in chunks],
        'files': files,
    }
    print(i, title[:50], 'chars', len(text), 'n_chunks', len(chunks),
          'max', max(len(c) for c in chunks), 'min', min(len(c) for c in chunks))

with open(os.path.join(BASE, 'chunks_35k_manifest.json'), 'w') as f:
    json.dump(manifest, f, indent=1)

# copy questions file
import shutil
shutil.copy(os.path.expanduser(
    '~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v4/questions_v4.json'),
    os.path.join(BASE, 'questions_middle_35k.json'))
print('total 35k chunks:', sum(v['n_chunks'] for v in manifest.values()))

# v4 per-contract numbers for the 15, for reference
v4 = json.load(open(os.path.expanduser(
    '~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v4/score_v4.json')))
pc = v4['per_contract_v4']
tot_tp = tot_fp = tot_fn = tot_tn = 0
for i in LONGEST:
    r = pc[str(i)]
    tot_tp += r['tp']; tot_fp += r['fp']; tot_fn += r['fn']; tot_tn += r['tn']
    print('v4 c%-3d acc %.4f tp %d fp %d fn %d' % (i, r['accuracy'], r['tp'], r['fp'], r['fn']))
n = tot_tp + tot_fp + tot_fn + tot_tn
print('v4 same-15 subset: acc %.4f f1 %.4f (TP %d FP %d FN %d TN %d, n=%d)' % (
    (tot_tp + tot_tn) / n,
    2 * tot_tp / (2 * tot_tp + tot_fp + tot_fn),
    tot_tp, tot_fp, tot_fn, tot_tn, n))
