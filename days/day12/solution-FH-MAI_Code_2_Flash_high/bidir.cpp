#include <algorithm>
#include <cstdint>
#include <iostream>
#include <queue>
#include <regex>
#include <fstream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

using u64 = std::uint64_t;
static constexpr u64 BASE=19;
static constexpr u64 WIDTH=6131066257801ULL;
static char rec[128][19][19];
static char mud[128][19][19];

static inline u64 key(u64 x,u64 y){ return (x<<43)|y; }
static inline u64 mx(u64 k){ return k>>43; }
static inline u64 my(u64 k){ return k & ((1ULL<<43)-1); }

static std::unordered_map<u64,bool> open_cache;
static inline bool open_at(u64 x,u64 y){
    u64 k=key(x,y); auto it=open_cache.find(k); if(it!=open_cache.end()) return it->second;
    char name='T'; u64 pow=WIDTH/BASE;
    for(int level=0;level<9;level++){
        u64 rx=(x/pow)%BASE, ry=(y/pow)%BASE;
        name=rec[(unsigned char)name][ry][rx];
        pow/=BASE;
    }
    u64 rx=x%BASE, ry=y%BASE;
    bool v=mud[(unsigned char)name][ry][rx]=='.'; open_cache.emplace(k,v); return v;
}

struct Node{u64 k,g;}; struct Cmp{bool operator()(Node const&a,Node const&b)const{return a.g>b.g;}};
static std::unordered_map<u64,u64> distF,distR;

static u64 relax(std::priority_queue<Node,std::vector<Node>,Cmp>& pq,
                 std::unordered_map<u64,u64>& ds,
                 std::unordered_map<u64,u64>& dt,
                 u64& best){
    Node cur=pq.top();pq.pop(); auto it=ds.find(cur.k); if(it==ds.end()||it->second!=cur.g)return UINT64_MAX;
    u64 x=mx(cur.k),y=my(cur.k);
    u64 coords[4][2]={{x+1,y},{x,y+1},{x-1,y},{x,y-1}};
    for(auto &c:coords){
        u64 nx=c[0],ny=c[1];
        if(nx>=WIDTH||ny>=WIDTH)continue;
        if(!open_at(nx,ny))continue;
        u64 nk=key(nx,ny),ng=cur.g+1;
        auto old=ds.find(nk); if(old==ds.end()||ng<old->second){ds[nk]=ng;pq.push({nk,ng});}
        auto meet=dt.find(nk); if(meet!=dt.end()&&ng+meet->second<best)best=ng+meet->second;
    }
    return cur.g;
}

int main(){
    std::ifstream fin("/Users/ramses.kools/orca/workspaces/aoc-2026/day12-FH-MAI_Code_2_Flash_high/inputs/day12/puzzle_input.txt");
    std::string text((std::istreambuf_iterator<char>(fin)),std::istreambuf_iterator<char>());
    std::istringstream input(text); std::string line, name;
    while (std::getline(input,line)) {
        if(line.size()>6 && line.substr(0,6)=="Room "") {
            name=line.substr(6,line.find('\"',6)-6);
            while(std::getline(input,line) && line.empty()){}
            for(int y=0;y<19;y++){for(int x=0;x<19;x++)rec[(unsigned char)name[0]][y][x]=line[x];std::getline(input,line);}
            while(std::getline(input,line) && line.empty()){}
            for(int y=0;y<19;y++){for(int x=0;x<19;x++)mud[(unsigned char)name[0]][y][x]=line[x];std::getline(input,line);}
        }
    }

    for(std::sregex_iterator it(text.begin(),text.end(),rm),end;it!=end;++it){
        char name=(*it)[1].str()[0];
        std::string rs=(*it)[2].str(),ms=(*it)[3].str();
        std::istringstream rr(rs),mm(ms); std::string line;
        for(int y=0;y<19;y++){std::getline(rr,line);for(int x=0;x<19;x++)rec[(unsigned char)name][y][x]=line[x];}
        for(int y=0;y<19;y++){std::getline(mm,line);for(int x=0;x<19;x++)mud[(unsigned char)name][y][x]=line[x];}
    }

    distF.reserve(20000000);distR.reserve(20000000);open_cache.reserve(30000000);
    std::priority_queue<Node,std::vector<Node>,Cmp> pf,pr;
    for(u64 y=0;y<WIDTH;y++){
        if(open_at(0,y)){u64 k=key(0,y);distF[k]=0;pf.push({k,0});}
        if(open_at(WIDTH-1,y)){u64 k=key(WIDTH-1,y);distR[k]=0;pr.push({k,0});}
    }
    u64 best=UINT64_MAX;
    // Standard bidirectional Dijkstra stop when frontier costs meet.
    while(!pf.empty()&&!pr.empty()){
        if(pf.top().g+pr.top().g>=best)break;
        if(pf.size()<=pr.size()){
            Node cur=pf.top();pf.pop();if(distF.find(cur.k)==distF.end()||distF[cur.k]!=cur.g)continue;
            u64 x=mx(cur.k),y=my(cur.k);u64 ng=cur.g+1;
            u64 nx[4]={x+1,x,x-1,x},ny[4]={y,y+1,y,y-1};
            for(int d=0;d<4;d++){if(nx[d]>=WIDTH||ny[d]>=WIDTH)continue;if(!open_at(nx[d],ny[d]))continue;u64 nk=key(nx[d],ny[d]);auto oi=distF.find(nk);if(oi==distF.end()||ng<oi->second){distF[nk]=ng;pf.push({nk,ng});}auto ri=distR.find(nk);if(ri!=distR.end()&&ng+ri->second<best)best=ng+ri->second;}
        }else{
            Node cur=pr.top();pr.pop();if(distR.find(cur.k)==distR.end()||distR[cur.k]!=cur.g)continue;
            u64 x=mx(cur.k),y=my(cur.k);u64 ng=cur.g+1;
            u64 nx[4]={x+1,x,x-1,x},ny[4]={y,y+1,y,y-1};
            for(int d=0;d<4;d++){if(nx[d]>=WIDTH||ny[d]>=WIDTH)continue;if(!open_at(nx[d],ny[d]))continue;u64 nk=key(nx[d],ny[d]);auto oi=distR.find(nk);if(oi==distR.end()||ng<oi->second){distR[nk]=ng;pr.push({nk,ng});}auto fi=distF.find(nk);if(fi!=distF.end()&&ng+fi->second<best)best=ng+fi->second;}
        }
    }
    std::cout<<best<<"\n";
}
