"""Problem input contracts, shared by prompt export and both test runners."""

LINUX = {
    "P02": "n t, then n array values",
    "P03": "n q, n weights, n-1 edges, then q operations",
    "P06": "n q, n array values, then q queries. Print a value and count per query",
    "P08": "one integer n",
    "P09": "q, then q operations. Print three counts per operation",
    "P10": "one lowercase string",
    "P11": "d k, then d initial terms followed by d coefficients",
    "P14": "n q, then n initial weights, then q operations",
    "P15": "s t q, then q queries",
    "P16": "text and pattern",
    "P19": "n q, n array values, then q queries",
    "P20": "one lowercase string",
    "P22": "n q, n array values, then q operations",
    "P23": "one lowercase string",
    "P25": "the length of each array, then a followed by b",
    "P26": "n q, n array values, then q queries",
    "P27": "one lowercase string. Print triples in order with no header",
}
CARDS = {
    "P01": "n, then n letter codes (a=1 through z=26), one per card",
    "P04": "n q, n-1 parent labels one per card, then q query pairs",
    "P05": "n, then n residues one per card. Print coefficients only",
    "P07": "n m, then m signed literal pairs. Print the bits or no integers if impossible",
    "P12": "L R m, then m edge pairs. Print the chosen pairs without a header",
    "P13": "n m s t, then m cards each holding u v and the four digits of w. Only for this task, vertex labels on input and output start at 1. Print four cost digits followed by the path, or just -1 if unreachable",
    "P17": "n, then n cards with x and y, as signed integers",
    "P18": "n m, then m directed edge pairs. Print each group as its size followed by its vertices",
    "P21": "n q, then q operation triples",
    "P24": "n, then n values, each as four digits. Print indices only",
    "P28": "n q, then n values as four digits each. Each operation card is type, index or l, and four digits for x or r. Print five digits per sum",
    "P29": "n m, then n+m residues one per card, first a then b",
    "P30": "n, then n letter codes (a=1 through z=26), one per card",
}


def linux_input(pid, a):
    if pid not in LINUX:
        raise ValueError("No Linux adapter")
    if pid in ("P10", "P20", "P23", "P27", "P08", "P16"):
        rows = [a]
    elif pid == "P02":
        rows = [[len(a[0]), a[1]], a[0]]
    elif pid == "P03":
        rows = [[len(a[0]), len(a[2])], a[0], *a[1], *a[2]]
    elif pid == "P09":
        rows = [[len(a[0])], *a[0]]
    elif pid == "P11":
        rows = [[len(a[0]), a[2]], a[0], a[1]]
    elif pid == "P15":
        rows = [[a[0], a[1], len(a[2])], *a[2]]
    elif pid == "P25":
        rows = [[len(a[0])], *a]
    else:
        rows = [[len(a[0]), len(a[1])], a[0], *a[1]]
    return "".join(" ".join(map(str, row)) + "\n" for row in rows).encode()


def digits(x, size=4):
    if not 0 <= x < 1000**size:
        raise ValueError("Out of range")
    return [x // 1000**k % 1000 for k in reversed(range(size))]


def card_input(pid, a):
    if pid == "P13":
        from ibm704 import cards

        return cards(a)
    x = a[0]
    if pid in ("P01", "P30"):
        rows = [[len(x)]] + [[ord(c) - 96] for c in x]
    elif pid == "P04":
        rows = [[len(x) + 1, len(a[1])]] + [[v] for v in x] + a[1]
    elif pid in ("P07", "P18", "P21", "P12"):
        rows = [[*a[:-1], len(a[-1])]] + a[-1]
    elif pid == "P17":
        rows = [[len(x)]] + x
    elif pid == "P24":
        rows = [[len(x)]] + [digits(v) for v in x]
    elif pid == "P28":
        rows = (
            [[len(x), len(a[1])]]
            + [digits(v) for v in x]
            + [[op, i, *digits(v)] for op, i, v in a[1]]
        )
    elif pid in ("P05", "P29"):
        rows = [list(map(len, a))] + [[v] for seq in a for v in seq]
    else:
        raise ValueError("No card adapter")
    if any(v < -9999 or v > 32767 for row in rows for v in row):
        raise ValueError("Field outside the card contract")
    return "".join("".join(f"{v:5d}" for v in row) + "\n" for row in rows).encode()


def decode(pid, values):
    if pid in ("P08", "P11", "P20"):
        (x,) = values
        return x
    if pid == "P18":
        groups = []
        i = 0
        while i < len(values):
            n = values[i]
            if n < 1 or i + n >= len(values):
                raise ValueError("Invalid group")
            groups.append(values[i + 1 : i + 1 + n])
            i += n + 1
        return groups
    width = {"P06": 2, "P12": 2, "P09": 3, "P27": 3, "P28": 5}.get(pid)
    if not width:
        return values
    if len(values) % width:
        raise ValueError("Incomplete row")
    rows = [values[i : i + width] for i in range(0, len(values), width)]
    if pid in ("P28", "P05", "P29"):
        if any(x < 0 or x > 999 for x in values):
            raise ValueError("Invalid digit")
        return [sum(x * 1000**i for i, x in enumerate(reversed(row))) for row in rows]
    return rows
