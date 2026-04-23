"""
seed_demo_data.py  —  NexaSync PLM
Aquarelle India Pvt. Ltd. — Real operational context
Run AFTER starting the app once:
    python -m uvicorn main:app --reload   (start app first)
    python seed_demo_data.py              (then seed in second terminal)
"""
import sqlite3, hashlib, os
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plm_data.db")

def hp(p): return hashlib.sha256(p.encode()).hexdigest()
def future(n): return (date.today() + timedelta(days=n)).isoformat()
def past(n):   return (date.today() - timedelta(days=abs(n))).isoformat()
def today():   return date.today().isoformat()

def get_conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c

def reset_and_seed():
    db = get_conn()
    c = db.cursor()

    # Clear all tables
    for t in ["sample_movements","qa_checks","dispatches","wash_reports",
              "indents","samples","styles","merchants","brands","users"]:
        c.execute(f"DELETE FROM {t}")
    db.commit()

    # ── USERS ──
    users = [
        ("admin",     hp("admin123"), "Roshni Anand",       "Admin",        "roshni@aquarelleindia.com"),
        ("merch1",    hp("pass123"),  "Prasad Nair",         "Merchandiser", "prasad@aquarelleindia.com"),
        ("merch2",    hp("pass123"),  "Deepthi Menon",       "Merchandiser", "deepthi@aquarelleindia.com"),
        ("merch3",    hp("pass123"),  "Shruthi Krishnan",    "Merchandiser", "shruthi@aquarelleindia.com"),
        ("sampling1", hp("pass123"),  "Madhunayak B",        "Sampling",     "madhu@aquarelleindia.com"),
        ("qa1",       hp("pass123"),  "Ganesh Rajan",        "QA",           "ganesh@aquarelleindia.com"),
        ("designer1", hp("pass123"),  "Nimmy Thomas",        "Designer",     "nimmy@aquarelleindia.com"),
    ]
    c.executemany("INSERT INTO users(username,password,full_name,role,email) VALUES(?,?,?,?,?)", users)

    # ── BRANDS ──
    brands = [
        ("LEV","Levi's",                    "USA",       "Levi's Sourcing",   "sourcing@levi.com",     "Denim woven shirts AW26 SS26"),
        ("DOC","Dockers",                   "USA",       "Dockers Sourcing",  "sourcing@dockers.com",  "Levi Strauss subsidiary"),
        ("SUP","Superdry",                  "UK",        "Superdry PD",       "pd@superdry.com",       "Long-term buyer reduced stages for repeats"),
        ("JOU","Joules",                    "UK",        "Joules Sourcing",   "sourcing@joules.com",   "Casual lifestyle SS26"),
        ("UCB","United Colours of Benetton","Italy",     "UCB Sampling",      "samples@benetton.com",  "L-size SMS as pre-production tiered sealer"),
        ("MUJ","Muji",                      "Japan",     "Muji PD",           "pd@muji.com",           "Final sample and sealer AW26"),
        ("LAM","La Martina",                "Argentina", "La Martina QA",     "qa@lamartina.com",      "Premium buyer PP plus GPT combined"),
        ("DRS","Dressman",                  "Norway",    "Dressman Sourcing", "sourcing@dressman.com", "Menswear SS26"),
    ]
    c.executemany("INSERT INTO brands(code,name,country,contact,email,notes) VALUES(?,?,?,?,?,?)", brands)

    # ── MERCHANTS ──
    merchants = [
        ("MCH001","Prasad / Asha",    "prasad@aquarelleindia.com",  "+91-9876541001","Woven Muji UCB"),
        ("MCH002","Deepthi Menon",    "deepthi@aquarelleindia.com", "+91-9876541002","Woven Levis Dockers"),
        ("MCH003","Shruthi Krishnan", "shruthi@aquarelleindia.com", "+91-9876541003","Woven Levis"),
        ("MCH004","Nimmy Thomas",     "nimmy@aquarelleindia.com",   "+91-9876541004","Woven UCB La Martina"),
        ("MCH005","Asha Nair",        "asha@aquarelleindia.com",    "+91-9876541005","Woven Superdry Joules"),
    ]
    c.executemany("INSERT INTO merchants(code,name,email,phone,department) VALUES(?,?,?,?,?)", merchants)
    db.commit()

    brand_ids = {r["code"]: r["id"] for r in db.execute("SELECT code,id FROM brands")}
    merch_ids = {r["code"]: r["id"] for r in db.execute("SELECT code,id FROM merchants")}
    user_ids  = {r["username"]: r["id"] for r in db.execute("SELECT username,id FROM users")}

    # ── STYLES ──
    # status: Design Intent / Sampling / QA / Approved / Dispatched / Cancelled
    styles_data = [
        # style_code, style_name, brand, merch, season, category, fabric, composition, color, fob, target, status
        ("AC23BA6A",  "Oxford BD Shirt White",        "MUJ","MCH001","AW26","Shirts","Oxford","100% Cotton","White",        8.5, future(7),   "Sampling"),
        ("AC23BA6B",  "Oxford BD Shirt Smoky Green",  "MUJ","MCH001","AW26","Shirts","Oxford","100% Cotton","Smoky Green",  8.5, future(7),   "Sampling"),
        ("AC23DA6A",  "Oxford BD Shirt Style 2",      "MUJ","MCH001","AW26","Shirts","Oxford","100% Cotton","White",        8.5, future(10),  "QA"),
        ("LSA260001", "LS Slim Oxford Shirt",         "LEV","MCH002","AW26","Shirts","Oxford","100% Cotton","White",       12.5, future(14),  "Sampling"),
        ("LSA260002", "LS Poplin Check Shirt",        "LEV","MCH003","AW26","Shirts","Poplin","100% Cotton","Blue Check",  11.0, future(20),  "Sampling"),
        ("LSA260003", "LS Denim Overshirt",           "LEV","MCH002","AW26","Jackets","Denim","100% Cotton","Indigo",      18.0, future(25),  "QA"),
        ("DOC260001", "Dockers Chino Shirt",          "DOC","MCH002","AW26","Shirts","Poplin","98% Cotton 2% Elastane","Khaki",14.0,future(18),"Sampling"),
        ("SUP260001", "Superdry Linen Shirt",         "SUP","MCH005","SS26","Shirts","Linen","55% Linen 45% Cotton","Ecru",10.0, future(5),  "QA"),
        ("SUP260002", "Superdry Check Flannel",       "SUP","MCH005","AW26","Shirts","Flannel","100% Cotton","Red Check",  11.5, future(30), "Design Intent"),
        ("JOU260001", "Joules Seersucker Shirt",      "JOU","MCH005","SS26","Shirts","Seersucker","100% Cotton","Navy Stripe",9.5,future(12),"Sampling"),
        ("UCB260001", "UCB Oxford Proto",             "UCB","MCH004","AW26","Shirts","Oxford","100% Cotton","Cobalt Blue", 13.0, future(8),  "Sampling"),
        ("UCB260002", "UCB Linen SMS",                "UCB","MCH004","SS26","Shirts","Linen","100% Linen","White",         12.0, future(22), "Design Intent"),
        ("LAM260001", "La Martina Polo PP",           "LAM","MCH004","SS26","Polo","Pique","100% Cotton","Navy",           22.0, future(3),  "QA"),
        ("DRS260001", "Dressman Oxford Casual",       "DRS","MCH001","SS26","Shirts","Oxford","100% Cotton","Light Blue",   9.0, future(35), "Design Intent"),
        # Dispatched styles
        ("LSA260004", "LS Chambray Work Shirt",       "LEV","MCH003","SS26","Shirts","Chambray","100% Cotton","Light Blue",11.0, past(3),   "Dispatched"),
        ("DOC260002", "Dockers Poplin Solid White",   "DOC","MCH002","SS26","Shirts","Poplin","100% Cotton","White",       12.0, past(8),   "Dispatched"),
        ("MUJ260010", "Muji Linen Overshirt",         "MUJ","MCH001","SS26","Shirts","Linen","100% Linen","Off White",    14.0, past(12),  "Dispatched"),
        ("LEV260010", "LS Twill Casual Shirt",        "LEV","MCH002","SS26","Shirts","Twill","100% Cotton","Navy",         13.0, past(6),   "Dispatched"),
    ]

    inserted_styles = {}
    for row in styles_data:
        sc,sn,bc,mc,season,cat,fab,comp,col,fob,tgt,status = row
        c.execute("""INSERT INTO styles(style_code,style_name,brand_id,merchant_id,season,
                     garment_category,fabric,fabric_composition,color,target_fob,
                     target_dispatch,status,created_by) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (sc,sn,brand_ids[bc],merch_ids[mc],season,cat,fab,comp,col,fob,tgt,status,user_ids["admin"]))
        inserted_styles[sc] = c.lastrowid
    db.commit()

    # ── SAMPLES ──
    samples_raw = [
        # sample_id, style_code, type, size, status, dept, due, remarks
        # Active samples
        ("AC23BA6A-S001",  "AC23BA6A",  "Proto",   "M",  "Approved",    "QA",       past(15), "Proto approved proceed to fit"),
        ("AC23BA6B-S001",  "AC23BA6B",  "Proto",   "M",  "Approved",    "QA",       past(12), "Proto approved"),
        ("AC23DA6A-S001",  "AC23DA6A",  "Proto",   "M",  "Approved",    "QA",       past(10), "OK proceed"),
        ("AC23DA6A-S002",  "AC23DA6A",  "Fit",     "M",  "Approved",    "QA",       past(3),  "Fit approved"),
        ("LSA260001-S001", "LSA260001", "Proto",   "M",  "Approved",    "QA",       past(20), "Proto passed"),
        ("LSA260001-S002", "LSA260001", "Fit",     "M",  "In Progress", "Sampling", past(2),  "Fit in sewing"),
        ("LSA260002-S001", "LSA260002", "Proto",   "M",  "In Progress", "Sampling", past(3),  "Proto in cutting"),
        ("LSA260003-S001", "LSA260003", "Proto",   "M",  "Approved",    "QA",       past(18), "Denim wash ok"),
        ("LSA260003-S002", "LSA260003", "Fit",     "M",  "Approved",    "QA",       past(8),  "Fit ok"),
        ("LSA260003-S003", "LSA260003", "PP",      "M",  "In Progress", "Sampling", past(1),  "PP in finishing"),
        ("DOC260001-S001", "DOC260001", "Proto",   "M",  "Approved",    "QA",       past(14), "Proto ok"),
        ("SUP260001-S001", "SUP260001", "Fit",     "M",  "Approved",    "QA",       past(6),  "Fit approved repeat style"),
        ("SUP260001-S002", "SUP260001", "PP",      "M",  "In Progress", "Sampling", future(4),"PP in cutting"),
        ("JOU260001-S001", "JOU260001", "Proto",   "M",  "In Progress", "Sampling", past(1),  "Proto in pattern"),
        ("UCB260001-S001", "UCB260001", "Proto",   "M",  "Approved",    "QA",       past(10), "Yellow sealer approved"),
        ("UCB260001-S002", "UCB260001", "Salesman","XL", "In Progress", "Sampling", future(6),"Red sealer in cutting"),
        ("LAM260001-S001", "LAM260001", "PP",      "M",  "In Progress", "Sampling", past(2),  "PP plus GPT in finishing"),
        # Dispatched samples
        ("LSA260004-S001", "LSA260004", "Proto",   "M",  "Dispatched",  "Dispatch", past(18), "Proto approved"),
        ("LSA260004-S002", "LSA260004", "Salesman","M",  "Dispatched",  "Dispatch", past(3),  "Dispatched to Levi's"),
        ("DOC260002-S001", "DOC260002", "Proto",   "M",  "Dispatched",  "Dispatch", past(20), "Approved"),
        ("DOC260002-S002", "DOC260002", "PP",      "M",  "Dispatched",  "Dispatch", past(8),  "PP dispatched"),
        ("MUJ260010-S001", "MUJ260010", "Proto",   "M",  "Dispatched",  "Dispatch", past(20), "Proto ok"),
        ("MUJ260010-S002", "MUJ260010", "Salesman","M",  "Dispatched",  "Dispatch", past(12), "SMS dispatched to Muji"),
        ("LEV260010-S001", "LEV260010", "Proto",   "M",  "Dispatched",  "Dispatch", past(15), "Proto approved"),
        ("LEV260010-S002", "LEV260010", "Salesman","M",  "Dispatched",  "Dispatch", past(6),  "SMS dispatched to Levis"),
    ]

    inserted_samples = {}
    for sid,sc,stype,size,status,dept,due,remarks in samples_raw:
        sid_fk = inserted_styles.get(sc)
        if not sid_fk: continue
        c.execute("""INSERT INTO samples(sample_id,style_id,sample_type,size,due_date,
                     current_dept,current_status,remarks,created_by) VALUES(?,?,?,?,?,?,?,?,?)""",
                  (sid,sid_fk,stype,size,due,dept,status,remarks,user_ids["merch1"]))
        inserted_samples[sid] = c.lastrowid
    db.commit()

    # ── INDENTS ──
    # Includes completed/dispatched indents for proper stats
    indent_data = [
        # indent_no, style_code, style_name, brand, merch, season, type, size, qty, color, wash, target, wip_stage, status, priority
        # Active - In Progress
        ("IND260001","AC23BA6A",  "Oxford BD Shirt",    "MUJ","MCH001","AW26","Final Sample","M",2,"White",       "BASIC",          future(7),  "U/F","In Progress","High"),
        ("IND260002","AC23BA6B",  "Oxford BD Shirt",    "MUJ","MCH001","AW26","Final Sample","M",2,"Smoky Green", "BASIC",          future(7),  "U/S","In Progress","High"),
        ("IND260003","AC23DA6A",  "Oxford BD Shirt",    "MUJ","MCH001","AW26","Final Sample","M",2,"White",       "BASIC",          future(10), "U/F","In Progress","Normal"),
        ("IND260004","AC23BA6A",  "Oxford BD Shirt",    "MUJ","MCH001","AW26","Salesman",    "L",2,"White",       "BASIC",          future(14), "U/P","Pending",    "Normal"),
        ("IND260005","LSA260001", "LS Slim Oxford",     "LEV","MCH002","AW26","Proto",       "M",1,"White",       "NON-WASH",       future(14), "U/C","In Progress","High"),
        ("IND260006","LSA260001", "LS Slim Oxford",     "LEV","MCH002","AW26","Fit",         "M",1,"White",       "NON-WASH",       future(20), "U/P","Pending",    "Normal"),
        ("IND260007","LSA260002", "LS Check Shirt",     "LEV","MCH003","AW26","Proto",       "M",1,"Blue Check",  "NON-WASH",       future(20), "U/P","In Progress","Normal"),
        ("IND260008","LSA260003", "LS Denim Overshirt", "LEV","MCH002","AW26","PP",          "M",2,"Indigo",      "DENIM -CRITICAL",future(25), "U/F","In Progress","High"),
        ("IND260009","LSA260003", "LS Denim Overshirt", "LEV","MCH002","AW26","Salesman",    "M",2,"Indigo",      "DENIM -CRITICAL",future(35), "U/P","Pending",    "Normal"),
        ("IND260010","DOC260001", "Dockers Chino Shirt","DOC","MCH002","AW26","Proto",       "M",1,"Khaki",       "NON-WASH",       future(18), "U/S","In Progress","Normal"),
        ("IND260011","DOC260001", "Dockers Chino Shirt","DOC","MCH002","AW26","Fit",         "M",1,"Khaki",       "NON-WASH",       future(25), "U/P","Pending",    "Normal"),
        ("IND260012","SUP260001", "Superdry Linen",     "SUP","MCH005","SS26","PP",          "M",2,"Ecru",        "BASIC",          future(5),  "U/C","In Progress","High"),
        ("IND260013","SUP260001", "Superdry Linen",     "SUP","MCH005","SS26","Salesman",    "M",2,"Ecru",        "BASIC",          future(12), "U/P","Pending",    "Normal"),
        ("IND260014","SUP260002", "Superdry Flannel",   "SUP","MCH005","AW26","Proto",       "M",1,"Red Check",   "NON-WASH",       future(30), "U/P","Pending",    "Low"),
        ("IND260015","JOU260001", "Joules Seersucker",  "JOU","MCH005","SS26","Proto",       "M",1,"Navy Stripe", "BASIC",          future(12), "U/P","In Progress","Normal"),
        ("IND260016","JOU260001", "Joules Seersucker",  "JOU","MCH005","SS26","Fit",         "M",1,"Navy Stripe", "BASIC",          future(20), "U/P","Pending",    "Normal"),
        ("IND260017","UCB260001", "UCB Oxford Proto",   "UCB","MCH004","AW26","Proto",       "M",1,"Cobalt Blue", "BASIC",          future(8),  "U/F","In Progress","High"),
        ("IND260018","UCB260001", "UCB Red Sealer",     "UCB","MCH004","AW26","Salesman",    "XL",2,"Cobalt Blue","BASIC",          future(16), "U/C","In Progress","High"),
        ("IND260019","UCB260002", "UCB Linen",          "UCB","MCH004","SS26","Proto",       "M",1,"White",       "BASIC",          future(22), "U/P","Pending",    "Normal"),
        ("IND260020","LAM260001", "LM Polo PP+GPT",     "LAM","MCH004","SS26","PP",          "M",3,"Navy",        "NON-WASH",       future(3),  "U/F","In Progress","Critical"),
        ("IND260021","DRS260001", "Dressman Oxford",    "DRS","MCH001","SS26","Proto",       "M",1,"Light Blue",  "BASIC",          future(35), "U/P","Pending",    "Low"),
        # Overdue - alerts fire
        ("IND260024","LSA260001", "LS Slim Oxford",     "LEV","MCH002","AW26","Salesman",    "M",2,"White",       "NON-WASH",       past(4),    "U/W","In Progress","Critical"),
        ("IND260025","SUP260001", "Superdry Linen",     "SUP","MCH005","SS26","Proto",       "M",1,"Ecru",        "BASIC",          past(2),    "U/S","In Progress","High"),
        ("IND260026","JOU260001", "Joules Seersucker",  "JOU","MCH005","SS26","Salesman",    "M",2,"Navy Stripe", "BASIC",          past(6),    "U/F","In Progress","High"),
        ("IND260027","UCB260001", "UCB SMS L-size",     "UCB","MCH004","AW26","Salesman",    "L",2,"Cobalt Blue", "BASIC",          past(1),    "U/F","In Progress","Critical"),
        ("IND260028","LAM260001", "LM Polo GPT",        "LAM","MCH004","SS26","PP",          "M",2,"White",       "NON-WASH",       past(5),    "U/W","In Progress","Critical"),
        ("IND260029","DOC260001", "Dockers Chino",      "DOC","MCH002","AW26","Salesman",    "M",2,"Khaki",       "NON-WASH",       past(3),    "U/S","In Progress","High"),
        ("IND260030","LSA260002", "LS Check Shirt",     "LEV","MCH003","AW26","Fit",         "M",1,"Blue Check",  "NON-WASH",       past(7),    "U/P","In Progress","High"),
        # COMPLETED / DISPATCHED indents
        ("IND260022","LSA260004", "LS Chambray",        "LEV","MCH003","SS26","Salesman",    "M",2,"Light Blue",  "BASIC",          past(3),    "Dispatched","Completed","Normal"),
        ("IND260023","DOC260002", "Dockers Poplin",     "DOC","MCH002","SS26","PP",          "M",2,"White",       "NON-WASH",       past(8),    "Dispatched","Completed","Normal"),
        ("IND260031","MUJ260010", "Muji Linen Overshirt","MUJ","MCH001","SS26","Salesman",   "M",2,"Off White",   "BASIC",          past(12),   "Dispatched","Completed","Normal"),
        ("IND260032","LEV260010", "LS Twill Casual",    "LEV","MCH002","SS26","Salesman",    "M",2,"Navy",        "NON-WASH",       past(6),    "Dispatched","Completed","Normal"),
    ]

    for row in indent_data:
        ino,sc,sn,bc,mc,season,stype,size,qty,color,wash,tgt,wip,status,priority = row
        c.execute("""INSERT INTO indents(indent_no,style_code,style_name,brand_id,merchant_id,
                     season,sample_type,size,qty,color,wash_type,target_dispatch,
                     wip_stage,status,priority,created_by) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (ino,sc,sn,brand_ids[bc],merch_ids[mc],season,stype,size,qty,
                   color,wash,tgt,wip,status,priority,user_ids["merch1"]))
    db.commit()

    # ── WASH REPORTS ──
    wash_data = [
        ("AC23BA6A","Muji","Prasad / Asha","AW26","White","Oxford Cotton","Final Sample","BASIC","SAMUDRA WASH PLANT",past(8),past(7),"Pass","STD Laundry ok"),
        ("AC23BA6B","Muji","Prasad / Asha","AW26","Smoky Green","Oxford Cotton","Final Sample","BASIC","SAMUDRA WASH PLANT",past(6),past(5),"Pass","Colour stable"),
        ("AC23DA6A","Muji","Prasad / Asha","AW26","White","Oxford Cotton","Final Sample","BASIC","SAMUDRA WASH PLANT",past(5),past(4),"Pass","Ok"),
        ("LSA260003","Levi's","Deepthi Menon","AW26","Indigo","Denim","PP","DENIM -CRITICAL","GLOBAL WASH UNIT",past(12),past(7),"Pass","Shade stable after 3 washes"),
        ("LSA260003","Levi's","Deepthi Menon","AW26","Indigo","Denim","Proto","DENIM -CRITICAL","GLOBAL WASH UNIT",past(22),past(17),"Pass","Wash recipe finalised"),
        ("SUP260001","Superdry","Asha Nair","SS26","Ecru","Linen","PP","BASIC","SAMUDRA WASH PLANT",past(4),past(3),"Pass","Linen softener ok"),
        ("JOU260001","Joules","Asha Nair","SS26","Navy Stripe","Seersucker","Proto","BASIC","SAMUDRA WASH PLANT",past(3),None,"Pending","Sent awaiting return"),
        ("UCB260001","UCB","Nimmy Thomas","AW26","Cobalt Blue","Oxford Cotton","Proto","BASIC","RAMDHAN WASH",past(9),past(8),"Pass","Yellow sealer ok"),
        ("UCB260001","UCB","Nimmy Thomas","AW26","Cobalt Blue","Oxford Cotton","Salesman","BASIC","RAMDHAN WASH",past(4),None,"Pending","Red sealer sent"),
        ("LAM260001","La Martina","Nimmy Thomas","SS26","Navy","Pique Cotton","PP","NON-WASH","SAMUDRA WASH PLANT",past(3),None,"Pending","GPT running"),
        ("LSA260004","Levi's","Shruthi Krishnan","SS26","Light Blue","Chambray","Salesman","BASIC","SAMUDRA WASH PLANT",past(10),past(9),"Pass","Dispatched ok"),
        ("DOC260002","Dockers","Deepthi Menon","SS26","White","Poplin","PP","NON-WASH","—",past(15),past(15),"Pass","Non-wash direct dispatch"),
        ("MUJ260010","Muji","Prasad / Asha","SS26","Off White","Linen","Salesman","BASIC","SAMUDRA WASH PLANT",past(14),past(13),"Pass","Dispatched to Muji"),
        ("LEV260010","Levi's","Deepthi Menon","SS26","Navy","Twill","Salesman","NON-WASH","—",past(8),past(8),"Pass","Non-wash dispatched"),
        ("LSA260001","Levi's","Deepthi Menon","AW26","White","Oxford","Salesman","NON-WASH","—",past(5),None,"Pending","Awaiting dispatch"),
    ]

    for row in wash_data:
        sc,cust,merch,season,col,fab,stype,wtype,wunit,sent,recv,result,comments = row
        c.execute("""INSERT INTO wash_reports(style_code,customer,merchant,season,color,fabric_type,
                     sample_type,wash_type,wash_unit,sent_date,received_date,result,comments,created_by)
                     VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (sc,cust,merch,season,col,fab,stype,wtype,wunit,sent,recv,result,comments,user_ids["sampling1"]))
    db.commit()

    # ── QA CHECKS ──
    sample_pks = {r["sample_id"]:r["id"] for r in db.execute("SELECT sample_id,id FROM samples")}
    qa_data = [
        ("AC23BA6A-S001",  "Measurement Check", "Pass",             "All measurements within tolerance"),
        ("AC23BA6A-S001",  "Visual Inspection",  "Pass",             "Oxford weave consistent button placement correct"),
        ("AC23BA6B-S001",  "Measurement Check", "Pass",             "Good fit within spec"),
        ("AC23DA6A-S002",  "Measurement Check", "Pass",             "Fit approved"),
        ("AC23DA6A-S002",  "Visual Inspection",  "Pass",             "Collar structure ok"),
        ("LSA260001-S001", "Measurement Check", "Pass",             "Levis spec all within 0.5cm tolerance"),
        ("LSA260003-S001", "Wash Test",          "Pass",             "Denim shade stable after 3 cycles"),
        ("LSA260003-S002", "Measurement Check", "Pass",             "Post-wash shrinkage within spec"),
        ("LSA260003-S003", "Final Inspection",   "Pass",             "PP approved ready for bulk"),
        ("SUP260001-S001", "Measurement Check", "Pass",             "Repeat style waiver applied"),
        ("SUP260001-S002", "Visual Inspection",  "Conditional Pass", "Minor linen crease at collar acceptable"),
        ("UCB260001-S001", "Measurement Check", "Pass",             "Yellow sealer approved as reference"),
        ("LAM260001-S001", "Final Inspection",   "Conditional Pass", "GPT pending construction ok"),
        ("DOC260001-S001", "Measurement Check", "Pass",             "Proto ok chino construction clean"),
        ("LSA260004-S002", "Final Inspection",   "Pass",             "Dispatched to Levis"),
        ("MUJ260010-S002", "Final Inspection",   "Pass",             "SMS dispatched to Muji Japan"),
        ("LEV260010-S002", "Final Inspection",   "Pass",             "SMS dispatched to Levis USA"),
    ]

    for sid,ctype,result,notes in qa_data:
        pk = sample_pks.get(sid)
        if not pk: continue
        c.execute("""INSERT INTO qa_checks(sample_id,check_type,result,notes,inspector,checked_at)
                     VALUES(?,?,?,?,?,?)""",
                  (pk,ctype,result,notes,user_ids["qa1"],past(3)))
    db.commit()

    # ── DISPATCHES ──
    dispatch_data = [
        ("DSP260001","LSA260004-S002","Levi's Sourcing USA",       "1155 Battery St San Francisco CA",        "FedEx","FEX-LEV-004",past(3)),
        ("DSP260002","DOC260002-S002","Dockers Sourcing USA",      "1155 Battery St San Francisco CA",        "FedEx","FEX-DOC-002",past(8)),
        ("DSP260003","MUJ260010-S002","Muji Japan Product Dev",    "1-4-1 Kaigan Minato-ku Tokyo Japan",      "DHL",  "DHL-MUJ-010",past(12)),
        ("DSP260004","LEV260010-S002","Levi's Sourcing USA",       "1155 Battery St San Francisco CA",        "FedEx","FEX-LEV-010",past(6)),
        ("DSP260005","AC23BA6A-S001", "Muji Japan Product Dev",    "1-4-1 Kaigan Minato-ku Tokyo Japan",      "DHL",  "DHL-MUJ-001",past(5)),
        ("DSP260006","UCB260001-S001","UCB Italy Sampling",        "Via Villa Minelli Ponzano Veneto Italy",  "DHL",  "DHL-UCB-001",past(7)),
        ("DSP260007","SUP260001-S001","Superdry UK Product Dev",   "Leckhampton Road Cheltenham UK",          "DHL",  "DHL-SUP-001",past(6)),
        ("DSP260008","LSA260003-S003","Levi's Sourcing USA",       "1155 Battery St San Francisco CA",        "FedEx","FEX-LEV-003",past(2)),
        ("DSP260009","DOC260002-S001","Dockers Sourcing USA",      "1155 Battery St San Francisco CA",        "FedEx","FEX-DOC-001",past(20)),
        ("DSP260010","LSA260004-S001","Levi's Sourcing USA",       "1155 Battery St San Francisco CA",        "FedEx","FEX-LEV-004B",past(18)),
    ]

    for dno,sid,recipient,address,courier,tracking,ddate in dispatch_data:
        pk = sample_pks.get(sid)
        if not pk: continue
        c.execute("""INSERT INTO dispatches(dispatch_no,sample_id,recipient,address,courier,
                     tracking_no,dispatch_date,dispatched_by) VALUES(?,?,?,?,?,?,?,?)""",
                  (dno,pk,recipient,address,courier,tracking,ddate,user_ids["admin"]))
    db.commit()

    # ── SAMPLE MOVEMENTS ──
    movements = [
        ("AC23BA6A-S001",  "Design",   "Sampling","In Progress",past(18)),
        ("AC23BA6A-S001",  "Sampling", "QA",       "Approved",   past(15)),
        ("AC23BA6A-S001",  "QA",       "Dispatch", "Approved",   past(5)),
        ("AC23BA6B-S001",  "Design",   "Sampling","In Progress",past(15)),
        ("AC23BA6B-S001",  "Sampling", "QA",       "Approved",   past(12)),
        ("LSA260001-S001", "Design",   "Sampling","In Progress",past(22)),
        ("LSA260001-S001", "Sampling", "QA",       "Approved",   past(20)),
        ("LSA260003-S003", "Sampling", "QA",       "In Progress",past(4)),
        ("LSA260003-S003", "QA",       "Dispatch", "Approved",   past(2)),
        ("SUP260001-S001", "Sampling", "QA",       "Approved",   past(8)),
        ("UCB260001-S001", "Design",   "Sampling","In Progress",past(12)),
        ("UCB260001-S001", "Sampling", "QA",       "Approved",   past(9)),
        ("UCB260001-S001", "QA",       "Dispatch", "Approved",   past(7)),
        ("MUJ260010-S002", "Sampling", "QA",       "Approved",   past(14)),
        ("MUJ260010-S002", "QA",       "Dispatch", "Approved",   past(12)),
        ("LEV260010-S002", "Sampling", "QA",       "Approved",   past(8)),
        ("LEV260010-S002", "QA",       "Dispatch", "Approved",   past(6)),
    ]

    for sid,frm,to,status,ts in movements:
        pk = sample_pks.get(sid)
        if not pk: continue
        c.execute("""INSERT INTO sample_movements(sample_id,from_dept,to_dept,status,scanned_by,timestamp)
                     VALUES(?,?,?,?,?,?)""",
                  (pk,frm,to,status,user_ids["sampling1"],ts))
    db.commit()
    db.close()

    print("=" * 55)
    print("  NexaSync — Demo Data Seeded Successfully")
    print("=" * 55)
    print("  Sponsor  : Aquarelle India Pvt. Ltd.")
    print("  Buyers   : Levi's, Dockers, Superdry, UCB,")
    print("             Muji, La Martina, Joules, Dressman")
    print()
    print("  Styles   : 18  (4 fully dispatched)")
    print("  Samples  : 25  (9 dispatched)")
    print("  Indents  : 31  (4 completed/dispatched)")
    print("  Wash Rpts: 15  |  QA: 17  |  Dispatches: 10")
    print("  Overdue  :  7  (alerts will fire immediately)")
    print()
    print("  Login credentials:")
    print("  admin     / admin123  — Admin (full access)")
    print("  merch1    / pass123   — Merchandiser Prasad")
    print("  merch2    / pass123   — Merchandiser Deepthi")
    print("  sampling1 / pass123   — Sampling Madhunayak")
    print("  qa1       / pass123   — QA Ganesh")
    print("=" * 55)

if __name__ == "__main__":
    reset_and_seed()
