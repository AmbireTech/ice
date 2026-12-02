import sys, zipfile, re, html, posixpath
import xml.etree.ElementTree as ET
src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
opf = re.search(r'full-path="([^"]+)"', z.read('META-INF/container.xml').decode('utf8', 'replace')).group(1)
root = ET.fromstring(z.read(opf))
ns = {'o': 'http://www.idpf.org/2007/opf'}
items = {i.get('id'): i.get('href') for i in root.findall('.//o:item', ns)}
out = []
for ref in root.findall('.//o:itemref', ns):
    href = items.get(ref.get('idref'))
    if not href: continue
    path = posixpath.normpath(posixpath.join(posixpath.dirname(opf), href.split('#')[0]))
    try:
        t = z.read(path).decode('utf8', 'replace')
    except KeyError as e:
        print('missing in epub', src, path, e, file=sys.stderr); continue
    t = re.sub(r'(?is)<(script|style).*?</\1>', '', t)
    t = re.sub(r'(?i)<h([1-6])[^>]*>', lambda m: '\n\n' + '#' * int(m.group(1)) + ' ', t)
    t = re.sub(r'(?i)</(p|div|h[1-6]|li|tr)>|<br\s*/?>', '\n', t)
    out.append(html.unescape(re.sub(r'<[^>]+>', '', t)))
    out.append('\f')
open(dst, 'w').write(re.sub(r'\n{3,}', '\n\n', ''.join(out)))
