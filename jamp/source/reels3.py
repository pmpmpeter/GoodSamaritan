"""Batch 2: 20 new promo reels (5 per business), each on a topic not used by any earlier video.
Reuses the styles in reels2.py.
python3 reels3.py OUTDIR MUSICDIR [--frames|--durations] [ids...]"""
import sys, os, json
from PIL import Image
import reels2 as R

FQ = {"GS": "Know someone with a home in India?", "RE": "Know someone looking for a plot?",
      "AS": "Know a business owner who needs this?", "IT": "Know an office that needs this?"}
GS = dict(word="HOME", area="NRI homes · Bangalore, Karnataka & Tamil Nadu", brand="Good Samaritan FMS")
RE = dict(R.RE, brand="JAMP Real Estate")
AS = dict(R.AS, brand="JAMP Associates")
IT = dict(R.IT, brand="JAMP Technologies")
W = "#FFFFFF"

REELS = [
 # ---------------- Good Samaritan FMS (NRI home care) ----------------
 dict(GS, id="GS01_Property_Tax", style="ledger",
      pal=dict(bg="#FBF6EC", ink="#1F2D3D", acc="#1E6B52", acc_ink=W),
      hook_lines=["Is this year's property tax paid?"], kicker="Late payment only costs more.",
      title="Every year, we handle", pts=["Tax worked out and paid", "Receipts sent to you", "Records kept for resale"],
      offer=("TAX PAID", "Your property tax, paid on time", "Clear fees, quoted upfront."),
      cap="Is your property tax in India paid this year?"),
 dict(GS, id="GS02_Late_Rent", style="chat",
      pal=dict(bg="#EEF3FA", ink="#13233A", acc="#2F5D9F", acc_ink=W, card=W, card_ink="#13233A"),
      ask="My tenant's rent is late again, and I'm thousands of km away.", reply="We follow up, so you don't have to:",
      pts=["Rent reminders and follow-up", "Monthly rent statement", "Tenant issues handled locally", "Renewals and notices on time"],
      title="", offer=("TENANT MANAGEMENT", "Rent followed up, every month", "Clear fees, quoted upfront."),
      cap="Rent late again? We follow up, so you don't have to."),
 dict(GS, id="GS03_Termites", style="split",
      pal=dict(bg="#F6F2EA", ink="#2A2016", acc="#8A5A2B", acc_ink="#FFF6EA"),
      kicker="NRI homeowners, this one matters.", hook_lines=["Termites", "work", "quietly."],
      title="Before the damage spreads", pts=["Regular home inspection", "Pest treatment arranged", "Doors and woodwork repaired"],
      offer=("BOOK A HOME CHECK", "We inspect, treat and repair", "Clear fees, quoted upfront."),
      cap="Termites work quietly. We catch them early."),
 dict(GS, id="GS04_Renovation", style="blueprint",
      pal=dict(bg="#1F3B2D", ink=W, acc="#F4C95D", acc_ink="#1F3B2D", mut="#2E5442", card=W, card_ink="#1F3B2D"),
      hook_lines=["Renovating", "from abroad?", "We're on site."],
      title="We manage the work", pts=["Quotes from trusted workers", "Work checked at every stage", "Photo updates to you", "Pay only as work is done"],
      offer=("RENOVATION SUPPORT", "Kitchen, bathroom and full-home work", "Clear fees, quoted upfront."),
      cap="Renovating your home in India from abroad? We're on site."),
 dict(GS, id="GS05_Paperwork", style="editorial",
      pal=dict(bg="#F4F1F8", ink="#251B36", acc="#5B3B8C", acc_ink=W),
      kicker="For NRIs with property in India", hook_lines=["Papers to sign", "in India?", "Don't fly back."],
      title="Legal support, from here", pts=["Agreements drafted and checked", "Power of attorney guidance", "Registration support"],
      offer=("LEGAL SUPPORT", "Property paperwork handled while you're abroad", "Clear fees, quoted upfront."),
      cap="Papers to sign in India? Don't fly back."),
 # ---------------- JAMP Real Estate (Hoskote) ----------------
 dict(RE, id="RE06_Plot_Loan", style="cards",
      pal=dict(g1="#1D4E89", g2="#8DB8E8", ink="#0F2A4A", acc="#1D4E89", acc_ink=W, bg="#EAF1FA", card=W),
      kicker="BUYING WITH A LOAN?", hook_lines=["Planning to buy a plot on a loan?"],
      title="We make it bank-ready", pts=["Clear title documents", "Help with loan paperwork", "Plots in Hoskote that fit"],
      offer=("PLOT + LOAN HELP", "Find the plot, get the papers bank-ready", "Clear fees, quoted upfront."),
      cap="Planning to buy a plot in Hoskote on a loan?"),
 dict(RE, id="RE07_Site_Checklist", style="ticker",
      pal=dict(bg="#F3F7EC", ink="#22311A", acc="#5E8C31", acc_ink=W),
      ticker="SITE VISIT", ticker2="HOSKOTE PLOTS AND VILLAS", hook_lines=["4 things", "to check", "on a site visit"],
      title="Look beyond the brochure", pts=["Road width and access", "Water and power lines", "Drainage, level ground", "Boundary stones"],
      offer=("BOOK A SITE VISIT", "We walk the site with you in Hoskote", "Clear fees, quoted upfront."),
      cap="4 things to check on a site visit."),
 dict(RE, id="RE08_Buy_From_Abroad", style="words", wfont="anton",
      pal=dict(bg="#14212B", ink=W, acc="#F97316", acc_ink="#14212B", flash_ink=W),
      flash=["#0E7490", "#14212B", "#B45309"],
      hook_lines=["Buying in Hoskote from abroad?"],
      title="WE ARE YOUR EYES ON THE GROUND", pts=["Video site visits", "Documents verified", "Registration support"],
      offer=("BUY FROM ABROAD", "Video site visits and verified documents", "Clear fees, quoted upfront."),
      cap="Buying a plot in Hoskote from abroad?"),
 dict(RE, id="RE09_First_Plot", style="timeline",
      pal=dict(bg="#FFF8F0", ink="#3B1F0E", acc="#D9480F", acc_ink=W, mut="#FBD9C3"),
      hook_lines=["Your first plot?", "Start", "here."],
      title="4 simple steps", pts=["Share your budget", "Shortlist and site visits", "Documents verified", "Registration done"],
      offer=("FIRST-TIME BUYERS", "We guide you from budget to registration", "Clear fees, quoted upfront."),
      cap="Buying your first plot? Start here."),
 dict(RE, id="RE10_Villas", style="editorial",
      pal=dict(bg="#F2F6F3", ink="#17302A", acc="#2D6A4F", acc_ink=W),
      kicker="For families in East Bangalore", hook_lines=["A villa", "with room", "to grow."],
      title="Why a Hoskote villa", pts=["Space for the whole family", "Gated communities", "Easy drive to Whitefield"],
      offer=("SEE VILLAS", "Villas in Hoskote, documents verified", "Clear fees, quoted upfront."),
      cap="A villa with room to grow, in Hoskote."),
 # ---- NRI focus: buy and sell in Hoskote from abroad ----
 dict(RE, id="RE11_NRI_Sell_Land", style="chat", follow_q="Know an NRI with land in Hoskote?",
      pal=dict(bg="#FDF6EC", ink="#3A2410", acc="#B45309", acc_ink=W, card=W, card_ink="#3A2410"),
      ask="I live in Dubai and own land in Hoskote. Can I sell without flying back?", reply="Yes. Here's how we do it:",
      pts=["Valuation at the right price", "Genuine buyers, verified", "Documents and POA handled", "Money straight to your account"],
      title="", offer=("SELL FROM ABROAD", "Sell your Hoskote land without flying back", "Clear fees, quoted upfront."),
      cap="Own land in Hoskote but live abroad? Sell without flying back."),
 dict(RE, id="RE12_Why_NRIs_Hoskote", style="ticker", follow_q="Share with an NRI friend",
      pal=dict(bg="#EEF6FF", ink="#0B2545", acc="#E85D04", acc_ink=W),
      ticker="NRIs · HOSKOTE", ticker2="BUY · SELL · FROM ANYWHERE", hook_lines=["Why NRIs", "are looking at", "Hoskote"],
      title="East Bangalore is growing", pts=["Short drive to Whitefield", "Highway link to the airport", "Plots, villas and land"],
      offer=("NRI DESK", "Buy or sell in Hoskote from anywhere", "Clear fees, quoted upfront."),
      cap="Why NRIs are looking at Hoskote."),
 dict(RE, id="RE13_NRI_Four_Steps", style="timeline", tl_font="mont", follow_q="Know an NRI planning to buy?",
      pal=dict(bg="#0F2027", ink="#F1F7F9", acc="#F9C74F", acc_ink="#0F2027", mut="#1F3A44"),
      hook_lines=["Abroad?", "Buy in Hoskote", "in 4 steps."],
      title="From your sofa abroad", pts=["Video call: your budget", "Live video site visit", "Documents verified, shared", "Registration with POA"],
      offer=("NRI BUYERS", "Buy a Hoskote plot without flying in", "Clear fees, quoted upfront."),
      cap="Living abroad? Buy in Hoskote in 4 steps."),
 # ---------------- JAMP Associates (accounts, GST, audit) ----------------
 dict(AS, id="AS06_Year_End", style="split",
      pal=dict(bg="#F1F5F9", ink="#0F172A", acc="#0F766E", acc_ink=W),
      kicker="Business owners near Mahadevapura", hook_lines=["March 31", "is closer", "than you think."],
      title="Start now, not in March", pts=["Books brought up to date", "Pending GST and TDS sorted", "Tax planned before year-end"],
      offer=("YEAR-END CHECK", "Books, GST and TDS reviewed before March", "Fixed fee, quoted upfront."),
      cap="March 31 is closer than you think."),
 dict(AS, id="AS07_TDS", style="timeline", tl_font="mont",
      pal=dict(bg="#1E1B2E", ink="#F5F3FF", acc="#A78BFA", acc_ink="#1E1B2E", mut="#2E2A47"),
      hook_lines=["TDS deducted?", "Returns due", "every quarter."],
      title="Every quarter, we", pts=["Work out TDS on payments", "Pay it on time", "File the quarterly return", "Issue TDS certificates"],
      offer=("TDS COMPLIANCE", "Quarterly TDS returns filed on time", "Clear fees, quoted upfront."),
      cap="TDS deducted? Returns are due every quarter."),
 dict(AS, id="AS08_PF_ESI", style="cards",
      pal=dict(g1="#9A3412", g2="#FDBA74", ink="#431407", acc="#9A3412", acc_ink=W, bg="#FFF4EC", card=W),
      kicker="GROWING TEAM?", hook_lines=["Hiring staff? Get PF and ESI right"],
      title="We handle it", pts=["PF and ESI registration", "Monthly payments and returns", "Payslips that match"],
      offer=("PAYROLL COMPLIANCE", "PF, ESI and payroll handled monthly", "One clear monthly fee."),
      cap="Hiring staff? Get PF and ESI right."),
 dict(AS, id="AS09_E_Way_Bill", style="words", wfont="archivo",
      pal=dict(bg="#0B2E1F", ink=W, acc="#FDE68A", acc_ink="#0B2E1F", flash_ink=W),
      flash=["#15803D", "#0B2E1F", "#1E3A8A"],
      hook_lines=["Moving goods? Don't skip the e-way bill"],
      title="WE KEEP YOU COMPLIANT", pts=["E-way bills done right", "E-invoices that match returns", "GST filed on time"],
      offer=("GST FOR TRADERS", "E-way bills, e-invoices and returns handled", "Clear fees, quoted upfront."),
      cap="Moving goods? Don't skip the e-way bill."),
 dict(AS, id="AS10_Professionals", style="chat",
      pal=dict(bg="#F0F7F4", ink="#12312A", acc="#0F766E", acc_ink=W, card=W, card_ink="#12312A"),
      ask="I run my own clinic. Who should handle my taxes?", reply="We do it all year round:",
      pts=["Income and expenses recorded", "Advance tax worked out", "Return filed on time", "Notices answered"],
      title="", offer=("TAX FOR PROFESSIONALS", "Doctors, consultants and freelancers", "Clear fees, quoted upfront."),
      cap="Doctor, consultant or freelancer? We handle your taxes."),
 # ---------------- JAMP Technologies (IT, CCTV, networking) ----------------
 dict(IT, id="IT06_WiFi", style="blueprint",
      pal=dict(bg="#132F4C", ink=W, acc="#5EEAD4", acc_ink="#132F4C", mut="#1E4470", card=W, card_ink="#132F4C"),
      hook_lines=["Weak Wi-Fi", "in the back room?", "We fix that."],
      title="Wi-Fi that reaches", pts=["Signal checked room by room", "Mesh or access points fitted", "Fast, secure network"],
      offer=("WI-FI SETUP", "Strong Wi-Fi in every room", "Quote after a site check."),
      cap="Weak Wi-Fi in the back room? We fix that."),
 dict(IT, id="IT07_Printer", style="ticker",
      pal=dict(bg="#FFF7ED", ink="#1C1917", acc="#DC2626", acc_ink=W),
      ticker="PRINTERS", ticker2="SERVICE · TONER · REPAIR", hook_lines=["Printer", "down", "again?"],
      title="We keep it running", pts=["Repair and service", "Toner and cartridges", "One monthly plan"],
      offer=("PRINTER CARE", "Service, toner and repairs on one plan", "Clear quote, no surprises."),
      cap="Printer down again? We keep it running."),
 dict(IT, id="IT08_New_Laptop", style="cards",
      pal=dict(g1="#334155", g2="#94A3B8", ink="#0F172A", acc="#2563EB", acc_ink=W, bg="#EEF2F7", card=W),
      kicker="JUST BOUGHT A LAPTOP?", hook_lines=["New laptop? Set it up right from day one"],
      title="We set it up", pts=["Old files moved across", "Software and updates installed", "Antivirus and backup on"],
      offer=("LAPTOP SETUP", "Data moved, software installed, protected", "Honest quote before any work."),
      cap="New laptop? Set it up right from day one."),
 dict(IT, id="IT09_AMC", style="timeline",
      pal=dict(bg="#ECFEFF", ink="#083344", acc="#0E7490", acc_ink=W, mut="#A5F3FC"),
      hook_lines=["One contract.", "All your IT.", "All year."],
      title="Annual maintenance", pts=["Regular check-up visits", "Priority repairs", "Laptops, printers, CCTV, network"],
      offer=("IT AMC FOR OFFICES", "Yearly care for all your IT", "One clear yearly fee."),
      cap="One contract. All your IT. All year."),
 dict(IT, id="IT10_Fake_Email", style="terminal",
      pal=dict(bg="#0D0A14", ink="#EDE9FE", acc="#F472B6", acc_ink="#1F0A17", mut="#221A33", mut2="#C4B5FD"),
      hook_lines=["That 'urgent'", "payment email?", "Stop. Check."],
      title="", pts=["Email filtering set up", "Staff shown what to spot", "2-step login on accounts"],
      offer=("EMAIL SECURITY", "Stop fake emails before they cost you", "Fixed fee, quoted upfront."),
      cap="That 'urgent' payment email? Stop. Check."),
]
for r in REELS:
    r["pal"].setdefault("card", W)
    r.setdefault("follow_q", FQ[r["id"][:2]])

# the blueprint card is too narrow for the long service-area line in its mono font
_build = R.build
def build(r):
    st = R.STYLES[r["style"]](r)
    if r["style"] == "blueprint": st.cta_variant = "left"
    st.segs = st.timeline(); return st
R.build = build

PREFIX = {"GS": "GoodSamaritan", "RE": "JAMP", "AS": "JAMP", "IT": "JAMP"}
def fname(r): return f"{PREFIX[r['id'][:2]]}_{r['id']}.mp4"

if __name__ == "__main__":
    outdir, musicdir = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    os.makedirs(outdir, exist_ok=True)
    if args and args[0] == "--durations":
        print(" ".join(f"{r['id'][:4]}={R.build(r).D:.1f}" for r in REELS)); sys.exit()
    if args and args[0] == "--frames":
        ids = args[1:]
        for r in REELS:
            if ids and r["id"] not in ids: continue
            st = R.build(r); ts = [3.5] + [b - 1.2 for _, a, b in st.segs[1:-1]] + [st.D - 0.8]
            ims = [st.frame(t).resize((270, 480)) for t in ts]
            o = Image.new("RGB", (270 * len(ims), 480))
            for i, im in enumerate(ims): o.paste(im, (i * 270, 0))
            o.save(f"{outdir}/{r['id']}.jpg", quality=85)
        sys.exit()
    for r in REELS:
        if args and r["id"] not in args: continue
        R.render(r, os.path.join(outdir, fname(r)), os.path.join(musicdir, r["id"][:4] + ".wav"))
        print("done", r["id"], flush=True)
