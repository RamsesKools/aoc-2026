#include <bits/stdc++.h>
using namespace std;
using ll=long long;
const ll INF=4e18;
const int N=19,B=76;
struct Room { vector<string> rec,mund; };
struct Sum { ll d[B][B]; };

int leftid(int r){return r;} int rightid(int r){return 19+r;} int topid(int c){return 38+c;} int bottomid(int c){return 57+c;}

int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 ifstream f("../../../inputs/day12/puzzle_input.txt"); string s((istreambuf_iterator<char>(f)),{});
 unordered_map<char,Room> rooms;
 size_t pos=0;
 while(pos<s.size()){size_t q=s.find("Room ",pos);if(q==string::npos)break;size_t qt=s.find('"',q);char c=s[qt+1];size_t nl=s.find('\n',qt);pos=nl+1;Room r;
  for(int i=0;i<N;i++){size_t e=s.find('\n',pos);r.rec.push_back(s.substr(pos,e-pos));pos=e+1;} while(pos<s.size()&&s[pos]=='\n')pos++;
  for(int i=0;i<N;i++){size_t e=s.find('\n',pos);r.mund.push_back(s.substr(pos,e-pos));pos=e+1;} while(pos<s.size()&&s[pos]=='\n')pos++;rooms[c]=r;}
 vector<char> names;for(auto& x:rooms)names.push_back(x.first);
 unordered_map<char,Sum> sums[9];
 for(char c:names){Sum z;for(int i=0;i<B;i++)for(int j=0;j<B;j++)z.d[i][j]=INF;
  auto &g=rooms[c].mund;
  auto open=[&](int y,int x){return y>=0&&y<N&&x>=0&&x<N&&g[y][x]=='.';};
  for(int src=0;src<B;src++){int y,x;
   if(src<19)y=src,x=0;else if(src<38)y=src-19,x=18;else if(src<57)y=0,x=src-38;else y=18,x=src-57;
   if(!open(y,x))continue;vector<vector<ll>> ds(N,vector<ll>(N,INF));ds[y][x]=0;priority_queue<pair<ll,pair<int,int>>,vector<pair<ll,pair<int,int>>>,greater<>>pq;pq.push({0,{y,x}});
   while(!pq.empty()){auto [du,p]=pq.top();pq.pop();int yy=p.first,xx=p.second;if(du!=ds[yy][xx])continue;for(auto [dy,dx]:{pair{-1,0},{1,0},{0,-1},{0,1}}){int ny=yy+dy,nx=xx+dx;if(open(ny,nx)&&du+1<ds[ny][nx]){ds[ny][nx]=du+1;pq.push({du+1,{ny,nx}});}}}
   for(int r=0;r<N;r++)if(open(r,0))z.d[src][leftid(r)]=ds[r][0];
   for(int r=0;r<N;r++)if(open(r,18))z.d[src][rightid(r)]=ds[r][18];
   for(int c0=0;c0<N;c0++)if(open(0,c0))z.d[src][topid(c0)]=ds[0][c0];
   for(int c0=0;c0<N;c0++)if(open(18,c0))z.d[src][bottomid(c0)]=ds[18][c0];
  }sums[0][c]=z;
 }
 for(int dep=1;dep<=8;dep++){
  for(char c:names){Sum z;for(int i=0;i<B;i++)for(int j=0;j<B;j++)z.d[i][j]=INF;auto &g=rooms[c].rec;
   for(int src=0;src<B;src++){int by,bx,local;
    if(src<19){by=src;bx=0;local=src;} else if(src<38){by=src-19;bx=18;local=src;} else if(src<57){by=0;bx=src-38;local=src;} else {by=18;bx=src-57;local=src;}
    char ch=g[by][bx];bool open=false;for(int k=0;k<B;k++)if(sums[dep-1][ch].d[local][k]<INF||sums[dep-1][ch].d[k][local]<INF)open=true;if(!open)continue;
    vector<ll> ds(N*N*B,INF);auto id=[&](int y,int x,int k){return (y*N+x)*B+k;};int st=id(by,bx,local);ds[st]=0;priority_queue<pair<ll,int>,vector<pair<ll,int>>,greater<>>pq;pq.push({0,st});
    while(!pq.empty()){auto [du,u]=pq.top();pq.pop();if(du!=ds[u])continue;int k=u%B, t=u/B, yy=t/N,xx=t%N;Sum &s=sums[dep-1][g[yy][xx]];
     for(int kk=0;kk<B;kk++){ll w=s.d[k][kk];if(w<INF){int v=id(yy,xx,kk);if(du+w<ds[v]){ds[v]=du+w;pq.push({du+w,v});}}}
     int ny=-1,nx=-1,nk=-1;
     if(k<19){ny=yy,nx=xx-1;if(nx>=0)nk=k;}else if(k<38){ny=yy,nx=xx+1;if(nx>=0&&nx<N)nk=k-19;}else if(k<57){ny=yy-1,nx=xx;if(ny>=0)nk=k;}else{ny=yy+1,nx=xx;if(ny<N)nk=k;}
     // Crossing from room boundary to adjacent room boundary must adjust side IDs.
     if(k<19){ny=yy,nx=xx-1;if(nx>=0)nk=19+(k);}
     else if(k<38){ny=yy,nx=xx+1;if(nx<N)nk=k-19;}
     else if(k<57){ny=yy-1,nx=xx;if(ny>=0)nk=57+(k-38);}
     else{ny=yy+1,nx=xx;if(ny<N)nk=38+(k-57);}
     if(ny>=0&&ny<N&&nx>=0&&nx<N){int v=id(ny,nx,nk);if(du+1<ds[v]){ds[v]=du+1;pq.push({du+1,v});}}
    }
    for(int r=0;r<N;r++)z.d[src][leftid(r)]=ds[id(r,0,leftid(r))];
    for(int r=0;r<N;r++)z.d[src][rightid(r)]=ds[id(r,18,rightid(r))];
    for(int c0=0;c0<N;c0++)z.d[src][topid(c0)]=ds[id(0,c0,topid(c0))];
    for(int c0=0;c0<N;c0++)z.d[src][bottomid(c0)]=ds[id(18,c0,bottomid(c0))];
   }sums[dep][c]=z;
  }cerr<<"depth "<<dep<<"\n";
 }
 ll ans=INF;Sum &t=sums[8]['T'];for(int l=0;l<N;l++)for(int r=0;r<N;r++)ans=min(ans,t.d[l][19+r]);cout<<ans<<"\n";
}
