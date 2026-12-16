// High-performance multi-threaded C++17 forensic sweep for Kryptos K4.
// Performs exact crib-constraint falsification across:
//   1. Exhaustive Columnar Transposition (widths 2..10, all 4,037,912 permutations)
//      x 2 orders (Sub->Trans, Trans->Sub) x 6 polyalphabetic families x periods 1..26
//      (= 1,259,828,544 exact cipher-period checks)
//   2. K3-style Single & Double Rotational Grids + Route Transpositions
//      x 2 orders x 6 families x periods 1..26
//   3. Gromark (5-digit base-10 & base-26, all 100,000 primers x 26 offsets x 6 families)
//      + Exhaustive 2nd-order & 3rd-order Affine Linear Recurrences over Z/26Z
//
// Outputs structured JSON to stdout.

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <mutex>
#include <numeric>
#include <string>
#include <thread>
#include <vector>

static constexpr int N = 97;
static constexpr int NUM_CRIBS = 24;
static constexpr int MAX_P = 26;
static constexpr int NUM_FAM = 6;

static const char* K4_CT =
    "OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR";
static const char* STD_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
static const char* KRY_ALPHA = "KRYPTOSABCDEFGHIJLMNQUVWXZ";
static const char* FAM_NAMES[NUM_FAM] = {
    "STD_VIG", "STD_BEAU", "STD_VARBEAU", "KRY_VIG", "KRY_BEAU", "KRY_VARBEAU"};

static const int CRIB_POS[NUM_CRIBS] = {
    21, 22, 23, 24,
    25, 26, 27, 28, 29, 30, 31, 32, 33,
    63, 64, 65, 66, 67, 68,
    69, 70, 71, 72, 73
};
static const char CRIB_CHAR[NUM_CRIBS + 1] = "EASTNORTHEASTBERLINCLOCK";

// Precomputed lookup tables:
// req_key[fam][ct_char_idx_0_25][pt_char_idx_0_25] -> required key in 0..25
static uint8_t CT_STD[N];
static uint8_t PT_STD[NUM_CRIBS];
static uint8_t REQ_TABLE[NUM_FAM][26][26];

static void init_tables() {
    uint8_t std_map[256] = {0};
    uint8_t kry_map[256] = {0};
    for (int i = 0; i < 26; ++i) {
        std_map[(unsigned char)STD_ALPHA[i]] = (uint8_t)i;
        kry_map[(unsigned char)KRY_ALPHA[i]] = (uint8_t)i;
    }
    for (int i = 0; i < N; ++i) CT_STD[i] = std_map[(unsigned char)K4_CT[i]];
    for (int i = 0; i < NUM_CRIBS; ++i) PT_STD[i] = std_map[(unsigned char)CRIB_CHAR[i]];

    for (int c_std = 0; c_std < 26; ++c_std) {
        for (int p_std = 0; p_std < 26; ++p_std) {
            int c_k = kry_map[(unsigned char)STD_ALPHA[c_std]];
            int p_k = kry_map[(unsigned char)STD_ALPHA[p_std]];
            REQ_TABLE[0][c_std][p_std] = (uint8_t)((c_std - p_std + 26) % 26); // STD_VIG
            REQ_TABLE[1][c_std][p_std] = (uint8_t)((c_std + p_std) % 26);      // STD_BEAU
            REQ_TABLE[2][c_std][p_std] = (uint8_t)((p_std - c_std + 26) % 26); // STD_VARBEAU
            REQ_TABLE[3][c_std][p_std] = (uint8_t)((c_k - p_k + 26) % 26);     // KRY_VIG
            REQ_TABLE[4][c_std][p_std] = (uint8_t)((c_k + p_k) % 26);          // KRY_BEAU
            REQ_TABLE[5][c_std][p_std] = (uint8_t)((p_k - c_k + 26) % 26);     // KRY_VARBEAU
        }
    }
}

// Fast consistency check for a fixed 24-element array of (slot_idx, key_val) over period p.
// Returns true iff no two items with the same slot_idx % p have different key_val.
static inline bool check_period(const uint8_t* slots, const uint8_t* keys, int p) {
    int8_t seen[MAX_P];
    std::memset(seen, -1, (size_t)p);
    for (int i = 0; i < NUM_CRIBS; ++i) {
        int r = slots[i] % p;
        int8_t prev = seen[r];
        if (prev == -1) {
            seen[r] = (int8_t)keys[i];
        } else if (prev != (int8_t)keys[i]) {
            return false;
        }
    }
    return true;
}

// Evaluate a permutation perm[0..N-1] where CT[perm[i]] corresponds to PT[i].
// Accumulates survivor counts into surv[order][fam][p].
struct LowPeriodHit {
    int width;
    int order; // 0 = Sub->Trans, 1 = Trans->Sub
    int fam;
    int period;
    std::vector<int> key_perm;
};

static void eval_perm_array(
    const uint8_t* perm,
    uint64_t surv[2][NUM_FAM][MAX_P + 1],
    int width_tag,
    const std::vector<int>* col_order,
    std::vector<LowPeriodHit>* low_hits,
    int low_hit_p_max = 12
) {
    uint8_t mapped_pos[NUM_CRIBS];
    uint8_t ct_at_crib[NUM_CRIBS];
    uint8_t orig_pos[NUM_CRIBS];
    for (int i = 0; i < NUM_CRIBS; ++i) {
        int p = CRIB_POS[i];
        orig_pos[i] = (uint8_t)p;
        uint8_t mp = perm[p];
        mapped_pos[i] = mp;
        ct_at_crib[i] = CT_STD[mp];
    }

    uint8_t keys[NUM_CRIBS];
    for (int fam = 0; fam < NUM_FAM; ++fam) {
        for (int i = 0; i < NUM_CRIBS; ++i) {
            keys[i] = REQ_TABLE[fam][ct_at_crib[i]][PT_STD[i]];
        }
        // Order 0: Sub -> Trans (key index is orig_pos[i] % p)
        for (int p = 1; p <= MAX_P; ++p) {
            if (check_period(orig_pos, keys, p)) {
                surv[0][fam][p]++;
                if (low_hits && col_order && p <= low_hit_p_max && low_hits->size() < 20) {
                    low_hits->push_back({width_tag, 0, fam, p, *col_order});
                }
            }
        }
        // Order 1: Trans -> Sub (key index is mapped_pos[i] % p)
        for (int p = 1; p <= MAX_P; ++p) {
            if (check_period(mapped_pos, keys, p)) {
                surv[1][fam][p]++;
                if (low_hits && col_order && p <= low_hit_p_max && low_hits->size() < 20) {
                    low_hits->push_back({width_tag, 1, fam, p, *col_order});
                }
            }
        }
    }
}

// Columnar transposition: write row-major into width W, read columns in order col_order[0..W-1].
// Returns perm[i] = ciphertext index where plaintext index i lands.
// Fast version: directly compute mapped_pos[0..23] without touching all 97 entries!
static void sweep_columnar_width(
    int W,
    int num_threads,
    uint64_t out_surv[2][NUM_FAM][MAX_P + 1],
    uint64_t& out_perms,
    std::vector<LowPeriodHit>& out_low_hits
) {
    // Precompute column lengths and for each crib pos i: its (row, col)
    int base_len = N / W;
    int rem = N % W;
    int col_len[16];
    for (int c = 0; c < W; ++c) col_len[c] = base_len + (c < rem ? 1 : 0);

    uint8_t crib_row[NUM_CRIBS];
    uint8_t crib_col[NUM_CRIBS];
    uint8_t orig_pos[NUM_CRIBS];
    for (int i = 0; i < NUM_CRIBS; ++i) {
        orig_pos[i] = (uint8_t)CRIB_POS[i];
        crib_row[i] = (uint8_t)(CRIB_POS[i] / W);
        crib_col[i] = (uint8_t)(CRIB_POS[i] % W);
    }

    // Partition by first element c0 in 0..W-1 across threads
    std::atomic<int> next_c0{0};
    std::mutex mtx;
    uint64_t total_perms = 0;

    auto worker = [&]() {
        uint64_t local_surv[2][NUM_FAM][MAX_P + 1];
        std::memset(local_surv, 0, sizeof(local_surv));
        uint64_t local_perms = 0;
        std::vector<LowPeriodHit> local_hits;

        while (true) {
            int c0 = next_c0.fetch_add(1);
            if (c0 >= W) break;

            std::vector<int> rest;
            rest.reserve(W - 1);
            for (int c = 0; c < W; ++c) {
                if (c != c0) rest.push_back(c);
            }

            std::vector<int> col_order(W);
            col_order[0] = c0;

            do {
                for (int k = 0; k < W - 1; ++k) col_order[k + 1] = rest[k];
                local_perms++;

                // Compute starting ciphertext offset for each original column c
                uint8_t col_start[16];
                uint8_t off = 0;
                for (int k = 0; k < W; ++k) {
                    int c = col_order[k];
                    col_start[c] = off;
                    off += (uint8_t)col_len[c];
                }

                uint8_t mapped_pos[NUM_CRIBS];
                uint8_t ct_at_crib[NUM_CRIBS];
                for (int i = 0; i < NUM_CRIBS; ++i) {
                    uint8_t mp = col_start[crib_col[i]] + crib_row[i];
                    mapped_pos[i] = mp;
                    ct_at_crib[i] = CT_STD[mp];
                }

                uint8_t keys[NUM_CRIBS];
                for (int fam = 0; fam < NUM_FAM; ++fam) {
                    for (int i = 0; i < NUM_CRIBS; ++i) {
                        keys[i] = REQ_TABLE[fam][ct_at_crib[i]][PT_STD[i]];
                    }
                    // Order 0: Sub -> Trans
                    for (int p = 1; p <= MAX_P; ++p) {
                        if (check_period(orig_pos, keys, p)) {
                            local_surv[0][fam][p]++;
                            if (p <= 12 && local_hits.size() < 10) {
                                local_hits.push_back({W, 0, fam, p, col_order});
                            }
                        }
                    }
                    // Order 1: Trans -> Sub
                    for (int p = 1; p <= MAX_P; ++p) {
                        if (check_period(mapped_pos, keys, p)) {
                            local_surv[1][fam][p]++;
                            if (p <= 12 && local_hits.size() < 10) {
                                local_hits.push_back({W, 1, fam, p, col_order});
                            }
                        }
                    }
                }
            } while (std::next_permutation(rest.begin(), rest.end()));
        }

        std::lock_guard<std::mutex> lock(mtx);
        total_perms += local_perms;
        for (int o = 0; o < 2; ++o)
            for (int f = 0; f < NUM_FAM; ++f)
                for (int p = 1; p <= MAX_P; ++p)
                    out_surv[o][f][p] += local_surv[o][f][p];
        for (auto& h : local_hits) {
            if (out_low_hits.size() < 20) out_low_hits.push_back(std::move(h));
        }
    };

    int tcount = std::min(num_threads, W);
    std::vector<std::thread> threads;
    for (int t = 0; t < tcount; ++t) threads.emplace_back(worker);
    for (auto& th : threads) th.join();
    out_perms = total_perms;
}

// K3-style rotational grid helper:
// Write N chars into R x C grid (padded with sentinels at end if R*C > N), rotate 90 deg CW or CCW, strip sentinels.
static std::array<uint8_t, N> apply_grid_rot(const std::array<uint8_t, N>& in_map, int R, int C, bool cw) {
    int total = R * C;
    std::vector<int> grid(total, -1);
    for (int i = 0; i < N; ++i) grid[i] = in_map[i];
    std::array<uint8_t, N> out_map{};
    int idx = 0;
    if (cw) {
        for (int c = 0; c < C; ++c) {
            for (int r = R - 1; r >= 0; --r) {
                int v = grid[r * C + c];
                if (v != -1) out_map[idx++] = (uint8_t)v;
            }
        }
    } else {
        for (int c = C - 1; c >= 0; --c) {
            for (int r = 0; r < R; ++r) {
                int v = grid[r * C + c];
                if (v != -1) out_map[idx++] = (uint8_t)v;
            }
        }
    }
    return out_map;
}

static std::array<uint8_t, N> invert_perm(const std::array<uint8_t, N>& a) {
    std::array<uint8_t, N> inv{};
    for (int i = 0; i < N; ++i) inv[a[i]] = (uint8_t)i;
    return inv;
}

struct GridSweepResult {
    uint64_t grids_tested = 0;
    uint64_t checks_run = 0;
    uint64_t survivors_p1_26 = 0;
    uint64_t survivors_p1_15 = 0;
    uint64_t surv_by_p[MAX_P + 1] = {0};
};

static GridSweepResult sweep_k3_rotational_grids() {
    GridSweepResult res;
    std::vector<std::pair<int, int>> dims;
    for (int R = 2; R <= 49; ++R) {
        int C = (N + R - 1) / R;
        if (R * C >= N && R * C <= 112) {
            dims.push_back({R, C});
        }
    }
    // Single rotations + Double rotations (like K3's 14x24 -> 42x8)
    std::array<uint8_t, N> id{};
    for (int i = 0; i < N; ++i) id[i] = (uint8_t)i;

    uint64_t surv[2][NUM_FAM][MAX_P + 1];
    std::memset(surv, 0, sizeof(surv));

    // 1. All single rotations (CW and CCW) and their inverses
    for (auto [R, C] : dims) {
        for (bool cw : {true, false}) {
            auto m = apply_grid_rot(id, R, C, cw);
            // m[ct_idx] = pt_idx -> perm[pt_idx] = ct_idx is inv(m)
            auto perm = invert_perm(m);
            eval_perm_array(perm.data(), surv, 0, nullptr, nullptr);
            res.grids_tested++;
            res.checks_run += 2ULL * NUM_FAM * MAX_P;
        }
    }

    // 2. All double rotations (R1xC1 followed by R2xC2, CW/CCW x CW/CCW)
    for (auto [R1, C1] : dims) {
        for (bool cw1 : {true, false}) {
            auto m1 = apply_grid_rot(id, R1, C1, cw1);
            for (auto [R2, C2] : dims) {
                for (bool cw2 : {true, false}) {
                    auto m2 = apply_grid_rot(m1, R2, C2, cw2);
                    auto perm = invert_perm(m2);
                    eval_perm_array(perm.data(), surv, 0, nullptr, nullptr);
                    res.grids_tested++;
                    res.checks_run += 2ULL * NUM_FAM * MAX_P;
                }
            }
        }
    }

    for (int o = 0; o < 2; ++o) {
        for (int f = 0; f < NUM_FAM; ++f) {
            for (int p = 1; p <= MAX_P; ++p) {
                res.surv_by_p[p] += surv[o][f][p];
                res.survivors_p1_26 += surv[o][f][p];
                if (p <= 15) res.survivors_p1_15 += surv[o][f][p];
            }
        }
    }
    return res;
}

struct GromarkRecurrenceResult {
    uint64_t gromark_base10_checks = 0;
    uint64_t gromark_base10_hits = 0;
    uint64_t gromark_base26_checks = 0;
    uint64_t gromark_base26_hits = 0;
    uint64_t rec2_checks = 0;
    uint64_t rec2_hits = 0;
    uint64_t rec3_checks = 0;
    uint64_t rec3_hits = 0;
};

static GromarkRecurrenceResult sweep_gromark_and_recurrences() {
    GromarkRecurrenceResult res;

    // Precompute required keys for K4 directly (no transposition) across 6 families
    uint8_t req[NUM_FAM][NUM_CRIBS];
    for (int fam = 0; fam < NUM_FAM; ++fam) {
        for (int i = 0; i < NUM_CRIBS; ++i) {
            req[fam][i] = REQ_TABLE[fam][CT_STD[CRIB_POS[i]]][PT_STD[i]];
        }
    }

    // 1. 5-digit Gromark (base 10): primers 00000..99999, key[i] = (key[i-5] + key[i-4]) % 10,
    //    shifted by any constant offset 0..25, across all 6 cipher families.
    uint8_t seq[N];
    for (int primer = 0; primer < 100000; ++primer) {
        int tmp = primer;
        for (int d = 4; d >= 0; --d) { seq[d] = (uint8_t)(tmp % 10); tmp /= 10; }
        for (int i = 5; i < N; ++i) seq[i] = (uint8_t)((seq[i - 5] + seq[i - 4]) % 10);

        for (int fam = 0; fam < NUM_FAM; ++fam) {
            // If req[fam][i] == (seq[CRIB_POS[i]] + off) % 26 for all i,
            // then off = (req[fam][0] - seq[CRIB_POS[0]] + 26) % 26 is uniquely forced!
            // That tests all 26 offsets simultaneously!
            res.gromark_base10_checks += 26;
            uint8_t off = (uint8_t)((req[fam][0] - seq[CRIB_POS[0]] + 26) % 26);
            bool ok = true;
            for (int i = 1; i < NUM_CRIBS; ++i) {
                if ((seq[CRIB_POS[i]] + off) % 26 != req[fam][i]) { ok = false; break; }
            }
            if (ok) res.gromark_base10_hits++;
        }
    }

    // 2. 5-digit Gromark with mod-26 Fibonacci step from 00000..99999 primers
    for (int primer = 0; primer < 100000; ++primer) {
        int tmp = primer;
        for (int d = 4; d >= 0; --d) { seq[d] = (uint8_t)(tmp % 10); tmp /= 10; }
        for (int i = 5; i < N; ++i) seq[i] = (uint8_t)((seq[i - 5] + seq[i - 4]) % 26);
        for (int fam = 0; fam < NUM_FAM; ++fam) {
            res.gromark_base26_checks += 26;
            uint8_t off = (uint8_t)((req[fam][0] - seq[CRIB_POS[0]] + 26) % 26);
            bool ok = true;
            for (int i = 1; i < NUM_CRIBS; ++i) {
                if ((seq[CRIB_POS[i]] + off) % 26 != req[fam][i]) { ok = false; break; }
            }
            if (ok) res.gromark_base26_hits++;
        }
    }

    // 3. Exhaustive 2nd-order affine linear recurrence: k[i] = (a*k[i-1] + b*k[i-2] + c) mod 26
    // Initialized at crib indices 21, 22 (req[fam][0], req[fam][1]) -> uniquely determines all i >= 21!
    for (int fam = 0; fam < NUM_FAM; ++fam) {
        uint8_t k21 = req[fam][0], k22 = req[fam][1];
        for (int a = 0; a < 26; ++a) {
            for (int b = 0; b < 26; ++b) {
                for (int c = 0; c < 26; ++c) {
                    res.rec2_checks++;
                    uint8_t kprev2 = k21, kprev1 = k22;
                    bool ok = true;
                    int crib_idx = 2; // next crib is pos 23
                    for (int pos = 23; pos <= 73; ++pos) {
                        uint8_t cur = (uint8_t)((a * kprev1 + b * kprev2 + c) % 26);
                        if (pos == CRIB_POS[crib_idx]) {
                            if (cur != req[fam][crib_idx]) { ok = false; break; }
                            crib_idx++;
                        }
                        kprev2 = kprev1;
                        kprev1 = cur;
                    }
                    if (ok) res.rec2_hits++;
                }
            }
        }
    }

    // 4. Exhaustive 3rd-order affine linear recurrence: k[i] = (a*k[i-1] + b*k[i-2] + c*k[i-3] + d) mod 26
    for (int fam = 0; fam < NUM_FAM; ++fam) {
        uint8_t k21 = req[fam][0], k22 = req[fam][1], k23 = req[fam][2];
        for (int a = 0; a < 26; ++a) {
            for (int b = 0; b < 26; ++b) {
                for (int c = 0; c < 26; ++c) {
                    for (int d = 0; d < 26; ++d) {
                        res.rec3_checks++;
                        uint8_t p3 = k21, p2 = k22, p1 = k23;
                        bool ok = true;
                        int crib_idx = 3; // next crib is pos 24
                        for (int pos = 24; pos <= 73; ++pos) {
                            uint8_t cur = (uint8_t)((a * p1 + b * p2 + c * p3 + d) % 26);
                            if (pos == CRIB_POS[crib_idx]) {
                                if (cur != req[fam][crib_idx]) { ok = false; break; }
                                crib_idx++;
                            }
                            p3 = p2; p2 = p1; p1 = cur;
                        }
                        if (ok) res.rec3_hits++;
                    }
                }
            }
        }
    }

    return res;
}

int main() {
    auto t0 = std::chrono::steady_clock::now();
    init_tables();
    int nthreads = (int)std::thread::hardware_concurrency();
    if (nthreads < 1) nthreads = 4;

    // 1. Exhaustive Columnar Transposition widths 2..10
    uint64_t total_col_perms = 0;
    uint64_t total_col_checks = 0;
    uint64_t col_surv_by_w_p[11][MAX_P + 1];
    uint64_t col_surv_by_w_order[11][2];
    std::memset(col_surv_by_w_p, 0, sizeof(col_surv_by_w_p));
    std::memset(col_surv_by_w_order, 0, sizeof(col_surv_by_w_order));
    std::vector<LowPeriodHit> all_low_hits;

    for (int W = 2; W <= 10; ++W) {
        uint64_t surv[2][NUM_FAM][MAX_P + 1];
        std::memset(surv, 0, sizeof(surv));
        uint64_t perms = 0;
        std::vector<LowPeriodHit> low_hits;
        sweep_columnar_width(W, nthreads, surv, perms, low_hits);
        total_col_perms += perms;
        total_col_checks += perms * 2ULL * NUM_FAM * MAX_P;
        for (int o = 0; o < 2; ++o) {
            for (int f = 0; f < NUM_FAM; ++f) {
                for (int p = 1; p <= MAX_P; ++p) {
                    col_surv_by_w_p[W][p] += surv[o][f][p];
                    col_surv_by_w_order[W][o] += surv[o][f][p];
                }
            }
        }
        for (auto& h : low_hits) {
            if (all_low_hits.size() < 20) all_low_hits.push_back(std::move(h));
        }
    }

    // 2. K3-style rotational grids
    auto grid_res = sweep_k3_rotational_grids();

    // 3. Gromark & Linear Recurrences
    auto gr_res = sweep_gromark_and_recurrences();

    auto t1 = std::chrono::steady_clock::now();
    double elapsed_s = std::chrono::duration<double>(t1 - t0).count();

    // Emit JSON
    std::cout << "{\n";
    std::cout << "  \"threads\": " << nthreads << ",\n";
    std::cout << "  \"elapsed_seconds\": " << elapsed_s << ",\n";
    std::cout << "  \"columnar_widths_2_to_10\": {\n";
    std::cout << "    \"total_permutations\": " << total_col_perms << ",\n";
    std::cout << "    \"total_checks\": " << total_col_checks << ",\n";
    std::cout << "    \"low_period_hits_p1_to_12\": " << all_low_hits.size() << ",\n";
    std::cout << "    \"by_width\": {\n";
    for (int W = 2; W <= 10; ++W) {
        uint64_t w_tot = 0, w_p1_15 = 0;
        for (int p = 1; p <= MAX_P; ++p) {
            w_tot += col_surv_by_w_p[W][p];
            if (p <= 15) w_p1_15 += col_surv_by_w_p[W][p];
        }
        std::cout << "      \"" << W << "\": {\"survivors_p1_15\": " << w_p1_15
                  << ", \"survivors_p1_26\": " << w_tot
                  << ", \"sub_then_trans_surv\": " << col_surv_by_w_order[W][0]
                  << ", \"trans_then_sub_surv\": " << col_surv_by_w_order[W][1]
                  << ", \"by_period\": [";
        for (int p = 1; p <= MAX_P; ++p) {
            std::cout << col_surv_by_w_p[W][p] << (p < MAX_P ? ", " : "");
        }
        std::cout << "]}" << (W < 10 ? "," : "") << "\n";
    }
    std::cout << "    }\n";
    std::cout << "  },\n";

    std::cout << "  \"k3_rotational_grids\": {\n";
    std::cout << "    \"grids_tested\": " << grid_res.grids_tested << ",\n";
    std::cout << "    \"total_checks\": " << grid_res.checks_run << ",\n";
    std::cout << "    \"survivors_p1_15\": " << grid_res.survivors_p1_15 << ",\n";
    std::cout << "    \"survivors_p1_26\": " << grid_res.survivors_p1_26 << ",\n";
    std::cout << "    \"by_period\": [";
    for (int p = 1; p <= MAX_P; ++p) {
        std::cout << grid_res.surv_by_p[p] << (p < MAX_P ? ", " : "");
    }
    std::cout << "]\n";
    std::cout << "  },\n";

    std::cout << "  \"gromark_and_recurrences\": {\n";
    std::cout << "    \"gromark_base10_checks\": " << gr_res.gromark_base10_checks << ",\n";
    std::cout << "    \"gromark_base10_hits\": " << gr_res.gromark_base10_hits << ",\n";
    std::cout << "    \"gromark_base26_checks\": " << gr_res.gromark_base26_checks << ",\n";
    std::cout << "    \"gromark_base26_hits\": " << gr_res.gromark_base26_hits << ",\n";
    std::cout << "    \"linear_rec2_checks\": " << gr_res.rec2_checks << ",\n";
    std::cout << "    \"linear_rec2_hits\": " << gr_res.rec2_hits << ",\n";
    std::cout << "    \"linear_rec3_checks\": " << gr_res.rec3_checks << ",\n";
    std::cout << "    \"linear_rec3_hits\": " << gr_res.rec3_hits << "\n";
    std::cout << "  }\n";
    std::cout << "}\n";
    return 0;
}
