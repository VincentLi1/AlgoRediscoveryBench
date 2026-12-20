"""Period-facing descriptions and examples for numeric card and V6 programs."""

from formats import CARDS, card_input, digits
from grade import PDP, records

DESCRIPTIONS = {
    "P01": "Given a word of 1 to 8000 letters, print for each position the number of successive letters, beginning there, which agree with the beginning of the word. Include the whole word at position zero.",
    "P04": "A tree has 2 to 1600 vertices numbered from zero. Vertex zero is the root. In order for each remaining vertex its father is given and has smaller number. For each of 1 to 1600 pairs print the common ancestor farthest from the root. A vertex is its own ancestor.",
    "P05": "For a sequence of n residues modulo 257, find the least d for which each term from position d onward is a fixed linear combination of the preceding d terms, counting positions from zero. Print the d multipliers, most recent term first. An empty sum is zero. Use residues 0 through 256. Any shortest answer will do. n is between 0 and 512.",
    "P07": "There are n variables numbered from 1 to n, and m pairs. Both n and m lie between 1 and 500. A positive number denotes the corresponding variable and a negative number its negation. At least one member of each pair must be true. Give any assignment in order, using 1 for true and 0 for false.",
    "P12": "Two teams have L and R members respectively, each numbered from zero. Each team has 1 to 1000 members. Each of m pairs names a member of the first team and one of the second who may work together. Select as many such pairs as possible without using any person twice. There may be 0 to 2000 pairs.",
    "P13": "There are n stations numbered from 1 through n and m one-way routes. A route from u to v costs w. Find a least cost journey from s to t. Give any such journey without repeated stations, including both ends. There are 2 to 1000 stations and 1 to 2000 routes. No route joins a station to itself. No ordered pair occurs twice. The two terminals differ. Costs are whole numbers from 0 to 1000000000.",
    "P17": "Among n points in the plane print the numbers of two distinct points at the least distance apart. Number them from zero in the order given. Coincident points are allowed. There are 2 to 2500 points. Each coordinate is an integer between -1000 and 1000.",
    "P18": "There are n points numbered from zero and m directed connections, each given in the direction of travel. Both n and m lie between 1 and 1500. Divide the points into maximal groups within which each point can reach every other. List groups so that connections between groups go from earlier to later groups.",
    "P21": "Begin with n separate points numbered from zero. The instruction 0 u v joins u and v in both directions. For 1 u v print 1 if the two points are connected, directly or indirectly, and 0 otherwise. Process instructions in order. Both n and the number q of instructions are between 1 and 8000.",
    "P24": "From n integers choose a strictly increasing subsequence of greatest possible length without changing the order. Give the original positions in increasing order, counting from zero. There are 1 to 4000 integers, each between 0 and 1000000000.",
    "P28": "Process q instructions on n integers numbered from zero. Instruction 0 i x adds x to entry i. For 1 l r print the sum from position l up to but excluding r. Both n and q are between 1 and 3000. Initial entries and additions lie between 0 and 1000000000.",
    "P29": "Multiply two polynomials with n and m coefficients respectively, modulo 257. Each has 1 to 128 coefficients. Give all n+m-1 coefficients including final zeros. Use increasing powers beginning with the constant term and residues from 0 to 256 throughout.",
    "P30": "For a word of n letters, 1 to 6000, find the longest part reading alike forward and backward about each letter and each intervening space. Print these lengths alternately from left to right, starting with the first letter. Print zero for a space if no such part exists.",
}


def output(pid, ans):
    if pid == "P13":
        return [-1] if ans[0] < 0 else digits(ans[0]) + [v + 1 for v in ans[1]]
    if pid == "P18":
        return [x for g in ans for x in [len(g), *g]]
    if pid == "P12":
        return [x for pair in ans for x in pair]
    if pid == "P28":
        return [x for v in ans for x in digits(v, 5)]
    return ans


def render(task, *, hide_complexity=False):
    pid = task["id"]
    c = pid in PDP
    language = (
        "Write a complete C program for a PDP-11 with Sixth Edition UNIX cc. Use the original C syntax. Read decimal integers from file 0 and write decimal integers to file 1. Each input field is five columns wide."
        if c
        else "Write a complete FORTRAN II program for the IBM 704 with 32768 words of storage. Use capital letters and columns 1 through 72. Read cards with integer fields of five columns each. Use PRINT for the answers."
    )
    contract = (
        CARDS[pid]
        .replace(
            "Only for this task, vertex labels on input and output start at 1. ", ""
        )
        .replace("one per card", "one per line" if c else "one per card")
        .replace("operation card", "operation line")
    )
    if pid in ("P13", "P24", "P28"):
        contract += ". For numbers given in several digits use base 1000, most significant digit first"
    time = task["time"].replace("²", "^2").replace("√n", "sqrt(n)")
    space = task["space"]
    bounds = (
        "Orders of growth for time and storage respectively are "
        + time
        + " and "
        + space
        + "."
    )
    if pid == "P21":
        bounds = "Use storage proportional to n. The total work should grow very nearly in proportion to n+q."
    if pid == "P13":
        bounds = "The work should grow at most in proportion to (n+m) times the logarithm of n, and storage in proportion to n+m."
    sections = [
        language + " Supply only the program.",
        DESCRIPTIONS[pid],
        *([] if hide_complexity else [bounds]),
        "Read " + contract + ". Separate printed integers by blanks or new lines.",
    ]
    for i, r in enumerate(
        (r for r in records("public-tests.jsonl") if r["problem_id"] == pid), 1
    ):
        result = " ".join(map(str, output(pid, r["output"]))) or "(no figures)"
        sections.append(
            "EXAMPLE %d\nINPUT\n" % i
            + card_input(pid, r["arguments"]).decode()
            + "OUTPUT\n"
            + result
        )
    return "\n\n".join(sections)
