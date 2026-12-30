#include "cadical.hpp"
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using V = vector<int>;
CaDiCaL::Solver S;
int h, w, k, n, rounds, depth;
vector<V> adj, clauses, cuts;
V c, used, L, R;
set<int> holes;
int skipA = -1, skipB = -1;
int x(int a, int b) { return a * k + b + 1; }
bool fold = false;
int rotate90(int a) { return a % w * w + w - 1 - a / w; }
// Unordered vertex pairs follow the one-hot variables, in triangular order.
int id(int a, int b) {
  return n * k + 1 + max(a, b) * (max(a, b) - 1) / 2 + min(a, b);
}
int eq(int a, int b) {
  int e = id(a, b);
  if (fold)
    for (int r = 1; r <= 3; r++) {
      a = rotate90(a);
      b = rotate90(b);
      e = min(e, id(a, b));
    }
  return e;
}
set<V> distinct;
void add(V v) {
  for (int a : v)
    S.add(a);
  S.add(0);
  clauses.push_back(std::move(v));
}
void ban(V p) {
  V t;
  for (int i = 0; i < p.size() / 2; i++)
    t.push_back(-eq(p[i], p[i + p.size() / 2]));
  if (fold) {
    sort(t.begin(), t.end());
    if (!distinct.insert(t).second)
      return;
  }
  add(t);
  cuts.push_back(std::move(p));
}
bool edge(int a, int b) {
  return !(min(a, b) == skipA && max(a, b) == skipB) && !holes.count(a) &&
         !holes.count(b) && abs(a / w - b / w) + abs(a % w - b % w) == 1;
}
// L and R are disjoint simple paths reading the same word.
// A cross edge closes a square. Either ordering is sufficient for a cut.
void dfs(int a, int b) {
  L.push_back(a);
  R.push_back(b);
  used[a] = used[b] = 1;
  if (edge(a, R.front()) || edge(b, L.front())) {
    V p = L, q = R;
    if (!edge(a, R.front()))
      swap(p, q);
    p.insert(p.end(), q.begin(), q.end());
    ban(p);
  } else if (L.size() < depth) {
    for (int u : adj[a])
      if (!used[u])
        for (int v : adj[b])
          if (!used[v] && v != u && c[u] == c[v])
            dfs(u, v);
  }
  L.pop_back();
  R.pop_back();
  used[a] = used[b] = 0;
}
int main(int argc, char **argv) {
  if (argc < 7) {
    cerr << "h w k seed round_limit prefix "
            "[halfturn|quarter|fold|fixed|swap|omit id ...|edge u v]\n";
    return 1;
  }
  h = atoi(argv[1]);
  w = atoi(argv[2]);
  k = atoi(argv[3]);
  n = h * w;
  if (h < 1 || w < 1 || n < 2 || n > 180 || k < 2 || k > 12)
    return 1;
  S.set("quiet", 1);
  S.set("seed", atoi(argv[4]));
  S.set("elim", 0);
  int budget = atoi(argv[5]);
  string out = argv[6];
  string mode = argc == 8 ? argv[7] : "";
  bool pinned = mode == "fixed" || mode == "swap";
  fold = mode == "fold" || pinned;
  if (pinned && (k != 6 || h % 2))
    return 1;
  if (fold && w != h)
    return 1;
  bool deletion = argc == 10 && string(argv[7]) == "edge";
  if (deletion) {
    skipA = atoi(argv[8]);
    skipB = atoi(argv[9]);
  }
  bool rotating = !deletion && argc > 7 && string(argv[7]) != "omit";
  if (!rotating && !deletion)
    for (int a = 8; a < argc; a++)
      holes.insert(atoi(argv[a]));
  adj.resize(n);
  c.resize(n);
  used.resize(n);
  for (int i = 0; i < n; i++) {
    V one;
    for (int z = 0; z < k; z++)
      one.push_back(x(i, z));
    add(one);
    for (int z = 0; z < k; z++)
      for (int j = 0; j < z; j++)
        add({-x(i, z), -x(i, j)});
    // First occurrences follow palette order except when testing a fixed
    // action.
    if (!pinned)
      for (int z = 1; z < k; z++) {
        V a = {-x(i, z)};
        for (int j = 0; j < i; j++)
          a.push_back(x(j, z - 1));
        add(a);
      }
    for (int j = 0; j < n; j++)
      if (edge(i, j))
        adj[i].push_back(j);
    for (int j = 0; j < i; j++) {
      for (int z = 0; z < k; z++)
        add({-x(i, z), -x(j, z), eq(i, j)});
      if (edge(i, j))
        add({-eq(i, j)});
    }
  }
  for (int a = 0; a < n; a++)
    for (int b : adj[a])
      for (int d : adj[b])
        if (d != a)
          for (int e : adj[d])
            if (e != b && e > a)
              ban({a, b, d, e});
  if (rotating) {
    // Restrict to a rotation combined with an unknown palette permutation.
    // This mode only exports SAT witnesses.
    bool quarter = fold || string(argv[7]) == "quarter";
    if (quarter ? h != w : string(argv[7]) != "halfturn")
      return 1;
    if (pinned) {
      add({x((h / 2 - 1) * w + w / 2 - 1, 0)});
      for (int i = 0; i < n; i++)
        for (int z = 0; z < 6; z++) {
          int target = z < 4 ? (z + 1) % 4 : (mode == "swap" ? 9 - z : z);
          add({-x(i, z), x(rotate90(i), target)});
        }
    } else {
      auto perm = [&](int i, int j) {
        return id(n - 1, n - 2) + 1 + i * k + j;
      };
      for (int z = 0; z < k; z++) {
        V row;
        for (int t = 0; t < k; t++) {
          row.push_back(perm(z, t));
          for (int u = 0; u < t; u++)
            add({-perm(z, t), -perm(z, u)});
          for (int i = 0; i < n; i++)
            add({-x(i, z), -perm(z, t),
                 x(quarter ? (i % w) * w + w - 1 - i / w : n - i - 1, t)});
        }
        add(row);
      }
    }
  }
  for (rounds = 0; rounds < budget; rounds++) {
    int ret = S.solve();
    if (ret == 20) {
      // Export only the input clauses. A fresh, nonincremental solver
      // produces the DRAT proof, without trusting incremental state.
      if (rotating) {
        cout << "restricted exhausted" << endl;
        return 3;
      }
      ofstream f(out + ".cnf");
      f << "p cnf " << eq(n - 1, n - 2) << " " << clauses.size() << "\n";
      for (auto &v : clauses) {
        for (int a : v)
          f << a << " ";
        f << "0\n";
      }
      ofstream g(out + ".cuts");
      g << h << " " << w << " " << k << "\n";
      if (deletion) {
        ofstream omit(out + ".edge");
        omit << skipA << " " << skipB << "\n";
      }
      if (!holes.empty()) {
        ofstream mask(out + ".mask");
        for (int a : holes)
          mask << a << " ";
        mask << "\n";
      }
      for (auto &p : cuts) {
        for (int a : p)
          g << a << " ";
        g << "\n";
      }
      cout << "UNSAT rounds=" << rounds << " paths=" << cuts.size() << endl;
      return 0;
    }
    if (ret != 10)
      return 2;
    for (int i = 0; i < n; i++)
      for (int z = 0; z < k; z++)
        if (S.val(x(i, z)) > 0)
          c[i] = z;
    size_t before = cuts.size();
    // A shallow violation suffices to reject this model. Accept only after
    // reaching a half-length covering every possible square in the graph.
    for (depth = 4; true; depth *= 2) {
      for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++)
          if (c[i] == c[j])
            dfs(i, j);
      if (cuts.size() != before || 2 * depth >= n)
        break;
    }
    if (before == cuts.size()) {
      ofstream f(out + ".grid");
      f << h << " " << w << " " << k << "\n";
      for (int i = 0; i < n; i++)
        f << (holes.count(i) ? -1 : c[i]) << ((i + 1) % w ? ' ' : '\n');
      cout << "SAT rounds=" << rounds << " paths=" << cuts.size() << endl;
      return 0;
    }
    if (rounds % 100 == 0)
      cerr << rounds << " " << cuts.size() << " " << depth << endl;
  }
  cout << "UNKNOWN rounds=" << rounds << endl;
  return 3;
}
