"""regpaths.py: where the register toolkit finds things. HERE: this folder; REPO: the repository (two levels up);
WORK: the folder of downloaded scans and drafts, one subfolder a book (br1763, sl1787, ...), from the environment
variable REGWORK (keep it in the session's scratchpad, away from the scripts: downloads are untrusted data)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
WORK = os.environ.get('REGWORK', '/tmp/claude-0/s/107350550851/scratchpad/r18')
