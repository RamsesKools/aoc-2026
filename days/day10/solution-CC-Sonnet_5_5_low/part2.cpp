// Day 10 part 2. Every robot is alone in its own walled area with one shelter
// (asserted), so there are no collisions and the goal is a single joint state.
// Small regions: plain BFS over joint states. Large regions: A* with exact
// distances for every 4-robot subset as a consistent lower bound.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using u64 = uint64_t;

struct Robot { vector<array<int, 4>> next; int start, goal; };

vector<Robot> parse(const vector<string>& g) {
    vector<Robot> robots;
    map<pair<int, int>, int> covered;
    for (int r = 0; r < (int)g.size(); r++)
        for (int c = 0; c < (int)g[r].size(); c++) {
            if (g[r][c] != '@') continue;
            assert(!covered.count({r, c}));
            vector<pair<int, int>> cells{{r, c}};
            map<pair<int, int>, int> index{{{r, c}, 0}};
            Robot robot{{}, 0, -1};
            int shelters = 0;
            for (size_t i = 0; i < cells.size(); i++) {
                auto [y, x] = cells[i];
                covered[{y, x}] = 1;
                if (g[y][x] == 'S') robot.goal = i, shelters++;
                array<int, 4> n;
                const int dy[] = {-1, 1, 0, 0}, dx[] = {0, 0, -1, 1};
                for (int m = 0; m < 4; m++) {
                    int a = y + dy[m], b = x + dx[m];
                    if (a < 0 || a >= (int)g.size() || b < 0 || b >= (int)g[a].size() || g[a][b] == '#') {
                        n[m] = i;
                        continue;
                    }
                    auto it = index.find({a, b});
                    if (it == index.end()) {
                        it = index.emplace(make_pair(a, b), cells.size()).first;
                        cells.push_back({a, b});
                    }
                    n[m] = it->second;
                }
                robot.next.push_back(n);
            }
            assert(shelters == 1);
            robots.push_back(robot);
        }
    return robots;
}

u64 step(const vector<Robot>& rs, u64 s, int m) {
    u64 out = 0, mul = 1;
    for (auto& r : rs) {
        u64 n = r.next.size();
        out += mul * r.next[s % n][m];
        s /= n;
        mul *= n;
    }
    return out;
}
u64 pack(const vector<Robot>& rs, bool goal) {
    u64 out = 0, mul = 1;
    for (auto& r : rs) out += mul * (goal ? r.goal : r.start), mul *= r.next.size();
    return out;
}

int bfs(const vector<Robot>& rs, u64 total) {
    vector<bool> seen(total);
    u64 goal = pack(rs, true);
    vector<u64> cur{pack(rs, false)}, nxt;
    seen[cur[0]] = true;
    for (int d = 0; !cur.empty(); d++) {
        nxt.clear();
        for (u64 s : cur) {
            if (s == goal) return d;
            for (int m = 0; m < 4; m++) {
                u64 t = step(rs, s, m);
                if (!seen[t]) seen[t] = true, nxt.push_back(t);
            }
        }
        cur.swap(nxt);
    }
    return -1;
}

// distance to goal for every joint state of a subset of robots
vector<uint16_t> backward(const vector<Robot>& rs) {
    u64 total = 1;
    for (auto& r : rs) total *= r.next.size();
    vector<uint32_t> head(total, UINT32_MAX), link(total * 4);
    for (u64 s = 0; s < total; s++)
        for (int m = 0; m < 4; m++) {
            u64 t = step(rs, s, m), e = s * 4 + m;
            link[e] = head[t];
            head[t] = e;
        }
    vector<uint16_t> dist(total, UINT16_MAX);
    vector<u64> q{pack(rs, true)};
    dist[q[0]] = 0;
    for (size_t i = 0; i < q.size(); i++)
        for (uint32_t e = head[q[i]]; e != UINT32_MAX; e = link[e]) {
            u64 p = e / 4;
            if (dist[p] == UINT16_MAX) dist[p] = dist[q[i]] + 1, q.push_back(p);
        }
    return dist;
}

int astar(const vector<Robot>& rs) {
    int n = rs.size(), k = 4;
    struct Table { vector<int> ids; vector<uint16_t> dist; };
    vector<Table> tables;
    for (int mask = 0; mask < (1 << n); mask++) {
        if (__builtin_popcount(mask) != k) continue;
        Table t;
        vector<Robot> sub;
        for (int i = 0; i < n; i++)
            if (mask >> i & 1) t.ids.push_back(i), sub.push_back(rs[i]);
        t.dist = backward(sub);
        tables.push_back(move(t));
    }
    fprintf(stderr, "  %zu lower-bound tables built\n", tables.size());
    auto h = [&](u64 s) {
        int pos[64];
        for (int i = 0; i < n; i++) pos[i] = s % rs[i].next.size(), s /= rs[i].next.size();
        int best = 0;
        for (auto& t : tables) {
            u64 code = 0, mul = 1;
            for (int i : t.ids) code += mul * pos[i], mul *= rs[i].next.size();
            best = max(best, (int)t.dist[code]);
        }
        return best;
    };
    u64 start = pack(rs, false), goal = pack(rs, true);
    unordered_map<u64, int> g{{start, 0}};
    vector<vector<pair<u64, int>>> buckets(70000);
    buckets[h(start)].push_back({start, 0});
    size_t expanded = 0;
    for (size_t f = 0; f < buckets.size(); f++)
        while (!buckets[f].empty()) {
            auto [s, d] = buckets[f].back();
            buckets[f].pop_back();
            if (g[s] != d) continue;
            if (s == goal) return d;
            if (++expanded % 1000000 == 0) fprintf(stderr, "  expanded %zu, f=%zu\n", expanded, f);
            for (int m = 0; m < 4; m++) {
                u64 t = step(rs, s, m);
                auto it = g.find(t);
                if (it != g.end() && it->second <= d + 1) continue;
                g[t] = d + 1;
                buckets[max((size_t)(d + 1 + h(t)), f)].push_back({t, d + 1});
            }
        }
    return -1;
}

int main(int argc, char** argv) {
    ifstream in(argv[1]);
    assert(in);
    vector<string> grid;
    string line;
    vector<int> answers;
    auto flush = [&] {
        if (grid.empty()) return;
        auto rs = parse(grid);
        double size = 1;
        for (auto& r : rs) size *= r.next.size();
        assert(size < 1.8e19);
        int a = size <= 2e8 ? bfs(rs, (u64)size) : astar(rs);
        assert(a >= 0);
        printf("robots=%zu min=%d\n", rs.size(), a);
        fflush(stdout);
        answers.push_back(a);
        grid.clear();
    };
    while (getline(in, line))
        if (line.empty()) flush();
        else grid.push_back(line);
    flush();
    unsigned __int128 p = 1;
    for (int a : answers) p *= a;
    assert(p <= UINT64_MAX);
    printf("product: %llu\n", (unsigned long long)p);
}
