import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
BLUE, GRAY, ORANGE, INK, MUTED = "#0072B2", "#A6A6A6", "#D55E00", "#252423", "#605E5C"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.edgecolor":"#D0D0D0","axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED})
ext = pd.read_csv("data/growth_extract.csv"); y = ext[ext.year==2024]
ly, nf, mc, end = y.ending_aum_ly.sum(), y.net_flows.sum(), y.market_change.sum(), y.ending_aum.sum()
def clean(ax):
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    ax.grid(axis="x" if ax.get_xlim() else "y", color="#EEEEEE", lw=0.8); ax.set_axisbelow(True)
# A waterfall
fig, ax = plt.subplots(figsize=(9,5))
steps=[("Dec 2023 AUM",0,ly,"#D9D9D9"),("Net flows",ly,nf,BLUE),("Market change",ly+nf,mc,GRAY),("Dec 2024 AUM",0,end,"#D9D9D9")]
for i,(lab,b,h,c) in enumerate(steps):
    ax.bar(i,h/1e9,bottom=b/1e9,color=c,width=0.6)
    v = h if lab.startswith("Dec") else h
    txt = f"${v/1e9:.2f}B" if abs(v)>=1e9 else f"+${v/1e6:.1f}M"
    if lab=="Market change": txt=f"+${v/1e9:.2f}B"
    ax.text(i,(b+h)/1e9+0.15,txt,ha="center",color=INK,fontsize=10)
ax.set_xticks(range(4),[s[0] for s in steps]); ax.set_ylim(0,14); ax.set_ylabel("AUM ($B)")
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.grid(axis="y",color="#EEEEEE"); ax.set_axisbelow(True)
ax.set_title("Option A - Waterfall: markets added \\$2.01B; net flows added \\$77.5M",loc="left",color=INK,fontsize=12)
fig.text(0.01,0.01,"Prototype from data/growth_extract.csv (2024 rows only). Power BI: Waterfall chart.",color=MUTED,fontsize=8)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig("design/prototypes/option_a_waterfall.png",dpi=150); plt.close(fig)
# B stacked bar by tier and region
fig, axes = plt.subplots(1,2,figsize=(11,4.6))
for ax,dim,title in ((axes[0],"client_tier","By client tier"),(axes[1],"region","By region")):
    g = y.groupby(dim)[["net_flows","market_change"]].sum(); g["tot"]=g.sum(axis=1); g=g.sort_values("tot")
    ax.barh(g.index,g.net_flows/1e6,color=BLUE,label="Net flows",height=0.6)
    ax.barh(g.index,g.market_change/1e6,left=g.net_flows/1e6,color=GRAY,label="Market change",height=0.6,edgecolor="white",linewidth=1.5)
    for i,(k,r) in enumerate(g.iterrows()): ax.text(r.tot/1e6+15,i,f"${r.tot/1e6:,.0f}M",va="center",color=INK,fontsize=9)
    ax.set_title(title,loc="left",color=INK); ax.set_xlabel("AUM change, $M"); ax.set_xlim(0,g.tot.max()/1e6*1.2)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    ax.grid(axis="x",color="#EEEEEE"); ax.set_axisbelow(True)
axes[1].legend(frameon=False,loc="lower right")
fig.suptitle("Option B - Stacked bars: UHNW and the Northeast carry most of the growth",x=0.01,ha="left",color=INK,fontsize=12)
fig.text(0.01,0.01,"Prototype from data/growth_extract.csv (2024 rows). Power BI: Stacked bar chart. Net flows are a sliver on every bar.",color=MUTED,fontsize=8)
fig.tight_layout(rect=(0,0.04,1,0.94)); fig.savefig("design/prototypes/option_b_stacked_bar.png",dpi=150); plt.close(fig)
# C 100% stacked
fig, ax = plt.subplots(figsize=(9,5))
rows=[("Firm",nf,mc)]
for dim in ["client_tier","region"]:
    g=y.groupby(dim)[["net_flows","market_change"]].sum()
    for k,r in g.iterrows(): rows.append((k,r.net_flows,r.market_change))
rows=rows[::-1]
for i,(k,f,m) in enumerate(rows):
    t=f+m; ax.barh(i,f/t*100,color=BLUE,height=0.6); ax.barh(i,m/t*100,left=f/t*100,color=GRAY,height=0.6,edgecolor="white",linewidth=1.5)
    ax.text(f/t*100+1,i,f"{f/t:.0%}",va="center",color="white" if f/t>0.1 else INK,fontsize=9,fontweight="bold")
ax.set_yticks(range(len(rows)),[r[0] for r in rows]); ax.set_xlim(0,100); ax.set_xlabel("% of 2024 AUM change")
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.bar(0,0,color=BLUE,label="Net flows"); ax.bar(0,0,color=GRAY,label="Market change"); ax.legend(frameon=False,loc="lower right",bbox_to_anchor=(1,1.0),ncol=2)
ax.set_title("Option C - 100% stacked: Retail is the only segment where new money is ~half",loc="left",color=INK,fontsize=12,pad=24)
fig.text(0.01,0.01,"Prototype from data/growth_extract.csv (2024 rows). Power BI: 100% stacked bar chart. Hides dollar size.",color=MUTED,fontsize=8)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig("design/prototypes/option_c_100pct_stacked.png",dpi=150); plt.close(fig)

# Wireframes
def wire(path,title,boxes):
    fig,ax=plt.subplots(figsize=(12,6.75)); ax.set_xlim(0,1920); ax.set_ylim(1080,0); ax.axis("off")
    ax.add_patch(Rectangle((0,0),1920,1080,fill=False,ec="#999"))
    for (x,yy,w,h,head,body,accent) in boxes:
        ax.add_patch(Rectangle((x,yy),w,h,fc="#F4F8FB" if accent else "#FAFAFA",ec=BLUE if accent else "#888",lw=1.2))
        ax.text(x+12,yy+28,head,fontsize=9.5,fontweight="bold",color=INK,va="top")
        ax.text(x+12,yy+62,body,fontsize=7.8,color=MUTED,va="top",wrap=True)
    ax.set_title(title,loc="left",fontsize=13,color=INK)
    fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)
wire("design/wireframe_page1.png","Wireframe - Page 1: Growth Drivers (1920x1080)",[
 (20,15,1880,60,"Dynamic insight title  [Page 1 Title]  - answers: what drove growth this year?","",False),
 (20,85,700,90,"Slicer: dim_date[year] (tiles, 2024)","Filters every visual",False),
 (760,85,400,90,"Slicer: dim_advisor[region] (dropdown)","",False),
 (20,190,455,150,"KPI: Ending AUM + AUM YoY %","How big are we and how fast did we grow?",True),
 (495,190,455,150,"KPI: Net Flows","How much new money came in? [Flow Color]",True),
 (970,190,455,150,"KPI: Market Change","How much came from markets? [Market Color]",True),
 (1445,190,455,150,"KPI: Organic Growth Rate","Net flows / last year's AUM",True),
 (20,360,930,600,"Flows vs. market split (firm)  [Split Title]","Net Flows + Market Change, 2024\nQ: markets or new money?",False),
 (20,970,930,90,"Caveat text box","Market Change = AUM change not explained by net flows (includes fees, dividends)",False),
 (970,360,930,340,"Split by client tier  [Tier Title]","Net Flows + Market Change by dim_client[client_tier]\nQ: which segment drove it?  Right-click -> drill through",False),
 (970,715,930,345,"Split by region  [Region Title]","Net Flows + Market Change by dim_advisor[region]\nQ: which region drove it?",False)])
wire("design/wireframe_page2.png","Wireframe - Page 2: Segment Detail (drill-through on client tier, Keep all filters ON)",[
 (20,15,90,60,"Back","",False),
 (130,15,1770,60,"Dynamic subtitle [Seg Subtitle]  e.g. 'Segment detail: UHNW clients | 2024'","",False),
 (20,100,360,150,"Ending AUM","",True),(400,100,360,150,"Ending Clients","",True),(780,100,360,150,"Avg AUM per Client","",True),
 (1160,100,360,150,"Fee Yield (bps)","",True),(1540,100,360,150,"AUM-Wtd Alpha + Signal","",True),
 (20,270,930,790,"Line: Ending AUM by month (selected year)","Q: how did this segment's AUM move during the year?",False),
 (970,270,930,790,"Table: Top 10 clients by Ending AUM","Client Name, Ending AUM (data bars), AUM YoY %, AUM-Weighted Alpha (diverging color)\nQ: who are the biggest clients, and how concentrated is the segment?",False)])
