package main
import("bufio";"fmt";"os")
var sh=[6]byte{'|','-','F','7','L','J'}
var base=[6]int{2,3,5,7,11,13}
var dr=[4]int{-1,1,0,0}; var dc=[4]int{0,0,-1,1}
var op=[6][4]bool{{true,true,false,false},{false,false,true,true},{true,false,false,true},{true,false,true,false},{false,true,false,true},{false,true,true,false}}
func main(){f,_:=os.Open("days/day09/solution-FH-MAI_Code_2_Flash_low/partial.txt");sc:=bufio.NewScanner(f);var g []string;for sc.Scan(){if sc.Text()!= "" {g=append(g,sc.Text())}}H,W:=len(g),len(g[0]);N:=H*W;a:=make([]uint8,N)
 for r:=0;r<H;r++{for c:=0;c<W;c++{i:=r*W+c;if g[r][c]=='#'{a[i]=0}else if g[r][c]!='.'{for z:=0;z<6;z++{if sh[z]==g[r][c]{a[i]=1<<z}}}}}
 nei:=make([][][2]int,N);for r:=0;r<H;r++{for c:=0;c<W;c++{i:=r*W+c;if a[i]==0{continue};for q:=0;q<4;q++{rr,cc:=r+dr[q],c+dc[q];if rr>=0&&rr<H&&cc>=0&&cc<W&&a[rr*W+cc]!=0{nei[i]=append(nei[i],[2]int{rr*W+cc,q})}}}}
 var nodes int64
 var prop func([]uint8)bool
 prop=func(d []uint8)bool{q:=make([]int,N);head,tail:=0,0;for i:=range d{if d[i]!=0{q[tail]=i;tail++}};for head<tail{i:=q[head];head++;if d[i]==0{continue};r,c:=i/W,i%W;nd:=d[i];for z:=0;z<6;z++{if nd&(1<<z)!=0{for qq:=0;qq<4;qq++{rr,cc:=r+dr[qq],c+dc[qq];bad:=false;if rr<0||rr>=H||cc<0||cc>=W{if op[z][qq]{bad=true}}else{j:=rr*W+cc;if d[j]==0{if op[z][qq]{bad=true}}else{ok:=false;o:=qq^1;for t:=0;t<6;t++{if d[j]&(1<<t)!=0&& (op[z][qq]&&op[t][o] || !op[z][qq]&&!op[t][o]){ok=true}};if !ok{bad=true}}};if bad{nd &^=1<<z;break}}};if nd==0{return false};if nd!=d[i]{d[i]=nd;for _,e:=range nei[i]{j:=e[0];q[tail]=j;tail++}}};return true}
 var dfs func([]uint8)*[]uint8
 dfs=func(d []uint8)*[]uint8{nodes++;if !prop(d){return nil};best,bc:=-1,7;for i:=range d{if d[i]!=0&&(d[i]&d[i]-1)!=0{cnt:=0;for z:=0;z<6;z++{if d[i]&(1<<z)!=0{cnt++}};if cnt<bc{bc,best=cnt,i}}};if best<0{seen:=make([]bool,N);st:=-1;for i:=range d{if d[i]!=0{st=i;break}};if st<0{return nil};seen[st]=true;qq:=[]int{st};for len(qq)>0{i:=qq[0];qq=qq[1:];r,c:=i/W,i%W;z:=0;for d[i]&(1<<z)==0{z++};for q:=0;q<4;q++{if op[z][q]{rr,cc:=r+dr[q],c+dc[q];if rr>=0&&rr<H&&cc>=0&&cc<W{j:=rr*W+cc;if d[j]!=0&&!seen[j]{seen[j]=true;qq=append(qq,j)}}}}};for i:=range d{if d[i]!=0&&!seen[i]{return nil}};return &d};for z:=0;z<6;z++{if d[best]&(1<<z)!=0{b:=append([]uint8(nil),d...);b[best]=1<<z;if x:=dfs(b);x!=nil{return x}}};return nil}
 x:=dfs(a);if x==nil{fmt.Println("NONE",nodes);return};total:=0;for r:=0;r<H;r++{for c:=0;c<W;c++{i:=r*W+c;if (*x)[i]!=0{z:=0;for (*x)[i]&(1<<z)==0{z++};total+=base[z]*(1+r+1000*c)}}};fmt.Println(total,nodes)
}
