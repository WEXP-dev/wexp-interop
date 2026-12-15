"""Extract the two CDDL examples from an RFC Editor HTML copy. No network I/O."""
import re, sys
from html.parser import HTMLParser
from hashlib import sha256
from pathlib import Path

class Pre(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pre = False
        self.blocks = []
    def handle_starttag(self, tag, attrs):
        if tag == 'pre':
            self.blocks.append('')
            self.pre = True
    def handle_endtag(self, tag):
        if tag == 'pre':
            self.pre = False
    def handle_data(self, data):
        if self.pre:
            self.blocks[-1] += data

parser = Pre()
parser.feed(Path(sys.argv[1]).read_text(encoding='utf-8'))
for i, digest in [(1, '2962a4021ca788b760ab86219802fa3c83af7fd3ce73c3a5cfe75be13dd69d09'),
                  (3, 'a3a50e0d8335e5f4fb46b29de54c1419a51ef6bf4fd9025ff218e475069536d7')]:
    for block in parser.blocks:
        norm = re.sub(r'\s+', '', re.sub(r';[^\n]*','',block))
        if sha256(norm.encode()).hexdigest() == digest:
            name=Path(f'fig{i}.cddl')
            with name.open('x', encoding='utf-8') as f:
                f.write(block)
            print(name)
            break
    else:
        raise ValueError(f'No matching Figure {i} in input')
