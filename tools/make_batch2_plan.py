"""Writes batch2/posting_plan.json: captions, titles and a proposed posting order for the batch 2 reels."""
import json, sys, datetime
sys.path.insert(0, "jamp/source")
import reels3

ORDER = ["RE13", "IT06", "RE11", "AS06", "GS04", "RE12", "IT07", "RE08", "AS07", "GS02", "RE09", "IT08",
         "RE06", "AS08", "GS05", "RE07", "IT09", "RE10", "AS09", "GS01", "IT10", "GS03", "AS10"]
START = datetime.date(2026, 12, 17)
PH = "+91 99010 00416"
BIZ = {
 "GS": dict(business="Good Samaritan FMS", word="HOME",
   blurb="Good Samaritan Facilities Management Services looks after your home in India while you live abroad: civil works, maintenance, tenanting, buy & sell, legal support and accounting.",
   area="NRI homes in Bangalore, Karnataka & Tamil Nadu.",
   yt_tags=["#NRI", "#NRIProperty", "#NRIPropertyManagement", "#BangaloreProperty", "#Shorts"],
   ig_tags=["#NRI", "#NRIProperty", "#NRIPropertyManagement", "#NRILife", "#BangaloreProperty", "#NRIinUSA", "#NRIinUAE", "#NRIinUK", "#Bengaluru"],
   tags=["NRI", "NRI property management", "Bangalore property", "NRI home care", "Good Samaritan Facilities Management Services"],
   first="Tag a friend abroad who owns a home in India 👇", suffix="NRI Property Bangalore"),
 "RE": dict(business="JAMP Real Estate", word="PLOT",
   blurb="JAMP Real Estate helps you buy and sell plots, villas and land in Hoskote, with every document verified.",
   area="Properties in Hoskote.",
   yt_tags=["#Hoskote", "#HoskoteProperty", "#BangaloreRealEstate", "#PlotsInBangalore", "#EastBangalore", "#Shorts"],
   ig_tags=["#Hoskote", "#HoskoteProperty", "#HoskotePlots", "#EastBangalore", "#BangaloreRealEstate", "#PlotsForSale", "#BangaloreHomes", "#Bengaluru"],
   tags=["Hoskote", "Hoskote plots", "Hoskote property", "Bangalore real estate", "JAMP Real Estate"],
   first="Tag a friend who's planning to buy a plot in Hoskote 👇", suffix="JAMP Real Estate"),
 "AS": dict(business="JAMP Associates", word="GST",
   blurb="JAMP Associates: bookkeeping, audit, GST and statutory compliance for businesses and professionals.",
   area="Serving Mahadevapura and 10 km around: Whitefield, KR Puram, Hoodi, Marathahalli, Brookefield.",
   yt_tags=["#GST", "#GSTIndia", "#Bookkeeping", "#TaxAudit", "#Mahadevapura", "#Whitefield", "#Shorts"],
   ig_tags=["#GST", "#GSTIndia", "#Bookkeeping", "#SmallBusinessIndia", "#Mahadevapura", "#Whitefield", "#KRPuram", "#Marathahalli", "#BangaloreBusiness", "#Bengaluru"],
   tags=["GST", "GST consultant Mahadevapura", "bookkeeping Whitefield", "tax audit", "JAMP Associates"],
   first="Tag a business owner who needs this 👇", suffix="JAMP Associates"),
 "IT": dict(business="JAMP Technologies", word="IT",
   blurb="JAMP Technologies: laptop and desktop service, CCTV, networking, printers and IT security for homes, shops and offices.",
   area="Serving Mahadevapura and 10 km around: Whitefield, KR Puram, Hoodi, Marathahalli, Brookefield.",
   yt_tags=["#ITSupport", "#CCTV", "#LaptopRepair", "#Whitefield", "#Mahadevapura", "#Bangalore", "#Shorts"],
   ig_tags=["#ITSupport", "#CCTV", "#LaptopRepair", "#OfficeIT", "#Whitefield", "#Mahadevapura", "#KRPuram", "#Hoodi", "#BangaloreBusiness", "#Bengaluru"],
   tags=["IT support Mahadevapura", "CCTV installation Whitefield", "laptop repair", "IT security", "JAMP Technologies"],
   first="Tag a shop or office owner who needs this 👇", suffix="JAMP Technologies"),
}
NRI_RE = {"RE08", "RE11", "RE12", "RE13"}  # Hoskote reels aimed at NRIs
NRI_TAGS = ["#NRI", "#NRIInvestment", "#NRIProperty"]

KEEP = {"NRI", "NRIS", "TDS", "GST", "PF", "ESI", "IT", "AMC"}
def label(lab):
    out = []
    for i, w in enumerate(lab.replace("WI-FI", "Wi-Fi").split()):
        if w.upper() in KEEP: out.append(w.upper())
        elif w == "Wi-Fi" or w == "+": out.append(w)
        else: out.append(w.capitalize() if i == 0 else w.lower())
    return " ".join(out)

by = {r["id"][:4]: r for r in reels3.REELS}
assert sorted(ORDER) == sorted(by), "every reel must be scheduled exactly once"
plan = []
for n, k in enumerate(ORDER, 1):
    r = by[k]; b = BIZ[k[:2]]; nri = k in NRI_RE
    lab, txt, sub = r["offer"]
    offer = f"{label(lab)}: {txt}. {sub}"
    body = [r["cap"], "", b["blurb"], "", offer, "",
            f"📩 Comment {b['word']} below and we'll call you back, or Call / WhatsApp {PH}.", b["area"]]
    yt = list(b["yt_tags"]); ig = list(b["ig_tags"])
    if nri: yt = NRI_TAGS + yt; ig = NRI_TAGS + ig[:7]
    first = "Tag a friend abroad who owns land or wants to buy in Hoskote 👇" if nri else b["first"]
    tags = b["tags"] + (["NRI property Hoskote", "NRI investment Bangalore"] if nri else [])
    head = r["cap"].rstrip(".")
    title = f"{head} | {b['suffix']} #Shorts"
    if len(title) > 100: title = head[:100 - len(b['suffix']) - 13].rstrip() + f" | {b['suffix']} #Shorts"
    d = START + datetime.timedelta(days=n - 1)
    plan.append(dict(n=n, id=k, proposed_date=d.isoformat(), business=b["business"], nri_focus=nri or k.startswith("GS"),
        file=f"batch2/{reels3.fname(r)}",
        video_url=f"https://raw.githubusercontent.com/pmpmpeter/goodsamaritan/jamp-reels/batch2/{reels3.fname(r)}",
        title=title,
        description="\n".join(body + ["", "🔔 Subscribe, 👍 Like, 💬 Comment and ↗️ Share with someone who needs this.", "", " ".join(yt)]),
        tags=tags,
        ig_caption="\n".join(body + ["", "❤️ Follow for more, like and share with someone who needs this.", "", " ".join(ig)]),
        ig_first_comment=first, posted=None))
json.dump(plan, open("batch2/posting_plan.json", "w"), indent=1, ensure_ascii=False)
print(len(plan), "entries;", plan[0]["proposed_date"], "to", plan[-1]["proposed_date"])
