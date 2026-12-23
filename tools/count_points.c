/* Confluence (data for count_the_points.html). a_p for every prime p <= X of the curve
       y^2 + a1 xy + a3 y = x^3 + a2 x^2 + a4 x + a6,
   where a_p = p + 1 - (number of points of this cubic modulo p). The point at infinity is counted, and so is the
   singular point when p is a bad prime, so a_p is 1, -1 or 0 there.
   For odd p, completing the square in y turns the count into p + 1 + (sum over x of chi(D(x))) with
       D(x) = 4 x^3 + b2 x^2 + 2 b4 x + b6,   b2 = a1^2 + 4 a2,  2 b4 = 2 a1 a3 + 4 a4,  b6 = a3^2 + 4 a6,
   and chi = 1 on the nonzero squares, -1 on the non-squares, 0 at 0. D runs by finite differences, so the inner loop
   has additions only. The prime 2 is counted by trying the four pairs (x, y). No dependencies.
   Output: one line "p a_p" for each prime. About 80 seconds for X = 1000000.
   Build and run:  cc -O2 -o count_points tools/count_points.c && ./count_points 1 -1 0 -79 289 1000000 > ap-234446a1.txt */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long reduce(long long v, long p) { long r = (long) (v % p); return r < 0 ? r + p : r; }

/* p = 2: try every pair */
static long points_mod_2(const long long a[5]) {
    long n = 1;                                              /* the point at infinity */
    for (int x = 0; x < 2; x++)
        for (int y = 0; y < 2; y++) {
            long long v = y * y + a[0] * x * y + a[2] * y - (x * x * x + a[1] * x * x + a[3] * x + a[4]);
            if (reduce(v, 2) == 0) n++;
        }
    return n;
}

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "usage: count_points a1 a2 a3 a4 a6 X\n"); return 2; }
    long long a[5];                                          /* a1 a2 a3 a4 a6 */
    for (int i = 0; i < 5; i++) a[i] = atoll(argv[i + 1]);
    long X = atol(argv[6]);
    if (X < 2) { fprintf(stderr, "X must be at least 2\n"); return 2; }
    long long c3 = 4, c2 = a[0] * a[0] + 4 * a[1], c1 = 2 * a[0] * a[2] + 4 * a[3], c0 = a[2] * a[2] + 4 * a[4];

    char *composite = calloc(X + 1, 1);
    unsigned char *is_square = malloc(X + 1);
    if (!composite || !is_square) { fprintf(stderr, "out of memory\n"); return 1; }
    for (long i = 2; i * i <= X; i++)
        if (!composite[i]) for (long j = i * i; j <= X; j += i) composite[j] = 1;

    for (long p = 2; p <= X; p++) {
        if (composite[p]) continue;
        if (p == 2) { printf("2 %ld\n", 3 - points_mod_2(a)); continue; }

        /* mark the squares modulo p: x^2 grows by the odd numbers 1, 3, 5, ... */
        memset(is_square, 0, p);
        for (long x = 0, s = 0, step = 1; x < p; x++) {
            is_square[s] = 1;
            s += step; if (s >= p) s -= p;
            step += 2; if (step >= p) step -= p;
        }

        /* D(0) and its first three differences at 0 */
        long d0 = reduce(c0, p), d1 = reduce(c3 + c2 + c1, p), d2 = reduce(6 * c3 + 2 * c2, p), d3 = reduce(6 * c3, p);
        long sum = 0;
        for (long x = 0; x < p; x++) {
            if (d0) sum += is_square[d0] ? 1 : -1;
            d0 += d1; if (d0 >= p) d0 -= p;
            d1 += d2; if (d1 >= p) d1 -= p;
            d2 += d3; if (d2 >= p) d2 -= p;
        }
        printf("%ld %ld\n", p, -sum);
    }
    free(composite); free(is_square);
    return 0;
}
