#include <string>
#include <vector>
#include <fstream>
#include <iostream>
#include <deque>
#include <unordered_set>
#include <cstdint>
using namespace std;
const int DR[4]={-1,1,0,0},DC[4]={0,0,-1,1};
const char CH[6]={'|','-','F','7','L','J'};
const int BASE[6]={2,3,5,7,11,13};
const bool OP[6][4]={ {1,1,0,0},{0,0,1,1},{1,0,0,1},{1,0,1,0},{0,1,0,1},{0,1,1,0} };
int main(){ifstream fp("days/day09/solution-FH-MAI_Code_2_Flash_low/partial.txt");vector<string>g;string s;while(getline(fp,s))if(s.size())g.push_back(s);int H=g.size(),W=g[0].size(),N=H*W;vector<uint32_t>d(N,63);
for(int r=0;r<H;r++)for(int c=0;c<W;c++){int i=r*W+c;if(g[r][c]=='#')d[i]=0;else if(g[r][c]!='.')for(int z=0;z<6;z++)if(CH[z]==g[r][c])d[i]=1u<<z;}
vector<vector<pair<int,int>>>adj(N);for(int r=0;r<H;r++)for(int c=0;c<W;c++){int i=r*W+c;if(!d[i])continue;for(int q=0;q<4;q++){int rr=r+DR[q],cc=c+DC[q];if(rr>=0&&rr<H&&cc>=0&&cc<W&&d[rr*W+cc])adj[i].push_back({rr*W+cc,q});}}
uint64_t nodes=0;
function<bool(vector<uint32_t>&)>prop=[&](vector<uint32_t>&a){deque<int>q;for(int i=0;i<N;i++)if(a[i])q.push_back(i);while(!q.empty()){int i=q.front();q.pop_front();int r=i/W,c=i%W;uint32_t nd=a[i];for(int z=0;z<6;z++)if((nd>>z)&1){for(int qd=0;qd<4;qd++){int rr=r+DR[qd],cc=c+DC[qd];bool bad=false;if(rr<0||rr>=H||cc<0||cc>=W){if(OP[z][qd])bad=true;}else{int j=rr*W+cc;if(!a[j]){if(OP[z][qd])bad=true;}else{bool ok=false;for(int t=0;t<6;t++)if((a[j]>>t)&1){int oq=qd^1;if(OP[z][qd]&&OP[t][oq])ok=true;if(!OP[z][qd]&&!OP[t][oq])ok=true;}if(!ok)bad=true;}}if(bad){nd&=~(1u<<z);break;}}}if(!nd)return false;if(nd!=a[i]){a[i]=nd;for(auto e:adj[i])q.push_back(e.first);}}return true;};
function<vector<uint32_t>* (vector<uint32_t>)> dfs;dfs=[&](vector<uint32_t>a)->vector<uint32_t>*{nodes++;if(!prop(a))return nullptr;int best=-1,bc=7;for(int i=0;i<N;i++)if(a[i]&&(a[i]&a[i]-1)){int cnt=__builtin_popcount(a[i]);if(cnt<bc){bc=cnt;best=i;}}if(best<0){vector<char>seen(N);unordered_set<int>s;int st=-1;for(int i=0;i<N;i++)if(a[i]){st=i;break;}deque<int>q;q.push_back(st);seen[st]=1;while(!q.empty()){int i=q.front();q.pop_front();int r=i/W,c=i%W,sz=__builtin_ctz(a[i]);for(int qd=0;qd<4;qd++)if(OP[sz][qd]){int rr=r+DR[qd],cc=c+DC[qd];if(rr>=0&&rr<H&&cc>=0&&cc<W){int j=rr*W+cc;if(a[j]&&!seen[j])seen[j]=1,q.push_back(j);}}}for(int i=0;i<N;i++)if(a[i]&&!seen[i])return nullptr;return new vector<uint32_t>(a);}for(int z=0;z<6;z++)if((a[best]>>z)&1){vector<uint32_t>b=a;b[best]=1u<<z;auto ans=dfs(b);if(ans)return ans;}return nullptr;};
auto z=dfs(d);if(!z){cout<<"NONE "<<nodes<<"\n";return 0;}long long total=0;for(int r=0;r<H;r++)for(int c=0;c<W;c++){int i=r*W+c;if((*z)[i]){int sz=__builtin_ctz((*z)[i]);total+=(long long)BASE[sz]*(1+r+1000*c);}}cout<<total<<" "<<nodes<<"\n";
}
