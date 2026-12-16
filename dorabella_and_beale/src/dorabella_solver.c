/*
 * dorabella_solver.c
 * Fast C-accelerated Simulated Annealing monoalphabetic substitution solver
 * using a 26^4 English quadgram log-probability table.
 *
 * Compile:
 *   clang -O3 -shared -fPIC -o libdorabella.so dorabella_solver.c -lm
 */

#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

/* Fast xoshiro256** PRNG */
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

static inline double rng_uniform(rng_t *r) {
    return (rng_next(r) >> 11) * (1.0 / 9007199254740992.0);
}

static inline float score_text(const float *qtable, const int *cipher, int n, const int *key) {
    float s = 0.0f;
    int a = key[cipher[0]];
    int b = key[cipher[1]];
    int c = key[cipher[2]];
    for (int i = 3; i < n; i++) {
        int d = key[cipher[i]];
        int idx = ((a * 26 + b) * 26 + c) * 26 + d;
        s += qtable[idx];
        a = b; b = c; c = d;
    }
    return s;
}

/*
 * Solve a single ciphertext of length n (symbol IDs in 0..25) by mapping
 * 26 symbol slots bijectively to 26 English letters (0..25).
 * Returns best quadgram score and writes best key (length 26) to out_key.
 */
float solve_mono_sa(
    const float *qtable,
    const int *cipher,
    int n,
    int n_restarts,
    int n_steps,
    double t_start,
    double t_end,
    uint64_t seed,
    int *out_key
) {
    rng_t rng;
    rng_seed(&rng, seed);

    float global_best = -1e30f;
    int global_key[26];
    for (int i = 0; i < 26; i++) global_key[i] = i;

    double decay = pow(t_end / t_start, 1.0 / (double)(n_steps > 1 ? n_steps - 1 : 1));

    for (int r = 0; r < n_restarts; r++) {
        int key[26];
        for (int i = 0; i < 26; i++) key[i] = i;
        /* Fisher-Yates shuffle */
        for (int i = 25; i > 0; i--) {
            int j = (int)(rng_next(&rng) % (uint64_t)(i + 1));
            int tmp = key[i]; key[i] = key[j]; key[j] = tmp;
        }

        float cur = score_text(qtable, cipher, n, key);
        float best = cur;
        int best_key[26];
        memcpy(best_key, key, sizeof(key));

        double T = t_start;
        for (int step = 0; step < n_steps; step++) {
            int i = (int)(rng_next(&rng) % 26ULL);
            int j = (int)(rng_next(&rng) % 25ULL);
            if (j >= i) j++;

            /* Swap key[i] and key[j] */
            int tmp = key[i]; key[i] = key[j]; key[j] = tmp;

            float nxt = score_text(qtable, cipher, n, key);
            float diff = nxt - cur;
            if (diff >= 0.0f || rng_uniform(&rng) < exp((double)diff / T)) {
                cur = nxt;
                if (cur > best) {
                    best = cur;
                    memcpy(best_key, key, sizeof(key));
                }
            } else {
                /* Revert swap */
                tmp = key[i]; key[i] = key[j]; key[j] = tmp;
            }
            T *= decay;
        }

        if (best > global_best) {
            global_best = best;
            memcpy(global_key, best_key, sizeof(global_key));
        }
    }

    if (out_key) {
        memcpy(out_key, global_key, sizeof(global_key));
    }
    return global_best;
}

/*
 * Batch solver: runs solve_mono_sa on `n_batch` ciphertexts each of length `n`.
 * `ciphers` has shape (n_batch * n). Writes best scores to `out_scores`.
 */
void solve_mono_batch(
    const float *qtable,
    const int *ciphers,
    int n_batch,
    int n,
    int n_restarts,
    int n_steps,
    double t_start,
    double t_end,
    uint64_t base_seed,
    float *out_scores
) {
    for (int b = 0; b < n_batch; b++) {
        out_scores[b] = solve_mono_sa(
            qtable,
            ciphers + (size_t)b * (size_t)n,
            n,
            n_restarts,
            n_steps,
            t_start,
            t_end,
            base_seed + (uint64_t)b * 1000003ULL,
            NULL
        );
    }
}
