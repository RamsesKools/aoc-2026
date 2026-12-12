import re
text=open('inputs/day12/puzzle_input.txt').read()
rooms={}
for part in re.split(r'\n\n(?=Room ")',text.strip()):
 m=re.match(r'Room "([^"]+)":\n(.*)',part,re.S)
 if m:
  n=m.group(1);rs,ms=re.split(r'\n\n',m.group(2).strip());rooms[n]=(rs.splitlines(),ms.splitlines())
rec_rows=[];mud_rows=[]
for ci in range(128):
 n=chr(ci)
 if n in rooms:
  rec_rows.append('{'+','.join('{'+','.join(str(ord(c)) for c in row)+'}' for row in rooms[n][0])+'}')
  mud_rows.append('{'+','.join('{'+','.join(str(ord(c)) for c in row)+'}' for row in rooms[n][1])+'}')
 else:rec_rows.append('{}');mud_rows.append('{}')
cpp=r'''#include <cstdint>
#include <iostream>
#include <queue>
#include <unordered_map>
#include <vector>
using u64=std::uint64_t;
static constexpr u64 BASE=19,WIDTH=6131066257801ULL;
static char REC[128][19][19]={__REC__};
static char MUD[128][19][19]={__MUD__};
struct XY{u64 x,y;bool operator==(XY const&o)const{return x==o.x&&y==o.y;}};
struct Hash{size_t operator()(XY const&p)const{u64 z=p.x^(p.y+0x9e3779b97f4a7c15ULL+(p.x<<6)+(p.x>>2));z^=z>>30;z*=0xbf58476d1ce4e5b9ULL;z^=z>>27;z*=0x94d049bb133111ebULL;z^=z>>31;return z;}};
struct Node{XY p;u64 g,h;};struct Cmp{bool operator()(Node const&a,Node const&b)const{return a.h>b.h;}};
static std::unordered_map<XY,bool,Hash> open_cache;
static inline bool open_at(u64 x,u64 y){XY p{x,y};auto ci=open_cache.find(p);if(ci!=open_cache.end())return ci->second;char name='T';u64 block=WIDTH/BASE;for(int level=0;level<9;level++){u64 rx=(x/block)%BASE,ry=(y/block)%BASE;name=REC[(unsigned char)name][ry][rx];block/=BASE;}bool v=MUD[(unsigned char)name][y%BASE][x%BASE]=='.';open_cache.emplace(p,v);return v;}
int main(){std::priority_queue<Node,std::vector<Node>,Cmp>pq;std::unordered_map<XY,u64,Hash>dist;dist.reserve(100000000);open_cache.reserve(150000000);for(u64 y=0;y<WIDTH;y++)if(open_at(0,y)){XY p{0,y};dist[p]=0;pq.push({p,0,WIDTH-1});}while(!pq.empty()){Node cur=pq.top();pq.pop();auto it=dist.find(cur.p);if(it==dist.end()||it->second!=cur.g)continue;if(cur.p.x==WIDTH-1){std::cout<<cur.g<<"\n";return 0;}u64 nx[4]={cur.p.x+1,cur.p.x,cur.p.x-1,cur.p.x};u64 ny[4]={cur.p.y,cur.p.y+1,cur.p.y,cur.p.y-1};for(int d=0;d<4;d++){if(nx[d]>=WIDTH||ny[d]>=WIDTH)continue;if(!open_at(nx[d],ny[d]))continue;XY np{nx[d],ny[d]};u64 ng=cur.g+1;auto jt=dist.find(np);if(jt==dist.end()||ng<jt->second){dist[np]=ng;pq.push({np,ng,ng+(WIDTH-1-nx[d])});}}}std::cout<<"NO PATH\n";}
'''
cpp=cpp.replace('__REC__',','.join(rec_rows)).replace('__MUD__',','.join(mud_rows))
open('days/day12/solution-FH-MAI_Code_2_Flash_high/astar.cpp','w').write(cpp)
