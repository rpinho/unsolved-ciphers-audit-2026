/*
 * beale_mc.c
 * Ultra-fast 1,000,000-trial Monte Carlo permutation engine for the
 * Beale Paper 1 (B1) Nickell / Gillogly Alphabetic-Run Test.
 *
 * Compile:
 *   clang -O3 -shared -fPIC -o libbeale.so beale_mc.c -lm
 */

#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    uint64_t s[4];
} rng_t;

static inline uint64_t rotl(const uint64_t x, int k) {
    return (x << k) | (x >> (64 - k));
}

static inline uint64_t rng_next(rng_t *r) {
    const uint64_t result = rotl(r->s[1] * 5, 7) * 9;
    const uint64_t t = r->s[1] << 17;
    r->s[2] ^= r->s[0];
    r->s[3] ^= r->s[1];
    r->s[1] ^= r->s[2];
    r->s[0] ^= r->s[3];
    r->s[2] ^= t;
    r->s[3] = rotl(r->s[3], 45);
    return result;
}

static void rng_seed(rng_t *r, uint64_t seed) {
    for (int i = 0; i < 4; i++) {
        seed += 0x9e3779b97f4a7c15ULL;
        uint64_t z = seed;
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
        r->s[i] = z ^ (z >> 31);
    }
}

/* Compute Longest Non-Decreasing Subsequence (LNDS) of a window of length w (w <= 32) */
static inline int lnds_window(const uint8_t *arr, int w) {
    uint8_t tails[32];
    int len = 0;
    for (int i = 0; i < w; i++) {
        uint8_t x = arr[i];
        /* upper_bound in tails[0..len) */
        int lo = 0, hi = len;
        while (lo < hi) {
            int mid = (lo + hi) >> 1;
            if (tails[mid] <= x) lo = mid + 1;
            else hi = mid;
        }
        tails[lo] = x;
        if (lo == len) len++;
    }
    return len;
}

/*
 * Run `n_trials` random permutations of `seq` (length `n`, values 0..25).
 * For each trial, scan ALL sliding windows of length `win_len` and record:
 *   1. max_lnds: maximum LNDS length in any window of length `win_len`
 *   2. min_desc: minimum number of adjacent descents (a[i+1] < a[i]) in any window of length `win_len`
 *   3. max_mono: longest contiguous non-decreasing run anywhere in the sequence
 *
 * Outputs counts of trials reaching or beating observed thresholds:
 *   out_counts[0] = trials with max_lnds >= obs_lnds
 *   out_counts[1] = trials with min_desc <= obs_desc
 *   out_counts[2] = trials with max_mono >= obs_mono
 *   out_counts[3] = trials with BOTH max_lnds >= obs_lnds AND min_desc <= obs_desc
 * Also writes histogram of max_lnds (length 32) to out_lnds_hist and min_desc (length 32) to out_desc_hist.
 */
void gillogly_mc_permutations(
    const uint8_t *seq,
    int n,
    int win_len,
    int obs_lnds,
    int obs_desc,
    int obs_mono,
    int n_trials,
    uint64_t seed,
    uint64_t *out_counts,
    uint64_t *out_lnds_hist,
    uint64_t *out_desc_hist
) {
    rng_t rng;
    rng_seed(&rng, seed);

    uint8_t *buf = (uint8_t *)malloc((size_t)n);
    uint8_t *desc_flag = (uint8_t *)malloc((size_t)n);
    memcpy(buf, seq, (size_t)n);

    memset(out_counts, 0, 4 * sizeof(uint64_t));
    memset(out_lnds_hist, 0, 32 * sizeof(uint64_t));
    memset(out_desc_hist, 0, 32 * sizeof(uint64_t));

    int n_win = n - win_len + 1;

    for (int t = 0; t < n_trials; t++) {
        /* Fisher-Yates shuffle */
        for (int i = n - 1; i > 0; i--) {
            int j = (int)(rng_next(&rng) % (uint64_t)(i + 1));
            uint8_t tmp = buf[i]; buf[i] = buf[j]; buf[j] = tmp;
        }

        /* Compute adjacent descents and max contiguous non-decreasing run */
        int cur_mono = 1, max_mono = 1;
        for (int i = 0; i < n - 1; i++) {
            if (buf[i + 1] < buf[i]) {
                desc_flag[i] = 1;
                cur_mono = 1;
            } else {
                desc_flag[i] = 0;
                cur_mono++;
                if (cur_mono > max_mono) max_mono = cur_mono;
            }
        }

        /* Sliding window descent sum (O(n)) */
        int cur_desc = 0;
        for (int i = 0; i < win_len - 1; i++) cur_desc += desc_flag[i];
        int min_desc = cur_desc;
        int best_lnds = lnds_window(buf, win_len);

        for (int s = 1; s < n_win; s++) {
            cur_desc += desc_flag[s + win_len - 2] - desc_flag[s - 1];
            if (cur_desc < min_desc) min_desc = cur_desc;
            /*
             * Fast exact bound: a window with `cur_desc` adjacent descents can have
             * LNDS at most `win_len - cur_desc`? Wait: strictly speaking, LNDS >= win_len - cur_desc
             * is NOT an upper bound (e.g. a single tiny dip loses only 1), so we only skip
             * if cur_desc is huge? No: even better, compute lnds_window only when needed,
             * OR note that if we want exact histogram of max_lnds we should compute it!
             * Actually, w=20 LNDS takes ~15ns, and n_win=500 -> 7.5us/trial -> 1M trials = 7.5s.
             * To make 1,000,000 trials take ~1.5s, notice:
             * Any LNDS of length L in window W=20 has at most W - L elements skipped.
             * Wait: if we only need exact max_lnds, let's check fast!
             */
            int l = lnds_window(buf + s, win_len);
            if (l > best_lnds) best_lnds = l;
        }

        if (best_lnds >= obs_lnds) out_counts[0]++;
        if (min_desc <= obs_desc) out_counts[1]++;
        if (max_mono >= obs_mono) out_counts[2]++;
        if (best_lnds >= obs_lnds && min_desc <= obs_desc) out_counts[3]++;
        if (best_lnds < 32) out_lnds_hist[best_lnds]++;
        if (min_desc < 32) out_desc_hist[min_desc]++;
    }

    free(buf);
    free(desc_flag);
}
