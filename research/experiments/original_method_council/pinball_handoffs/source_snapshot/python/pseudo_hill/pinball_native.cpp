// Deterministic swept-circle physics for the local Pinball-geometry experiment.
// This is our simulator, not a port of the original benchmark's discrete engine.
#include <algorithm>
#include <cmath>
#include <cstddef>
struct V { double x,y; V operator+(V b)const{return{x+b.x,y+b.y};}
 V operator-(V b)const{return{x-b.x,y-b.y};} V operator*(double k)const{return{x*k,y*k};} };
static double dot(V a,V b){return a.x*b.x+a.y*b.y;}
static double norm(V a){return std::sqrt(dot(a,a));}
static V unit(V a){double n=norm(a);return n>1e-15?a*(1/n):V{0,0};}
static double clamp(double x,double lo,double hi){return std::max(lo,std::min(hi,x));}

extern "C" {
// Polygon storage: flat xy vertices with polygon offsets. Boundary polygons are
// ordinary obstacles. Valid means the whole circle is in free space.
int pinball_valid(double x,double y,double radius,const double* xy,const int* offsets,int polys){
 V q{x,y};if(x<radius||y<radius||x>1-radius||y>1-radius)return 0;
 for(int p=0;p<polys;p++){
  bool inside=false;
  for(int k=offsets[p];k<offsets[p+1];k++){
   int j=k+1==offsets[p+1]?offsets[p]:k+1;
   V a{xy[2*k],xy[2*k+1]},b{xy[2*j],xy[2*j+1]},e=b-a;
   double t=clamp(dot(q-a,e)/dot(e,e),0,1);
   if(norm(q-(a+e*t))<radius-1e-9)return 0;
   if((a.y>y)!=(b.y>y) && x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)inside=!inside;
  }
  if(inside)return 0;
 }
 return 1;
}

void pinball_step(int count,const double* input,const double* actions,double* output,
 double* residuals,int* contacts,const double* xy,const int* offsets,int polys,
 double radius,double force,double speed,double drag,double cap){
 for(int i=0;i<count;i++){
  const double* s=input+7*i;const double* a=actions+6*i;double* o=output+7*i;
  V pos{s[0],s[1]},v{clamp(s[2]+force*clamp(a[0],-1,1),-speed,speed),
                       clamp(s[3]+force*clamp(a[1],-1,1),-speed,speed)};
  double remain=1;int hits=0;
  // Exact first impact with each segment's capsule; at most eight impacts/frame.
  for(int iteration=0;iteration<8&&remain>1e-12;iteration++){
   V d=v*remain,normal{0,0};double earliest=2;
   auto consider=[&](double t,V n){
    if(t>=-1e-10&&t<=1&&t<earliest&&dot(d,n)<-1e-14){earliest=std::max(0.,t);normal=n;}
   };
   for(int p=0;p<polys;p++)for(int k=offsets[p];k<offsets[p+1];k++){
    int j=k+1==offsets[p+1]?offsets[p]:k+1;
    V a0{xy[2*k],xy[2*k+1]},b0{xy[2*j],xy[2*j+1]},e=b0-a0;
    double len=norm(e);V tangent=e*(1/len),n{-tangent.y,tangent.x};
    double distance=dot(pos-a0,n),denom=dot(d,n);
    if(std::abs(denom)>1e-15)for(double sign:{-1.,1.}){
     double t=(sign*radius-distance)/denom,along=dot(pos+d*t-a0,tangent);
     if(along>=0&&along<=len)consider(t,n*sign);
    }
    // Checking each edge's starting endpoint covers every vertex once.
    V rel=pos-a0;double aa=dot(d,d),bb=2*dot(rel,d),cc=dot(rel,rel)-radius*radius;
    double disc=bb*bb-4*aa*cc;
    if(aa>1e-20&&disc>=0){double t=(-bb-std::sqrt(disc))/(2*aa);consider(t,unit(pos+d*t-a0));}
   }
   if(earliest>1){pos=pos+d;remain=0;break;}
   pos=pos+d*earliest+normal*1e-10;v=v-normal*(2*dot(v,normal));
   remain*=1-earliest;hits++;
  }
  // Corrections are explicit transitions, never hidden in physical integration.
  double correction[4];for(int k=0;k<4;k++)correction[k]=clamp(a[k+2],-1,1)*cap;
  for(int group=0;group<2;group++){
   double requested=std::abs(correction[group*2])+std::abs(correction[group*2+1]);
   double factor=requested>0?std::min(1.,s[5+group]/requested):0;
   correction[group*2]*=factor;correction[group*2+1]*=factor;
  }
  V candidate=pos+V{correction[0],correction[1]};
  // A jump can cross a wall but must end in a valid physical configuration.
  if(pinball_valid(candidate.x,candidate.y,radius,xy,offsets,polys))pos=candidate;
  else correction[0]=correction[1]=0;
  v.x=clamp(v.x+2*speed*correction[2],-speed,speed)*drag;
  v.y=clamp(v.y+2*speed*correction[3],-speed,speed)*drag;
  o[0]=pos.x;o[1]=pos.y;o[2]=v.x;o[3]=v.y;o[4]=s[4]+1;
  o[5]=std::max(0.,s[5]-std::abs(correction[0])-std::abs(correction[1]));
  o[6]=std::max(0.,s[6]-std::abs(correction[2])-std::abs(correction[3]));
  for(int k=0;k<4;k++)residuals[4*i+k]=correction[k];contacts[i]=hits;
 }
}
}
