// Deliberately slow, exact baseline. For each suffix subtract the longest
// prefix it shares with an earlier suffix. Each new substring is counted once.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char s[500001];

int main() {
    if (scanf("%500000s", s) != 1) return 1;
    int n = strlen(s), width = n + 1;
#ifdef FULL_TABLE
    // This control is used only for the small memory-limit experiment.
    if ((long long)width * width * sizeof(int) > 2147483647LL) return 2;
    int *table = (int *)calloc(width * width, sizeof(int));
#else
    int *table = (int *)calloc(width, sizeof(int));
#endif
    if (!table) return 42; // Explicit allocation failure for this control only.
    long long answer = 0;
    for (int i = n-1; i >= 0; --i) {
        int best = 0;
#ifdef FULL_TABLE
        int *row = table + i * width, *next = row + width;
#else
        // Left-to-right updates preserve the previous row's entry at j+1.
        int *row = table, *next = table;
#endif
        for (int j = 0; j < i; ++j) {
            row[j] = s[i] == s[j] ? 1 + next[j+1] : 0;
            if (row[j] > best) best = row[j];
        }
        answer += n - i - best;
    }
    printf("%lld\n", answer);
    free(table);
    return 0;
}
