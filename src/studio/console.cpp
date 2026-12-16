// Phase 6 fixed stereo offline graph. All file names and numeric ranges are local.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <string>
#include <vector>
using namespace std;
using Pair = array<float, 2>;
constexpr int framesPerBlock = 1024;
struct Track {
  ifstream in;
  int bus, pre;
  double send, pan;
  vector<pair<int,double>> points;
  int segment = 1;
  Pair data[framesPerBlock];
  double gain(int frame) {
    while (points[segment].first < frame) ++segment;
    auto [a, x] = points[segment-1];
    auto [b, y] = points[segment];
    return x + (y-x)*(frame-a)/(b-a);
  }
};

int main() {
  ifstream plan("routing");
  int frames, count, trigger, target;
  double depth, wet;
  if (!(plan >> frames >> count >> trigger >> target >> depth >> wet) ||
      frames<2 || frames>48000*604 || count<1 || count>8 || trigger<0 ||
      trigger>=count || target<0 || target>1) return 2;
  vector<Track> tracks(count);
  for (int n=0;n<count;++n) {
    Track& t=tracks[n];
    int size;
    if (!(plan>>t.bus>>t.pre>>t.send>>t.pan>>size) || t.bus<0 || t.bus>1 ||
        size<2 || size>128 || abs(t.pan)>1) return 3;
    for(int j=0;j<size;++j) {
      int at;
      double gain;
      if(!(plan>>at>>gain) || at<0 || at>frames || (j && at<=t.points.back().first)) return 4;
      t.points.emplace_back(at,gain);
    }
    if (t.points.front().first!=0 || t.points.back().first!=frames) return 5;
    t.in.open("in"+to_string(n),ios::binary);
  }
  ofstream outs[4];
  for (int i=0;i<4;++i) outs[i].open("bus"+to_string(i),ios::binary);
  // Four decorrelated delay lines with damping in the feedback path.
  vector<float> tank[4];
  int delay[]={1493,1747,2111,2593};
  double low[4]={};
  for(int i=0;i<4;++i) tank[i].resize(delay[i]);
  double envelope=0, maxDuck=0, peak=0, residual=0, tail=0;
  double dc[2]={};
  for(int start=0;start<frames;start+=framesPerBlock){
    const int len=min(framesPerBlock,frames-start);
    for(auto& t:tracks)
      if (!t.in.read(reinterpret_cast<char*>(t.data),len*sizeof(Pair))) return 6;
    Pair output[4][framesPerBlock];
    for(int j=0;j<len;++j){
      const int frame=start+j;
      auto cue=tracks[trigger].data[j];
      double detector=max(abs(cue[0]),abs(cue[1]));
      envelope+=(detector-envelope)*(detector>envelope?.008:.00018);
      double reduction=depth*clamp((envelope-.005)*18.,0.,1.);
      maxDuck=max(reduction,maxDuck);
      double bus[3][2]={};
      double input=0;
      for(auto& t:tracks){
        double gain=t.gain(frame);
        for(int ch=0;ch<2;++ch){
          double sample=t.data[j][ch];
          if(!isfinite(sample)||abs(sample)>=1) return 7;
          double post=sample*gain*sqrt(1+(ch?t.pan:-t.pan));
          bus[t.bus][ch]+=post;
          input+=.5*t.send*(t.pre?sample:post);
        }
      }
      double sum=0;
      for(int i=0;i<4;++i){
        low[i]+=.42*(tank[i][frame%delay[i]]-low[i]);
        sum+=low[i];
      }
      for(int i=0;i<4;++i) {
        tank[i][frame%delay[i]]=float(input+.60*(sum*.5-low[i]));
        bus[2][i%2]+=wet*.5*low[i];
      }
      for(int ch=0;ch<2;++ch){
        bus[target][ch]*=1-reduction;
        double full=0, check=0;
        for(int i=0;i<3;++i){
          full+=bus[i][ch];
          output[i][j][ch]=float(bus[i][ch]);
          if(!isfinite(output[i][j][ch])||abs(output[i][j][ch])>=1) return 8;
          check+=output[i][j][ch];
        }
        output[3][j][ch]=float(full);
        residual=max(residual,abs(check-output[3][j][ch]));
        peak=max(peak,abs(full));
        dc[ch]+=full;
        if(frame>=frames-96000) tail=max(tail,abs(full));
      }
    }
    for(int i=0;i<4;++i)
      if(!outs[i].write(reinterpret_cast<char*>(output[i]),len*sizeof(Pair))) return 9;
  }
  for(auto& out:outs){out.close(); if(!out) return 10;}
  ofstream stats("stats");
  stats<<setprecision(15)<<peak<<" "<<residual<<" "<<maxDuck<<" "<<tail<<" "
       <<dc[0]/frames<<" "<<dc[1]/frames;
  stats.close();
  return !stats || peak>=1 || peak<=0 || residual>=.0000316227766 ? 11:0;
}
