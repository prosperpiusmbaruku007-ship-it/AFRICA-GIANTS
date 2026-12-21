# W6 DISTRACTOR MINING (H11) — ONE KAGGLE CPU CELL, RUN BY THE FOUNDER — written 2026-12-21, NOT RUN

**DO NOT RUN YET.** The cell mines `docs/qwen17_authored_questions_v20/*.json`, which does not exist until the clean W6 session has authored the questions and the founder has approved the plan (stop point 1). It is run at **stop point 1b**, after the question files and their declared `answering_keys` are pushed. A cell run against an older push mines the older questions: the clone's HEAD is printed so the founder can see which.

**Accelerator: None. Internet: On (the e5 model downloads from Hugging Face). Secret: `AFRICA_GIANTS` attached (not read by this cell). ONE cell, pure Python, no `!` or `%` lines.** R46: no GPU; CPU cost is one encoding of about 1,300 short queries (a few minutes). Nothing is uploaded, landed or deployed; nothing is read from any sealed or burned set.

## What it does
`scripts/qwen17/w6_mine_distractors.py` reproduces the production retriever over the LANDED 383-row index and prints, per authored question, **ids, keys, ranks and scores only** (no question text, no fact text):
- the top-4 rows (rank, key, kind, score) after `chike.served_dedupe.top_rows_distinct`; the set `chike.core_v2.phrase.select_facts` selects (floor 0.80, margin 0.03, at most 3);
- the **H11 distractor**: the highest-ranked selected row that does not answer the question (the author declared the answering keys BEFORE mining; the artifact pins the sha256 of every input file); `distractor_valid` = rank <= 4 and score >= 0.80;
- the overlap shares (high band = >= 0.4 of the question's 4+-letter content words occur in the handed facts) for the distractor alone, the answering fact alone, and both together.
It aborts before encoding anything if a declared key is not in the index, if the index is not the 383-row landed one, or if the production selector constants have moved. It writes its artifact after every question and resumes from it.

## The cell
```python
import os, sys, subprocess

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'
if not os.path.isdir('AFRICA-GIANTS'):
    assert sh(['git', 'clone', URL]) == 0, 'clone failed'
os.chdir('AFRICA-GIANTS')
sh(['git', 'log', '--oneline', '-1'])            # must be the commit that holds docs/qwen17_authored_questions_v20 (read this line back to the session)
assert os.path.isdir('docs/qwen17_authored_questions_v20'), 'no authored questions in this clone: push them first'
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'sentence-transformers', 'numpy']) == 0
rc = sh([sys.executable, '-I', '-X', 'utf8', 'scripts/qwen17/w6_mine_distractors.py',
         '--questions', 'docs/qwen17_authored_questions_v20', '--out', '/kaggle/working/w6_mining.json'])
print('MINING EXIT CODE', rc, '(0 = every question mined; anything else: nothing is usable, read the last lines)')
```

## What to send back
Everything between `=====W6 MINING RESULT BEGIN` and `=====W6 MINING RESULT END` (one JSON line), plus the `git log` line and the final summary. The session saves it as `docs/qwen17_authored_questions_v20/mining_result.json` and the builder reads it. **EXPECTED:** exit code 0, `complete: true`, `questions` equal to the number of authored wordings, the `with_distractor` count and the band counts printed in the summary.
