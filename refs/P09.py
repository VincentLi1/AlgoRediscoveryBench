# Surface records and direct links, following Wang, Yang and Zhu.
import sys

read = sys.stdin.buffer.readline
q = int(read())
text = bytearray(2*q+3)
ends = [[0]*(2*q+3) for _ in range(2)]
last = [q+1, q]
length = [0,-1]
suffix = [0,0]
direct = [[1]*26,[0]*26]
edges = {}
count = [0,0]
children = [0,0]
total = 0
for _ in range(q):
    row = read()
    op = row[0]-48
    side = op % 2
    delta = 2*side-1
    end, start = ends[side], ends[1-side]
    i = last[side]
    if op < 2:
        c = row[2]-97
        v = end[i]
        i += delta
        k = i-delta*(length[v]+1)
        if not last[0] <= k <= last[1] or text[k] != c:
            v = direct[v][c]
        text[i] = c
        last[side] = i
        key = 26*v+c
        u = edges.get(key)
        if u is None:
            u = edges[key] = len(length)
            length.append(length[v]+2)
            t = 0 if length[u]==1 else edges[26*direct[v][c]+c]
            suffix.append(t)
            direct.append(direct[t][:])
            direct[u][text[i-delta*length[t]]] = t
            count.append(0)
            children.append(0)
        t = suffix[u]
        j = i-delta*(length[u]-1)
        b = j+delta*(length[t]-1)
        start[i] = 0
        end[i] = start[j] = u
        if t and end[b]==t:
            end[b] = 0
        if not count[u] and not children[u]:
            total += 1
            children[t] += 1
        count[u] += 1
    else:
        u = end[i]
        t = suffix[u]
        j = i-delta*(length[u]-1)
        b = j+delta*(length[t]-1)
        end[i] = start[j] = 0
        if t and length[end[b]] <= length[t]:
            start[j] = end[b] = t
        last[side] -= delta
        count[u] -= 1
        if not count[u] and not children[u]:
            total -= 1
            children[t] -= 1
    print(total, length[ends[0][last[0]]], length[ends[1][last[1]]])
