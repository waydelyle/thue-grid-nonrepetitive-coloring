// Exact nonrepetitive (Thue) vertex coloring verifier for rectangular grids.
// Implements three independent exact modes with zero path-length cap:
//   --mode pure   : Unmerged parallel-prefix DFS (no state merging)
//   --mode memo   : Lossless exact-state deduplicated parallel-prefix DFS
//   --mode brute  : Literal enumeration of all even-length simple paths
// Also supports exhaustive calibration (--calibrate) and single-edge deletion (--drop-edge u v).

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>

namespace {

struct Bitset256 {
    std::array<uint64_t, 4> w{0, 0, 0, 0};

    bool test(int i) const { return (w[i >> 6] >> (i & 63)) & 1ULL; }
    void set(int i) { w[i >> 6] |= (1ULL << (i & 63)); }
    void reset(int i) { w[i >> 6] &= ~(1ULL << (i & 63)); }
    bool operator==(const Bitset256& o) const { return w == o.w; }
};

struct StateKey {
    uint16_t u;
    uint16_t v;
    Bitset256 visited;

    bool operator==(const StateKey& o) const {
        return u == o.u && v == o.v && visited == o.visited;
    }
};

struct StateHash {
    size_t operator()(const StateKey& s) const noexcept {
        uint64_t h = (uint64_t(s.u) << 16) ^ uint64_t(s.v);
        for (uint64_t x : s.visited.w) {
            h ^= x + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2);
        }
        return static_cast<size_t>(h);
    }
};

struct Grid {
    int h = 0;
    int w = 0;
    int k = 0;
    int n = 0;
    std::vector<int> color; // -1 for omitted vertex
    std::vector<std::vector<int>> adj;
    std::vector<Bitset256> adj_mask;
};

bool load_grid(const std::string& path, int drop_u, int drop_v, Grid& g, std::string& err) {
    std::ifstream in(path);
    if (!in) {
        err = "cannot open file";
        return false;
    }
    std::vector<std::vector<int>> rows;
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream iss(line);
        std::vector<int> vals;
        int x;
        while (iss >> x) vals.push_back(x);
        if (!vals.empty()) rows.push_back(std::move(vals));
    }
    if (rows.empty() || rows[0].size() != 3) {
        err = "invalid header";
        return false;
    }
    g.h = rows[0][0];
    g.w = rows[0][1];
    g.k = rows[0][2];
    if (g.h < 1 || g.w < 1 || g.k < 1) {
        err = "non-positive dimensions";
        return false;
    }
    g.n = g.h * g.w;
    if (g.n > 256) {
        err = "grid exceeds 256-vertex bitset limit";
        return false;
    }
    if (static_cast<int>(rows.size()) != g.h + 1) {
        err = "row count mismatch";
        return false;
    }
    g.color.assign(g.n, -1);
    for (int r = 0; r < g.h; ++r) {
        if (static_cast<int>(rows[r + 1].size()) != g.w) {
            err = "column count mismatch";
            return false;
        }
        for (int c = 0; c < g.w; ++c) {
            int val = rows[r + 1][c];
            if (val < -1 || val >= g.k) {
                err = "color out of palette range";
                return false;
            }
            g.color[r * g.w + c] = val;
        }
    }
    g.adj.assign(g.n, {});
    g.adj_mask.assign(g.n, Bitset256{});
    int du = std::min(drop_u, drop_v);
    int dv = std::max(drop_u, drop_v);
    bool dropped_found = (drop_u < 0);
    for (int r = 0; r < g.h; ++r) {
        for (int c = 0; c < g.w; ++c) {
            int u = r * g.w + c;
            if (g.color[u] < 0) continue;
            const int dirs[2][2] = {{0, 1}, {1, 0}};
            for (const auto& d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= g.h || nc >= g.w) continue;
                int v = nr * g.w + nc;
                if (g.color[v] < 0) continue;
                if (std::min(u, v) == du && std::max(u, v) == dv) {
                    dropped_found = true;
                    continue;
                }
                g.adj[u].push_back(v);
                g.adj[v].push_back(u);
                g.adj_mask[u].set(v);
                g.adj_mask[v].set(u);
            }
        }
    }
    if (!dropped_found) {
        err = "dropped edge not present in active grid";
        return false;
    }
    return true;
}

bool validate_witness_path(const Grid& g, const std::vector<int>& path) {
    if (path.size() < 2 || path.size() % 2 != 0) return false;
    size_t half = path.size() / 2;
    Bitset256 seen{};
    for (size_t i = 0; i < path.size(); ++i) {
        int v = path[i];
        if (v < 0 || v >= g.n || g.color[v] < 0 || seen.test(v)) return false;
        seen.set(v);
        if (i > 0 && !g.adj_mask[path[i - 1]].test(v)) return false;
    }
    for (size_t i = 0; i < half; ++i) {
        if (g.color[path[i]] != g.color[path[i + half]]) return false;
    }
    return true;
}

struct Result {
    bool valid = true;
    uint64_t nodes = 0;
    int max_half = 0;
    std::vector<int> witness;
};

Result check_parallel_dfs(const Grid& g, bool use_memo) {
    Result res;
    // Step 0: check properness (r = 1)
    for (int u = 0; u < g.n; ++u) {
        if (g.color[u] < 0) continue;
        for (int v : g.adj[u]) {
            if (u < v && g.color[u] == g.color[v]) {
                res.valid = false;
                res.witness = {u, v};
                return res;
            }
        }
    }
    std::vector<int> left_path;
    std::vector<int> right_path;
    left_path.reserve(g.n / 2 + 1);
    right_path.reserve(g.n / 2 + 1);
    Bitset256 visited{};
    std::unordered_set<StateKey, StateHash> dead;

    auto dfs = [&](auto&& self, int u, int v, int root_w) -> bool {
        res.nodes++;
        int half = static_cast<int>(left_path.size());
        if (half > res.max_half) res.max_half = half;

        if (g.adj_mask[u].test(root_w)) {
            res.witness = left_path;
            res.witness.insert(res.witness.end(), right_path.begin(), right_path.end());
            return true;
        }
        if (use_memo) {
            StateKey key{static_cast<uint16_t>(u), static_cast<uint16_t>(v), visited};
            if (!dead.insert(key).second) return false;
        }
        for (int nu : g.adj[u]) {
            if (visited.test(nu)) continue;
            int c_nu = g.color[nu];
            for (int nv : g.adj[v]) {
                if (nv == nu || visited.test(nv) || g.color[nv] != c_nu) continue;
                visited.set(nu);
                visited.set(nv);
                left_path.push_back(nu);
                right_path.push_back(nv);
                if (self(self, nu, nv, root_w)) return true;
                left_path.pop_back();
                right_path.pop_back();
                visited.reset(nu);
                visited.reset(nv);
            }
        }
        return false;
    };

    for (int root_w = 0; root_w < g.n; ++root_w) {
        if (g.color[root_w] < 0) continue;
        if (use_memo) dead.clear();
        for (int v0 = 0; v0 < g.n; ++v0) {
            if (v0 == root_w || g.color[v0] != g.color[root_w]) continue;
            visited = Bitset256{};
            visited.set(v0);
            visited.set(root_w);
            left_path.assign(1, v0);
            right_path.assign(1, root_w);
            if (dfs(dfs, v0, root_w, root_w)) {
                res.valid = false;
                return res;
            }
        }
    }
    return res;
}

Result check_brute(const Grid& g) {
    Result res;
    std::vector<int> path;
    path.reserve(g.n);
    Bitset256 visited{};

    auto dfs = [&](auto&& self, int u) -> bool {
        res.nodes++;
        size_t len = path.size();
        if (len >= 2 && (len % 2 == 0)) {
            size_t half = len / 2;
            if (static_cast<int>(half) > res.max_half) res.max_half = static_cast<int>(half);
            bool eq = true;
            for (size_t i = 0; i < half; ++i) {
                if (g.color[path[i]] != g.color[path[i + half]]) {
                    eq = false;
                    break;
                }
            }
            if (eq) {
                res.witness = path;
                return true;
            }
        }
        for (int nu : g.adj[u]) {
            if (visited.test(nu)) continue;
            visited.set(nu);
            path.push_back(nu);
            if (self(self, nu)) return true;
            path.pop_back();
            visited.reset(nu);
        }
        return false;
    };

    for (int s = 0; s < g.n; ++s) {
        if (g.color[s] < 0) continue;
        visited = Bitset256{};
        visited.set(s);
        path.assign(1, s);
        if (dfs(dfs, s)) {
            res.valid = false;
            return res;
        }
    }
    return res;
}

int run_calibration(int h, int w, int k) {
    Grid g;
    g.h = h;
    g.w = w;
    g.k = k;
    g.n = h * w;
    g.color.assign(g.n, 0);
    g.adj.assign(g.n, {});
    g.adj_mask.assign(g.n, Bitset256{});
    for (int r = 0; r < h; ++r) {
        for (int c = 0; c < w; ++c) {
            int u = r * w + c;
            if (c + 1 < w) {
                int v = u + 1;
                g.adj[u].push_back(v);
                g.adj[v].push_back(u);
                g.adj_mask[u].set(v);
                g.adj_mask[v].set(u);
            }
            if (r + 1 < h) {
                int v = u + w;
                g.adj[u].push_back(v);
                g.adj[v].push_back(u);
                g.adj_mask[u].set(v);
                g.adj_mask[v].set(u);
            }
        }
    }
    uint64_t total = 1;
    for (int i = 0; i < g.n; ++i) total *= static_cast<uint64_t>(k);
    uint64_t valid_count = 0;
    for (uint64_t idx = 0; idx < total; ++idx) {
        uint64_t t = idx;
        for (int i = 0; i < g.n; ++i) {
            g.color[i] = static_cast<int>(t % k);
            t /= k;
        }
        auto rb = check_brute(g);
        auto rp = check_parallel_dfs(g, false);
        auto rm = check_parallel_dfs(g, true);
        if (rb.valid != rp.valid || rb.valid != rm.valid) {
            std::cerr << "CALIBRATION MISMATCH at idx=" << idx << "\n";
            return 2;
        }
        if (!rp.valid && !validate_witness_path(g, rp.witness)) {
            std::cerr << "INVALID WITNESS at idx=" << idx << "\n";
            return 2;
        }
        if (rb.valid) valid_count++;
    }
    std::cout << "CALIBRATE " << h << "x" << w << " k=" << k
              << " total=" << total << " valid=" << valid_count << " PASS\n";
    return 0;
}

} // namespace

int main(int argc, char** argv) {
    if (argc >= 2 && std::string(argv[1]) == "--calibrate") {
        if (argc != 5) {
            std::cerr << "Usage: verify_thue --calibrate h w k\n";
            return 2;
        }
        return run_calibration(std::atoi(argv[2]), std::atoi(argv[3]), std::atoi(argv[4]));
    }

    std::string mode = "pure";
    int drop_u = -1, drop_v = -1;
    std::string path;

    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--mode" && i + 1 < argc) {
            mode = argv[++i];
        } else if (arg == "--drop-edge" && i + 2 < argc) {
            drop_u = std::atoi(argv[++i]);
            drop_v = std::atoi(argv[++i]);
        } else if (!arg.empty() && arg[0] != '-') {
            path = arg;
        } else {
            std::cerr << "Unknown option: " << arg << "\n";
            return 2;
        }
    }
    if (path.empty()) {
        std::cerr << "Usage: verify_thue [--mode pure|memo|brute] [--drop-edge u v] <grid_file>\n";
        return 2;
    }

    Grid g;
    std::string err;
    if (!load_grid(path, drop_u, drop_v, g, err)) {
        std::cout << "ERROR " << err << "\n";
        return 2;
    }

    auto t0 = std::chrono::steady_clock::now();
    Result res;
    if (mode == "pure") {
        res = check_parallel_dfs(g, false);
    } else if (mode == "memo") {
        res = check_parallel_dfs(g, true);
    } else if (mode == "brute") {
        res = check_brute(g);
    } else {
        std::cerr << "Unknown mode: " << mode << "\n";
        return 2;
    }
    auto t1 = std::chrono::steady_clock::now();
    double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();

    if (res.valid) {
        std::cout << "ACCEPT mode=" << mode << " dim=" << g.h << "x" << g.w
                  << " k=" << g.k << " nodes=" << res.nodes
                  << " max_r=" << res.max_half << " ms=" << ms << "\n";
        return 0;
    }
    if (!validate_witness_path(g, res.witness)) {
        std::cerr << "INTERNAL ERROR: emitted witness failed self-check\n";
        return 3;
    }
    std::cout << "REJECT mode=" << mode << " dim=" << g.h << "x" << g.w
              << " k=" << g.k << " len=" << res.witness.size() << " word=";
    for (int v : res.witness) std::cout << g.color[v];
    std::cout << " path=";
    for (size_t i = 0; i < res.witness.size(); ++i) {
        if (i) std::cout << ",";
        std::cout << res.witness[i];
    }
    std::cout << "\n";
    return 1;
}
