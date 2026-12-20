# Deliberately enumerate every substring after every edit.
import sys
s = ''
for _ in range(int(sys.stdin.readline())):
    fields = sys.stdin.readline().split()
    op = int(fields[0])
    if op == 0:
        s = fields[1] + s
    elif op == 1:
        s += fields[1]
    elif op == 2:
        s = s[1:]
    else:
        s = s[:-1]
    seen = set()
    left = right = 0
    for i in range(len(s)):
        for j in range(i+1,len(s)+1):
            a = s[i:j]
            if a == a[::-1]:
                seen.add(a)
                if i == 0:
                    left = max(left,len(a))
                if j == len(s):
                    right = max(right,len(a))
    print(len(seen), left, right)
