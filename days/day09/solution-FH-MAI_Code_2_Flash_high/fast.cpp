#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <deque>
#include <queue>
#include <functional>
#include <cstdint>
#include <cstdio>
using namespace std;

int dr[4]={-1,1,0,0},dc[4]={0,0,-1,1};
unsigned char pt[6][4]={{1,1,0,0},{0,0,1,1},{0,1,0,1},{0,1,1,0},{1,0,0,1},{1,0,1,0}};
int opp(int d){return d==0?1:d==1?0:d==2?3:2;}
bool compat(int a,int b,int d){return pt[a][d]==pt[b][opp(d)];}

int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 ifstream f("inputs/day09/puzzle_input.txt");string s;vector<string> g;
 while(getline(f,s)){if(!s.empty()&&s.back()==13)s.pop_back();g.push_back(s);}int R=g.size(),C=g[0].size(),N=R*C;
 vector<unsigned char>d(N);
 // Part One deductions
 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;char x=g[r][c];if(x=='#')d[i]=0;else if(x=='|')d[i]=1;else if(x=='-')d[i]=2;else if(x=='F')d[i]=4;else if(x=='7')d[i]=8;else if(x=='L')d[i]=16;else if(x=='J')d[i]=32;else d[i]=63;}
 bool changed=true;
 while(changed){changed=false;for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;if(g[r][c]!='.')continue;unsigned char p=63;
  for(int a=0;a<6;a++)if(p&(1<<a)){bool ok=true;for(int q=0;q<4;q++){int rr=r+dr[q],cc=c+dc[q];bool con=pt[a][q];if(rr<0||rr>=R||cc<0||cc>=C){if(con)ok=false;break;}char x=g[rr][cc];if(x=='#'){if(con)ok=false;break;}else if(x!='.'){int b=-1;if(x=='|')b=0;else if(x=='-')b=1;else if(x=='F')b=2;else if(x=='7')b=3;else if(x=='L')b=4;else if(x=='J')b=5;if(con!=(pt[b][opp(q)]))ok=false;break;}}
  if(!ok)p&=~(1<<a);}
  if(p&&(p&(p-1))==0){int a=0;while(!(p&(1<<a)))a++;g[r][c]="|-F7LJ"[a];d[i]=p;changed=true;}
 }}
 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;char x=g[r][c];if(x=='#')d[i]=0;else if(x=='|')d[i]=1;else if(x=='-')d[i]=2;else if(x=='F')d[i]=4;else if(x=='7')d[i]=8;else if(x=='L')d[i]=16;else if(x=='J')d[i]=32;else d[i]=63;}

 vector<unsigned char> work=d;uint64_t nodes=0;
 function<bool(vector<unsigned char>&)>dfs;
 dfs=[&](vector<unsigned char>&w)->bool{
  nodes++;if((nodes&((1<<20)-1))==0)fprintf(stderr,"nodes=%llu\n",(unsigned long long)nodes);
  // arc consistency
  deque<pair<int,int>>q;
  for(int i=0;i<N;i++)if(w[i])for(int qd=0;qd<4;qd++){int r=i/C,c=i%C,rr=r+dr[qd],cc=c+dc[qd];if(rr>=0&&rr<R&&cc>=0&&cc<C&&w[rr*C+cc])q.push_back({i,rr*C+cc});}
  while(!q.empty()){auto z=q.front();q.pop_front();int a=z.first,b=z.second,ar=a/C,ac=a%C,br=b/C,bc=b%C,qd=br==ar-1?0:br==ar+1?1:bc==ac-1?2:3;unsigned char nd=w[a];
   for(int sa=0;sa<6;sa++)if(nd&(1<<sa)){bool sup=false;for(int sb=0;sb<6;sb++)if(w[b]&(1<<sb)&&compat(sa,sb,qd)){sup=true;break;}if(!sup)nd&=~(1<<sa);}
   if(nd!=w[a]){w[a]=nd;if(!nd)return false;int r=a/C,c=a%C;for(int qd2=0;qd2<4;qd2++){int rr=r+dr[qd2],cc=c+dc[qd2];if(rr>=0&&rr<R&&cc>=0&&cc<C&&w[rr*C+cc])q.push_back({rr*C+cc,a});}}
  }
  // boundary and obstruction
  for(int i=0;i<N;i++)if(w[i]){int r=i/C,c=i%C;for(int qd=0;qd<4;qd++){int rr=r+dr[qd],cc=c+dc[qd];if(rr<0||rr>=R||cc<0||cc>=C||!w[rr*C+cc])for(int sa=0;sa<6;sa++)if(pt[sa][qd])w[i]&=~(1<<sa);}if(!w[i])return false;}
  int chosen=-1,best=7;
  for(int i=0;i<N;i++)if(w[i]&&__builtin_popcount(w[i])>1){int cnt=__builtin_popcount(w[i]);if(cnt<best){best=cnt;chosen=i;}}
  if(chosen<0){
   // single component of the trace graph
   vector<char>vis(N,0);int start=-1,count=0;for(int i=0;i<N;i++)if(w[i]){if(start<0)start=i;count++;}if(start<0)return false;queue<int>qv;qv.push(start);vis[start]=1;int seen=0;
   while(!qv.empty()){int i=qv.front();qv.pop();seen++;int r=i/C,c=i%C;int sa=0;while(!(w[i]&(1<<sa)))sa++;for(int qd=0;qd<4;qd++)if(pt[sa][qd]){int rr=r+dr[qd],cc=c+dc[qd];if(rr>=0&&rr<R&&cc>=0&&cc<C&&w[rr*C+cc]){int j=rr*C+cc;if(!vis[j]){vis[j]=1;qv.push(j);}}}}
   if(seen!=count)return false;work=w;return true;
  }
  unsigned char vals=w[chosen];for(int sa=0;sa<6;sa++)if(vals&(1<<sa)){vector<unsigned char>nw=w;nw[chosen]=1<<sa;if(dfs(nw))return true;}return false;
 };
 if(!dfs(work)){cout<<"NO SOLUTION\n";return 0;}uint64_t total=0;
 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;if(work[i]){int sa=0;while(!(work[i]&(1<<sa)))sa++;uint64_t base=sa==0?2:sa==1?3:sa==2?5:sa==3?7:sa==4?11:13;total+=base*(1ull+r+1000ull*c);}}cout<<total<<"\n";
}
