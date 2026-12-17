"""Original rounded monoline alphabet. Widths measure the centreline, not the ink."""
from xml.sax.saxutils import quoteattr

DATA="""A 8 M0 10L4 0L8 10M1.3 6.7H6.7
B 7 M0 0H3.9C7.8 0 7.8 4.8 3.9 4.8H0V0M0 4.8V10H4C8 10 8 4.8 4 4.8
C 7.3 M7.3 1.4C4.9 -1.5 0 -.1 0 5C0 10 4.7 11.6 7.3 8.6
D 7 M0 0H2.8C8.4 0 8.4 10 2.8 10H0Z
E 6 M6 0H0V10H6M0 4.9H5.2
F 6 M6 0H0V10M0 4.9H5
G 7.8 M7.3 1.3C4.3 -1.5 0 .4 0 5C0 10 4.6 11.3 7.8 8.9V5.5H4.7
H 7 M0 0V10M7 0V10M0 5H7
I 0 M0 0V10
J 5.6 M5.6 0V6.8C5.6 10.8 1.2 10.8 0 8.6
K 7 M0 0V10M6.7 0L0 6.2M2.7 3.8L7 10
L 5.8 M0 0V10H5.8
M 9 M0 10V0L4.5 7.3L9 0V10
N 7.5 M0 10V0L7.5 10V0
O 8 M4 0C9.33 0 9.33 10 4 10C-1.33 10 -1.33 0 4 0Z
P 6.6 M0 10V0H3.4C7.66 0 7.66 5.8 3.4 5.8H0
Q 8.4 M4 0C9.33 0 9.33 10 4 10C-1.33 10 -1.33 0 4 0ZM5.1 7.4L8.4 10.6
R 7 M0 10V0H3.6C7.7 0 7.7 5.6 3.6 5.6H0M3.4 5.6L7 10
S 6.7 M6.3 1C4.2 -.7 .3 -.3 .3 2.4C.3 5.6 6.7 4.2 6.7 7.4C6.7 10.4 2.4 10.8 0 8.8
T 7.4 M0 0H7.4M3.7 0V10
U 7 M0 0V6.3C0 11.2 7 11.2 7 6.3V0
V 8 M0 0L4 10L8 0
W 11 M0 0L2.7 10L5.5 2L8.3 10L11 0
X 7.2 M0 0L7.2 10M7.2 0L0 10
Y 7.6 M0 0L3.8 5.5L7.6 0M3.8 5.5V10
Z 7 M0 0H7L0 10H7
a 5.8 M5.8 3.1V10M5.8 6.55C5.8 1.95 0 1.95 0 6.55C0 11.15 5.8 11.15 5.8 6.55Z
b 5.8 M0 0V10M0 6.55C0 1.95 5.8 1.95 5.8 6.55C5.8 11.15 0 11.15 0 6.55Z
c 5.3 M5.3 4C3.2 2 0 3.6 0 6.55C0 9.6 3.2 11 5.3 9.1
d 5.8 M5.8 0V10M5.8 6.55C5.8 1.95 0 1.95 0 6.55C0 11.15 5.8 11.15 5.8 6.55Z
e 5.9 M0 6.25H5.9C5.9 1.72 0 1.72 0 6.4C0 9.23 2.1 10.82 5.15 9.61
f 4.5 M4.5 0Q1.4 -.3 1.4 2.6V10M0 3.6H4.1
g 5.8 M5.8 3.1V10Q5.8 14.7 .7 12.6M5.8 6.4C5.8 2 0 2 0 6.4C0 10.8 5.8 10.8 5.8 6.4Z
h 5.6 M0 0V10M0 6C0 2.3 5.6 1.8 5.6 6V10
i 0 M0 3.4V10M0 0V.1
j 2.1 M2.1 3.4V10.8Q2.1 13.2 0 13.2M2.1 0V.1
k 5.5 M0 0V10M5.3 3.1L0 7.7M2.3 5.7L5.5 10
l 0 M0 0V10
m 9.4 M0 3.1V10M0 5.9C0 2.3 4.7 2 4.7 5.9V10M4.7 5.9C4.7 2.3 9.4 2 9.4 5.9V10
n 5.6 M0 3.1V10M0 6C0 2.3 5.6 1.8 5.6 6V10
o 6 M3 3.1C7 3.1 7 10 3 10C-1 10 -1 3.1 3 3.1Z
p 5.8 M0 3.1V13.1M0 6.55C0 1.95 5.8 1.95 5.8 6.55C5.8 11.15 0 11.15 0 6.55Z
q 5.8 M5.8 3.1V13.1M5.8 6.55C5.8 1.95 0 1.95 0 6.55C0 11.15 5.8 11.15 5.8 6.55Z
r 3.9 M0 3.1V10M0 6.8Q.4 3.1 3.9 3.1
s 5 M4.7 3.85C3.3 2.7 .25 2.8 .25 4.8C.25 7.1 5 6 5 8.25C5 10.2 2 10.6 0 9.18
t 4 M1.2 1.2V8Q1.2 10.4 4 9.8M0 3.4H4
u 5.6 M5.6 3.1V10M5.6 7C5.6 10.8 0 11.2 0 7V3.1
v 6 M0 3.1L3 10L6 3.1
w 9 M0 3.1L2.25 10L4.5 4.3L6.75 10L9 3.1
x 5.6 M0 3.1L5.6 10M5.6 3.1L0 10
y 6 M0 3.1L3 10M6 3.1L1.6 13.1
z 5.6 M0 3.1H5.6L0 10H5.6
0 6.6 M3.3 0C7.7 0 7.7 10 3.3 10C-1.1 10 -1.1 0 3.3 0Z
1 2.7 M0 2.2L2.7 0V10
2 6 M0 1.8C1.7 -1.6 6.2 .1 6 2.8Q6 4.3 4.1 6L0 10H6
3 6 M0 1Q2 -.6 4.2 .3C7 1.36 5.8 4.8 3 4.8H2.4C8 4.8 6.4 12.7 0 9
4 7 M5.4 10V0L0 6.7H7
5 6 M5.7 0H.6L.3 4.7C7.2 1.4 8.2 13 0 9
6 6.5 M5.8 .6C1.4 -1.8 0 3.2 0 6.5C0 11.2 6.5 11.2 6.5 6.7C6.5 2.7 .7 2.7 0 6.5
7 6.5 M0 0H6.5L1.7 10
8 6.4 M3.2 4.8C-.6 4.8 -.6 0 3.2 0C7 0 7 4.8 3.2 4.8C7.47 4.8 7.47 10 3.2 10C-1.07 10 -1.07 4.8 3.2 4.8Z
9 6.5 M.7 9.4C5.1 11.8 6.5 6.8 6.5 3.5C6.5 -1.2 0 -1.2 0 3.3C0 7.3 5.8 7.3 6.5 3.5
+ 6 M0 5.5H6M3 2.5V8.5
- 4 M0 5.5H4
. 0 M0 9.9V10
/ 5 M0 11L5 -1
_ 6 M0 11H6
& 8 M8 10L1.8 3.7C-1.6 -.7 6.8 -1.3 5 2.6C4 4.9 0 4.7 0 7.5C0 10.8 5.4 11.7 7.9 5.2"""
FONT={c:(float(w),d) for c,w,d in (row.split(' ',2) for row in DATA.splitlines())}
FONT[' ']=(2,'')
def validate(text):
    if not isinstance(text,str) or not text.strip() or text!=text.strip() or any(c not in FONT for c in text):
        raise ValueError('字标请使用英文字母、数字、内部空格或 + - . / _ &，不支持的字符需另绘，不能删减。')

# Screen-space type proofs. Tracking, target width, stroke. All letters share ONE isotropic scale.
PROOFS={'DevOps':(4.2,76,2.45),'FineBI':(4.1,75,2.25)}

def layout(text):
    validate(text)
    track,limit,weight=PROOFS.get(text,(4.25,74,2.2))
    pen=0
    letters=[]
    for c in text:
        w,d=FONT[c]
        if d: letters.append((c,pen,d))
        pen+=w+track
    width=pen-track
    # At least 7 units of side bearing on a 90-unit display.
    scale=min(2.16,limit/(width+weight))
    return letters,width,scale,weight

def draw(text,center):
    letters,width,scale,weight=layout(text)
    top=0 if any(c.isupper() or c.isdigit() or c in 'bdfhijklt' for c in text) else 3
    bottom=13.1 if any(c in 'gjpqy' for c in text) else 10
    x,y=center
    if text=="DevOps": y+=1  # optical alignment of the mixed-case baseline
    y-=scale*((top+10)*.5+(bottom-10)*.27)
    body=''.join(f'<path transform="translate({pos:.3f} 0)" d="{d}"/>' for c,pos,d in letters)
    return (f'<g aria-label={quoteattr(text)} transform="translate({x-scale*width/2:.5f} {y:.5f}) scale({scale:.6f})" '
            f'stroke="white" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="{weight}">{body}</g>')
