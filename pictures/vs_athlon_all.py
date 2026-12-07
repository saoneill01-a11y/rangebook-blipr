"""BLIPR vs an Athlon Rangecraft on the same shots, every load so far: per-shot difference strips.
Data: recordings-kept/*_athlon/ and sessions/2026-12-06_1358, _1444 (shot numbers vs reference.csv)."""
import os, statistics as st, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image
BL="#00949c"; AT="#eb6834"; INK="#1d2b2d"; INK2="#55605f"; MUT="#8a9391"; TEAL="#0e5a61"; SURF="#fcfcfb"; GRID="#e6e8e6"
# (BLIPR, Athlon) pairs
s308=[(2771.4,2764.1),(2785.1,2778.5),(2768.7,2761.5),(2772.9,2767.7),(2790.1,2783.8)]          # angled in ~6 deg
blk=[(1029.1,1027.6),(999.5,999.7),(995.4,1005.2),(986.3,983.3),(945.2,949.5),(959.2,963.9),(964.6,965.9),(946.4,951.1)]  # at the measured position
blk_pre=[(892.7,906.2),(1014.7,1020.7)]                                                         # before the position was measured
a38=[934.1,989.2,1030.2,1028.2,1012.5,1010.8,1008.5,967.5,1039.7,1008.5,774.3,934.7,1041.7,994.8,990.2,943.9,1056.8,1007.5,935.7,977.7]
b38=[937.4,984.9,1031.6,1019.3,1005.9,None,1008.2,964.1,1033.5,1005.8,783.2,935.7,1044.8,1005.3,989.8,949.4,1053.5,1010.3,937.1,982.4]
d38=[b-a for b,a in zip(b38,a38) if b]
dif=lambda p:[b-a for b,a in p]
loads=[(".308 Win", "about 2,770 fps", dif(s308), [], "5 of 5"),
       ("300 Blackout subsonic", "950–1,030 fps", dif(blk), dif(blk_pre), "10 of 10"),
       (".38 Special, lever rifle", "770–1,060 fps", d38, [], "19 of 20")]
plt.rcParams.update({"font.family":"Helvetica Neue","font.size":13})
fig=plt.figure(figsize=(12,8.4),dpi=150,facecolor=SURF)
ban=Image.open(os.path.expanduser("~/Claude/Developer/rangebook/public/img/rb-banner.png"))
bax=fig.add_axes([0.04,0.865,0.30,0.11]); bax.imshow(ban); bax.axis("off")
fig.text(0.96,0.94,"BLIPR radar chronograph vs Athlon",ha="right",fontsize=22,weight="bold",color=INK)
fig.text(0.96,0.900,"Every shot measured by both chronographs at once  ·  Nov 27 and Dec 6, 2026",ha="right",fontsize=12.5,color=INK2)
for i,(name,speed,d,pre,read) in enumerate(loads):
    x=0.04+i*0.315; ax=fig.add_axes([x,0.69,0.295,0.17]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01,0.02),0.98,0.96,boxstyle="round,pad=0,rounding_size=0.06",fc="white",ec=GRID,lw=1.2,transform=ax.transAxes))
    ax.text(0.06,0.80,name,fontsize=13.5,weight="bold",color=INK,transform=ax.transAxes,va="center")
    ax.text(0.06,0.62,speed,fontsize=10.5,color=INK2,transform=ax.transAxes,va="center")
    ax.text(0.06,0.32,f"{st.mean(d):+.1f} fps",fontsize=24,weight="bold",color=TEAL,transform=ax.transAxes,va="center")
    ax.text(0.06,0.10,f"average  ·  SD {st.stdev(d):.1f}  ·  {read} read",fontsize=10.5,color=INK2,transform=ax.transAxes,va="center")
ax=fig.add_axes([0.25,0.17,0.70,0.44]); ax.set_facecolor(SURF)
for i,(name,speed,d,pre,read) in enumerate(loads):
    y=len(loads)-1-i
    off=[((k%5)-2)*0.06 for k in range(len(d))]
    ax.scatter(d,[y+o for o in off],s=70,color=BL,zorder=3,edgecolor="white",lw=0.8)
    if pre: ax.scatter(pre,[y+0.15]*len(pre),s=70,facecolor="white",edgecolor=BL,lw=1.6,zorder=3)
    ax.plot([st.mean(d)]*2,[y-0.3,y+0.3],color=TEAL,lw=2.5,zorder=4)
    fig.text(0.235,0.17+0.44*(y+0.5)/len(loads),name,ha="right",va="center",fontsize=13,weight="bold",color=INK)
ax.axvline(0,color=AT,lw=2,zorder=2)
ax.text(0.3,2.62,"Athlon",color=AT,fontsize=11.5,weight="bold")
ax.set_xlim(-16,16); ax.set_ylim(-0.5,len(loads)-0.5); ax.set_yticks([])
ax.set_xticks(range(-15,16,5)); ax.xaxis.grid(True,color=GRID,lw=1,zorder=0)
ax.set_xlabel("BLIPR minus Athlon, each shot (fps)",color=INK2)
for s in ["top","right","left"]: ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#b8bdbb"); ax.tick_params(colors=INK2,length=0)
fig.text(0.04,0.045,"Dots: one shot each; bar: the average. 300 Blackout: the two open dots came before BLIPR's position was measured and entered.\n"
         ".308: BLIPR level with the bore, 7.5\" beside, 12\" behind the muzzle, angled about 6° in. 5.56 / .223 doesn't read yet.",fontsize=10,color=MUT)
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out","blipr_vs_athlon_2026-12-06.png")
fig.savefig(out,facecolor=SURF); print(out)
