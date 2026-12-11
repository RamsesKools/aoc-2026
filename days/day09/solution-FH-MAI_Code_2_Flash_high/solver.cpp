#include <bits/stdc++.h>
using namespace std;

int dr4[4]={-1,1,0,0};
int dc4[4]={0,0,-1,1};
unsigned char dirs[6][4]={
 {1,1,0,0},{0,0,1,1},{0,1,0,1},{0,1,1,0},{1,0,0,1},{1,0,1,0}
};

bool compatible(int a,int b,int di){
 int opp=(di==0?1:di==1?0:di==2?3:2);
 return dirs[a][di]==dirs[b][opp];
}

int main(){
 ifstream fin("inputs/day09/puzzle_input.txt");
 string line; vector<string> g;
 while(getline(fin,line)){if(!line.empty()&&line.back()=='\r')line.pop_back();g.push_back(line);}
 int R=g.size(),C=g[0].size();
 vector<unsigned char> dom(R*C,63),baseDom(R*C,63);
 vector<char> type(R*C);
 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;char ch=g[r][c];type[i]=ch;if(ch=='#')dom[i]=0;else if(ch!='.')dom[i]=63;else dom[i]=63;}

 // Repeat the safe, uniquely-deducible Part One rules.
 bool changed=true;
 while(changed){changed=false;for(int r=0;r<R;r++)for(int c=0;c<C;c++){
  int i=r*C+c;if(type[i]!='.')continue;unsigned char possible=63;
  for(int a=0;a<6;a++)if(possible&(1<<a)){bool ok=true;
   for(int di=0;di<4;di++){int rr=r+dr4[di],cc=c+dc4[di];bool connects=dirs[a][di];
    if(rr<0||rr>=R||cc<0||cc>=C){if(connects){ok=false;break;}continue;}
    char ch=g[rr][cc];if(ch=='#'){if(connects){ok=false;break;}}
    else if(ch!='.'){int b=-1;if(ch=='|')b=0;else if(ch=='-')b=1;else if(ch=='F')b=2;else if(ch=='7')b=3;else if(ch=='L')b=4;else if(ch=='J')b=5;int opp=di==0?1:di==1?0:di==2?3:2;if(connects!=dirs[b][opp]){ok=false;break;}}}
   if(!ok)possible&=~(1<<a);
  }
  if(possible&&!(possible&(possible-1))){int a=__builtin_ctz(possible);char ch="|-F7LJ"[a];g[r][c]=ch;type[i]=ch;dom[i]=possible;changed=true;}
 }}

 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;char ch=g[r][c];if(ch=='#')dom[i]=0;else if(ch=='|')dom[i]=1;else if(ch=='-')dom[i]=2;else if(ch=='F')dom[i]=4;else if(ch=='7')dom[i]=8;else if(ch=='L')dom[i]=16;else if(ch=='J')dom[i]=32;else dom[i]=63;}baseDom=dom;

 auto propagate=[](vector<unsigned char>&d,const int R,const int C,unsigned char*unused)->bool{
  deque<pair<int,int>>q;
  for(int i=0;i<R*C;i++)if(d[i])for(int di=0;di<4;di++){int r=i/C,c=i%C,rr=r+dr4[di],cc=c+dc4[di];if(rr>=0&&rr<R&&cc>=0&&cc<C&&d[rr*C+cc])q.push_back({i,rr*C+cc});}
  while(!q.empty()){auto[a,b]=q.front();q.pop_front();int ar=a/C,ac=a%C,br=b/C,bc=b%C;int di=br==ar-1?0:br==ar+1?1:bc==ac-1?2:3;unsigned char nd=d[a];
   for(int sa=0;sa<6;sa++)if(nd&(1<<sa)){bool support=false;for(int sb=0;sb<6;sb++)if(d[b]&(1<<sb)&&compatible(sa,sb,di)){support=true;break;}if(!support)nd&=~(1<<sa);}
   if(nd!=d[a]){d[a]=nd;if(!nd)return false;int r=a/C,c=a%C;for(int dj=0;dj<4;dj++){int rr=r+dr4[dj],cc=c+dc4[dj];if(rr>=0&&rr<R&&cc>=0&&cc<C&&d[rr*C+cc])q.push_back({rr*C+cc,a});}}
  }
  for(int i=0;i<R*C;i++)if(d[i]){int r=i/C,c=i%C;for(int di=0;di<4;di++){int rr=r+dr4[di],cc=c+dc4[di];if(rr<0||rr>=R||cc<0||cc>=C||!d[rr*C+cc])for(int sa=0;sa<6;sa++)if(dirs[sa][di])d[i]&=~(1<<sa);}if(!d[i])return false;}
  return true;
 };

 function<bool(vector<unsigned char>&)>dfs;
 vector<unsigned char>work;
 unsigned long long nodes=0;
 dfs=[&](vector<unsigned char>&d)->bool{
  nodes++;if(!propagate(d,R,C,nullptr))return false;
  int chosen=-1,best=7;
  for(int i=0;i<R*C;i++)if(d[i]&&(d[i]&-d[i])!=d[i]){int cnt=__builtin_popcount(d[i]);if(cnt<best){chosen=i;best=cnt;}}
  if(chosen==-1){
   vector<char>vis(R*C,0);int start=-1,traceCount=0;for(int i=0;i<R*C;i++)if(d[i]){traceCount++;if(start<0)start=i;}
   if(start<0)return false;queue<int>q;q.push(start);vis[start]=1;int count=0;
   while(!q.empty()){int i=q.front();q.pop();count++;int r=i/C,c=i%C;int sa=__builtin_ctz(d[i]);for(int di=0;di<4;di++)if(dirs[sa][di]){int rr=r+dr4[di],cc=c+dc4[di];if(rr>=0&&rr<R&&cc>=0&&cc<C&&d[rr*C+cc]){int j=rr*C+cc;if(!vis[j]){vis[j]=1;q.push(j);}}}}
   if(count!=traceCount)return false;work=d;return true;
  }
  unsigned char vals=d[chosen];for(int a=0;a<6;a++)if(vals&(1<<a)){vector<unsigned char>nd=d;nd[chosen]=1<<a;if(dfs(nd))return true;}return false;
 };

 work=baseDom;if(!dfs(work)){cout<<"NO SOLUTION\n";return 0;}unsigned long long total=0;
 for(int r=0;r<R;r++)for(int c=0;c<C;c++){int i=r*C+c;if(work[i]){int a=__builtin_ctz(work[i]);unsigned long long base=a==0?2:a==1?3:a==2?5:a==3?7:a==4?11:13;total+=base*(1ull+r+1000ull*c);}}
 cout<<total<<"\n";
}
