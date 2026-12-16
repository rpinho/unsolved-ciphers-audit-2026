// High-speed C++17 Running-Key / Book-Cipher Sweep for Kryptos K4.
// Scans every 97-char window of every corpus file in data/corpus/ (plus K1+K2+K3 self-corpus)
// across all 6 cipher families (Standard & KRYPTOS x Vigenere, Beaufort, Variant-Beaufort).
// Records exact 24/24 hits, match-count histogram, and best partial match per corpus.

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

namespace fs = std::filesystem;

static constexpr int N = 97;
static constexpr int NUM_CRIBS = 24;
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

// For each family, REQ_KEY_CHAR[fam][i] is the required running-key letter (0..25 in STD A-Z)
// at offset CRIB_POS[i] within the 97-char running-key window!
static uint8_t REQ_KEY_STD[NUM_FAM][NUM_CRIBS];

static void init_req_keys() {
    uint8_t std_map[256] = {0}, kry_map[256] = {0};
    for (int i = 0; i < 26; ++i) {
        std_map[(unsigned char)STD_ALPHA[i]] = (uint8_t)i;
        kry_map[(unsigned char)KRY_ALPHA[i]] = (uint8_t)i;
    }
    for (int i = 0; i < NUM_CRIBS; ++i) {
        int pos = CRIB_POS[i];
        int cs = std_map[(unsigned char)K4_CT[pos]];
        int ps = std_map[(unsigned char)CRIB_CHAR[i]];
        int ck = kry_map[(unsigned char)K4_CT[pos]];
        int pk = kry_map[(unsigned char)CRIB_CHAR[i]];
        // Required key letter in STD A-Z (0..25):
        REQ_KEY_STD[0][i] = (uint8_t)((cs - ps + 26) % 26); // STD_VIG: key letter = STD[(cs-ps)%26]
        REQ_KEY_STD[1][i] = (uint8_t)((cs + ps) % 26);      // STD_BEAU
        REQ_KEY_STD[2][i] = (uint8_t)((ps - cs + 26) % 26); // STD_VARBEAU
        REQ_KEY_STD[3][i] = std_map[(unsigned char)KRY_ALPHA[(ck - pk + 26) % 26]]; // KRY_VIG
        REQ_KEY_STD[4][i] = std_map[(unsigned char)KRY_ALPHA[(ck + pk) % 26]];      // KRY_BEAU
        REQ_KEY_STD[5][i] = std_map[(unsigned char)KRY_ALPHA[(pk - ck + 26) % 26]]; // KRY_VARBEAU
    }
}

struct BookResult {
    std::string name;
    uint64_t letters = 0;
    uint64_t windows = 0;
    uint64_t checks = 0;
    uint64_t exact_24_hits = 0;
    int best_matches = 0;
    int best_fam = 0;
    uint64_t best_offset = 0;
    std::string best_snippet;
};

static std::vector<uint8_t> load_az(const fs::path& p) {
    std::ifstream in(p, std::ios::binary);
    std::vector<uint8_t> out;
    if (!in) return out;
    in.seekg(0, std::ios::end);
    size_t sz = (size_t)in.tellg();
    in.seekg(0, std::ios::beg);
    std::string buf(sz, '\0');
    in.read(buf.data(), (std::streamsize)sz);
    out.reserve(sz);
    for (unsigned char c : buf) {
        if (c >= 'A' && c <= 'Z') out.push_back((uint8_t)(c - 'A'));
        else if (c >= 'a' && c <= 'z') out.push_back((uint8_t)(c - 'a'));
    }
    return out;
}

static BookResult scan_buffer(const std::string& name, const std::vector<uint8_t>& buf, uint64_t hist[NUM_CRIBS + 1]) {
    BookResult r;
    r.name = name;
    r.letters = buf.size();
    if (buf.size() < (size_t)N) return r;
    r.windows = buf.size() - N + 1;
    r.checks = r.windows * NUM_FAM;

    const uint8_t* data = buf.data();
    for (uint64_t off = 0; off < r.windows; ++off) {
        const uint8_t* w = data + off;
        for (int fam = 0; fam < NUM_FAM; ++fam) {
            int m = 0;
            const uint8_t* rk = REQ_KEY_STD[fam];
            for (int i = 0; i < NUM_CRIBS; ++i) {
                m += (w[CRIB_POS[i]] == rk[i]);
            }
            hist[m]++;
            if (m == NUM_CRIBS) r.exact_24_hits++;
            if (m > r.best_matches) {
                r.best_matches = m;
                r.best_fam = fam;
                r.best_offset = off;
            }
        }
    }
    if (r.best_matches > 0) {
        r.best_snippet.reserve(40);
        for (int i = 0; i < 40 && r.best_offset + i < buf.size(); ++i) {
            r.best_snippet.push_back((char)('A' + buf[r.best_offset + i]));
        }
    }
    return r;
}

int main(int argc, char** argv) {
    auto t0 = std::chrono::steady_clock::now();
    init_req_keys();

    std::string corpus_dir = (argc > 1) ? argv[1] : "data/corpus";
    std::vector<fs::path> files;
    for (const auto& entry : fs::directory_iterator(corpus_dir)) {
        if (entry.is_regular_file() && entry.path().extension() == ".txt") {
            files.push_back(entry.path());
        }
    }
    std::sort(files.begin(), files.end());

    // Self-test synthetic positive control: inject exact required keystream for KRY_VIG
    std::vector<uint8_t> synth(200, 0);
    for (int i = 0; i < NUM_CRIBS; ++i) synth[50 + CRIB_POS[i]] = REQ_KEY_STD[3][i];
    uint64_t dummy_hist[NUM_CRIBS + 1] = {0};
    auto synth_res = scan_buffer("SYNTH_CONTROL", synth, dummy_hist);
    bool self_test_passed = (synth_res.exact_24_hits == 1 && synth_res.best_matches == 24 && synth_res.best_offset == 50 && synth_res.best_fam == 3);

    uint64_t total_hist[NUM_CRIBS + 1] = {0};
    uint64_t total_letters = 0, total_windows = 0, total_checks = 0, total_exact_hits = 0;
    int global_best = 0;
    std::string global_best_book, global_best_fam, global_best_snippet;
    uint64_t global_best_off = 0;

    std::vector<BookResult> results;
    for (const auto& f : files) {
        auto buf = load_az(f);
        if (buf.size() < (size_t)N) continue;
        auto br = scan_buffer(f.filename().string(), buf, total_hist);
        total_letters += br.letters;
        total_windows += br.windows;
        total_checks += br.checks;
        total_exact_hits += br.exact_24_hits;
        if (br.best_matches > global_best) {
            global_best = br.best_matches;
            global_best_book = br.name;
            global_best_fam = FAM_NAMES[br.best_fam];
            global_best_off = br.best_offset;
            global_best_snippet = br.best_snippet;
        }
        results.push_back(std::move(br));
    }

    auto t1 = std::chrono::steady_clock::now();
    double elapsed_s = std::chrono::duration<double>(t1 - t0).count();

    std::cout << "{\n";
    std::cout << "  \"self_test_passed\": " << (self_test_passed ? "true" : "false") << ",\n";
    std::cout << "  \"elapsed_seconds\": " << elapsed_s << ",\n";
    std::cout << "  \"num_texts\": " << results.size() << ",\n";
    std::cout << "  \"total_letters\": " << total_letters << ",\n";
    std::cout << "  \"total_windows\": " << total_windows << ",\n";
    std::cout << "  \"total_checks\": " << total_checks << ",\n";
    std::cout << "  \"total_exact_24_hits\": " << total_exact_hits << ",\n";
    std::cout << "  \"global_best_partial\": {\n";
    std::cout << "    \"matches_out_of_24\": " << global_best << ",\n";
    std::cout << "    \"book\": \"" << global_best_book << "\",\n";
    std::cout << "    \"family\": \"" << global_best_fam << "\",\n";
    std::cout << "    \"offset\": " << global_best_off << ",\n";
    std::cout << "    \"snippet\": \"" << global_best_snippet << "\"\n";
    std::cout << "  },\n";
    std::cout << "  \"match_histogram_0_to_24\": [";
    for (int i = 0; i <= NUM_CRIBS; ++i) {
        std::cout << total_hist[i] << (i < NUM_CRIBS ? ", " : "");
    }
    std::cout << "],\n";
    std::cout << "  \"books\": [\n";
    for (size_t i = 0; i < results.size(); ++i) {
        const auto& b = results[i];
        std::cout << "    {\"name\": \"" << b.name << "\", \"letters\": " << b.letters
                  << ", \"windows\": " << b.windows << ", \"checks\": " << b.checks
                  << ", \"exact_24_hits\": " << b.exact_24_hits
                  << ", \"best_matches\": " << b.best_matches
                  << ", \"best_family\": \"" << FAM_NAMES[b.best_fam] << "\"}"
                  << (i + 1 < results.size() ? "," : "") << "\n";
    }
    std::cout << "  ]\n";
    std::cout << "}\n";
    return 0;
}
