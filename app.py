from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, Response, session
import pandas as pd
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "database.db")

app = Flask(__name__)
app.secret_key = "secret"

# ------------------------------
# 🔐 LOGIN ACCESS
# ------------------------------
passwords = {'admin':'zizah1616','dosen':'dec25','panitia':'pec25'}
locked = False

# ------------------------------
# 📂 DATA STRUCTURE
# ------------------------------
DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "scores.json")

# ---------- List lengkap siswa ----------
students = {
    "A": {"1": ["RIKY ADRIAWAN SAPUTRA","SRI YULIHARDIANTI","RAHMAWATII","AULIA PUTRI APPULEMBANG","NURWAHIDA"],
          "2": ["SULTAN AZLAN SYAH","DINI","NURMULIA","HILFA ZAHRAH HILMI","NUR RAMADHANI"],
          "3": ["PRAYOGA ARYANTO NUGRAHA","INAYA KHALILAH SUSENO","SYEIMA SALSABILA","RAHMAWATI","MEYSA VISKA NATASYA"],
          "4": ["HAIRIL","DESY SOFIANTI LAUNURU","NUR ALAM MUNAHWA","FHILDA AZIZAH","RISKINA"],
          "5": ["ARYA","NURAINIL","MAHARANI ANANTA RAHMAN","DHINY RAMADHANI ARFAH","MARSYA WIDYA PUTRI"],
          "6": ["PABIAN NUGROHO","ANGGUN JEYNITA PALILING","NURA PRIYANTI","NOVIATRI ARNIAH"],
          "7": ["ABDILLAH REZKY","ANGGUN DWI ANANDA","CHESYA MEYLIN NATANIA","CHELSHE ANNA"],
          "8": ["MUH HAIKAL TUANANY","AQIDATUL IZZAH","NUR ANNISA JAMAL","INDRI BARA ALLO","NURUL IRMA"]},
    "B": {"1": ["AZZAHRA PERMATA MAHARANI","MARIA YUNITA DIS","IMELDA","RASMAWATI","RESKI HADI NUGRAHA"],
          "2": ["SYAFARUDDIN","FITRI SUCI RAMADHANI 3","RIZKA NURANI RUSDI","ALIFAH MARISKA ISKANDAR","ANDI CHATIMAH TENRI ZHAFIAH"],
          "3": ["MUH. IBRA ALBANI","AGIL TRIANUGRAH","ELSYA NOVIANTI","NUR AINUN PRATIWI ANSAR","HILYA NIS SALWA AL ZAHRA"],
          "4": ["ATIKAH CYNTIA JELITA","NURUL MUFIIDHA","SAFIAH ROSSA AMELIA ARLAN","ZUHDI ARFANDI A DJAROPI","A. ZHAQILA FILBINA"],
          "5": ["ISLAMIYAH PUTRI ASYURA","HIMATUL AULIA","ZAZKIA ZAKINAH ZHOPA","IMAM ASY'ARI","IZHAR AL HAQ KARTANEGARA"],
          "6": ["ANUGRAH","INDRI YANITA MASSE","SYERLI ELVIANA","YENI DAHLIA"],
          "7": ["EVI RESKIYANTI","MUH. RIDHO TULLAH","HERSA","HIKMA AZHARI"],
          "8": ["NAHDA NABILA YUSUF","PRITTA LARASATI","HASRIANI","LISNO"]},
    "C": {"1": ["NURUL ASISA","NURHAYATI","REVA YANTI ARSAL","IRHAM SINFANI","FAIQA MUTIA ADIBA QAMAL"],
          "2": ["RAZMITA GUSYANTI","THALIA J. HAMBALI","RIFDAH RADIYALLAHU A.","MUTIARA PUTRI","MUTIARA RAMADHANI"],
          "3": ["MUTHIA MUTMAINNAH","ANASTASYA","APRILYA SARI","MUH. HAYKAL NAUFAL"],
          "4": ["NURFADILLAH","ULFI USYARIDA SYAMSUDDI","SUCI RAMADHANI","SITI FATWA EKA WARDANI","NUR AL MUSLIMA"],
          "5": ["JUANDY PAULUS S","SUCI RAMADANI","ARLY FIRJATULLAH CAKKARI","SITI ZAHRA FITRIANI","MUH HARYO AZZAHRA"],
          "6": ["ANGGA RIKSA LAMATO","SITI FAIZATUL MUTHMAINNAH","NADYA EULALIA ZAHIRAH","ANDI NAYLAFFAZZYA MAGFIRAH","WULAN SUCI RAMADANI"],
          "7": ["M. ARIEF HIDAYATULLAH AL FAJR","ZALIKHA ALIYAH","YULIA","FEBRYANA GALLA SITURU"],
          "8": ["SYENIA STELLA RUDY","CHESEA AMANDA MUTIARA","RIF’AT ZULKARNAIN A","RAYYA ALDIAN RAMADHAN"]},
    "D": {"1": ["SUCI AULIA","NURAMILAH","NURMIYANTI UMAR","MIFTAHUL JANNAH","SURIYANA"],
          "2": ["NUR ISMAWATI MAZLIN","ST NUR AISYAH","LUCY MEINARSI","ZUHAL WILDANY","ABID AKIL NABIGHAH SENGA"],
          "3": ["AULIA FAHIRA AZ-ZAHRAH","SALWA KHAERUNNISA","NUR HAFIZHA","EKA PUTRI RAMADHANI","MIFTAH NUR MAGHFIRAH SAFAR"],
          "4": ["ALIFAH AINUN PUTRI NUR IMRAN","NURHUSNINA","ANDI NOVI ANGRENI","AURA SALSABILA","NURUL WAHIDA"],
          "5": ["NADIA KANIMAYA","MUFIDAH NUR AISYAH","SAHWA","ANDI MAULIDYA MARSHA","SYELI ANDINI","ANASTASYA JOVANCA"],
          "6": ["SYAKILA AULIA","AMIRAH NURAINI M","SITI PADILA PUTRI RAMADANI","WIDYA MAHARANI","AYUDITA PASKALIA","NANDA ANAS TASYA"],
          "7": ["A. NUR HIKMAH","AUDYA SINTYA BELLA","IRMA YUNITA GUSMAN","NOVARISTA SAMBO MA’DIKA","SHELA VIVIA ARISKA","ALYA PUSPITA SARI.T"],
          "8": ["SYAHRIFAL N BUKUSU","TRI RAHYANGGA","MUHAMMAD AZHAR ZAINAL","RAKHA ANANTA SAMBONE","MUHAMMAD FAUWZI"]},
    "E": {"1": ["SYAHRIL","ABU AYUB ALLAN SHORI","NURUL IZZAH MAHARANI S. BAODY","ANDI SYAHRA JULIANA","MAIA NUR AULIA"],
          "2": ["KEMAL FUAD ALAMUDI","MUH. SI RAJUL AZMAN","SALSABILLAH NUR AZIZAH","ANASTASYA PUTRI","TIWI AMELIA"],
          "3": ["SITI NUR ALIFKA","ANDI TAWA MUTAWAKKAL","NURPADILAH","ZAHRATUL JANNAH MA’SUM","WA ODE KHAIRIYAH"],
          "4": ["CINTA TIASRI","PUTRI ISNI SALSABILLA","MUHAMMAD FITRAH AL FAJRIN ZUBAIR","AULIA TASYA","NUR FAOSIA"],
          "5": ["CAVES PAKIDI","ZULFA OKTAVIANI","AZZAHRA HASTIRA BUDIANA","ZHARAH ANNUR AJJAZIRAH","RISKY AMALIA PUTRI"],
          "6": ["ADHITYA MAULIADI SAPUTRA","PUTRI RAMADHANI","MELATI PUTRI","NUR AMELIA PUTRI","SYAHRA SYIFA AMELIA PUTRI"],
          "7": ["MEISYA AZZAHRA","MUSFIRA AULIA MAKMUR","AGNES MEDY YANTI","AURA RATU SANIA"],
          "8": ["MUH. FAUSTA","AUREL FOUSTINA SEKAR NINGRUM","DWI AULIA RACMIN","ARIFAH TRI UTAMI","FASKUR KHAZANAH KEYLA MUTMAINNAH"]},
    "F": {"1": ["AGHNI NURUL RIZQI","ANDI MUTHYA RAMADHANI AHMAD","FARISDA AZZAHRA","IVONNE MAGDALENA FERNANDEZ","MUH REZA DWI PUTRA"],
          "2": ["AHMAD DHANI","AYNUN NURAWWALUL RIZKYANI","FATMAWATI","JENLY","MULIATI NUR AYU"],
          "3": ["ALISYAH REGITA CAHYANI AHMAD","CHANTIKA MIRAZY","FITRIANI","MAGHFIRAH JULIANI SYCHBUTUH","NUR SYAHWA RAMADHANI"],
          "4": ["AMELIA AYU LODY","DWI RIZQY AMALIAH","FRANZISKA YANTIRUL","MICEYLA SAFITRI D.P","NURQALBI PIRMAN"],
          "5": ["ISHMAH PERMATA PUTRI DARMIN","NADIA LABELO","MUH NUR FADHIL MUIS","ECHA NINDIA PUTRI","SOPHIA MULYANTO"],
          "6": ["ZAHRA FITRAH","NIKITA DELLA SABRINA","TRI ADINDA SARI","SRI RESKY AULIAH","NURUL ATIFAH YUMNA H."],
          "7": ["NUR ALAMSYAH","ZULAL ZAKY MACHMUD","MUTHIA NURAINI","SALWA NURMELIA","FAUZIAH","AMIRA YUNITA PUTRI"],
          "8": ["MUHAMMAD ILHAM RAMADHAN","TASYA","MUHAMMAD REZA","ANDI RAISSA HANNA","NURAINA AZZAHRA","ANDI DWI ASTIANA"]}
}

# ---------- Storage structures ----------
dosen_totals = {}
panitia_scores = {}
dosen_log = []
panitia_log = []
dosen_notes = []

# ---------- Helpers ----------
def ensure_data_dir():
    if not os.path.isdir(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

def find_student_location(name):
    for cls, groups in students.items():
        for grp, names in groups.items():
            if name in names:
                return cls, str(grp)
    return None, None

def load_from_disk():
    global dosen_totals, panitia_scores, dosen_log, panitia_log, dosen_notes
    ensure_data_dir()
    if os.path.isfile(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                obj = json.load(f)
                dosen_totals = obj.get("dosen_totals", {})
                panitia_scores = obj.get("panitia_scores", {})
                dosen_log = obj.get("dosen_log", [])
                panitia_log = obj.get("panitia_log", [])
                dosen_notes = obj.get("dosen_notes", [])
        except Exception as e:
            print("Failed load data:", e)
            init_defaults()
    else:
        init_defaults()

def save_to_disk():
    ensure_data_dir()
    obj = {
        "dosen_totals": dosen_totals,
        "panitia_scores": panitia_scores,
        "dosen_log": dosen_log,
        "panitia_log": panitia_log,
        "dosen_notes": dosen_notes
    }
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print("Failed save data:", e)

def init_defaults():
    global dosen_totals, panitia_scores, dosen_log, panitia_log, dosen_notes
    names = []
    for cls in students.values():
        for grp in cls.values():
            for name in grp:
                names.append(name)
    dosen_totals = {n: 0 for n in names}
    panitia_scores = {n: 100 for n in names}
    dosen_log = []
    panitia_log = []
    dosen_notes = []
    save_to_disk()

load_from_disk()

# ---------- SSE subscribers ----------
dosen_subscribers = []
panitia_subscribers = []

def subscribe(q_list):
    q = queue.Queue()
    q_list.append(q)
    return q

def unsubscribe(q_list, q):
    try:
        q_list.remove(q)
    except ValueError:
        pass

def send_event(q, payload):
    q.put(json.dumps(payload))

def broadcast_to(q_list, payload):
    for q in list(q_list):
        try:
            send_event(q, payload)
        except Exception:
            pass

def stream_generator(q):
    try:
        while True:
            item = q.get()
            yield f"data: {item}\n\n"
    except GeneratorExit:
        return

# ---------- Routes ----------
@app.route("/", methods=["GET","POST"])
def login():
    global locked
    if request.method == "POST":
        role = request.form.get("role")
        pw = request.form.get("password")
        if role == "admin" and pw == passwords.get("admin"):
            session = {}
            return redirect(f"/admin")
        if locked:
            return render_template("login.html", locked=True)
        if role in passwords and pw == passwords[role]:
            return redirect(f"/{role}")
        else:
            return render_template("login.html", error="Wrong password!")
    return render_template("login.html")

# ---------- Dosen routes ----------
@app.route("/dosen")
def dosen():
    if locked:
        return redirect("/")
    return render_template("dosen.html", students=students, scores=dosen_totals)

@app.route("/submit_scores_dosen", methods=["POST"])
def submit_scores_dosen():
    global dosen_totals, dosen_log, dosen_notes
    data = request.get_json()
    if not data:
        return jsonify({"status":"fail","message":"No data received"})

    submit_type = data.get("type") or data.get("__type") or data.get("subject") or "unknown"
    ts = time.time()
    iso = datetime.datetime.fromtimestamp(ts).isoformat()
    any_change = False

    # Sanitasi nama
    def sanitize_name_for_key(name):
        return re.sub(r'[^0-9A-Za-z]+', '_', name).strip('_')

    # Build name map
    name_map = {}
    for cls, groups in students.items():
        for grp, names in groups.items():
            for n in names:
                name_map[n] = n
                name_map[sanitize_name_for_key(n)] = n
                name_map[n.replace(" ", "_")] = n

    # Mapping robust
    def map_to_real_name(raw):
        if raw in name_map:
            return name_map[raw]
        s = sanitize_name_for_key(raw)
        if s in name_map:
            return name_map[s]
        alt = raw.replace("_"," ")
        if alt in name_map:
            return name_map[alt]
        return raw

    # Update dari list scores
    for item in data.get("scores", []):
        name = item.get("name") or item.get("student")
        val = item.get("score") or item.get("value") or item.get("val")
        if not name or val is None:
            continue
        try:
            add = int(val)
        except:
            continue
        real_name = map_to_real_name(name)
        prev_total = dosen_totals.get(real_name, 0)
        new_total = prev_total + add
        dosen_totals[real_name] = new_total
        cls, grp = find_student_location(real_name)
        dosen_log.append({
            "ts": ts, "iso": iso, "type": submit_type,
            "student": real_name, "added": add, "total_after": new_total,
            "class": cls, "group": grp
        })
        any_change = True

    # Update dari key-value biasa
    for key, value in data.items():
        if key in ("type","__type","subject","notes","class","group","scores"):
            continue
        if not str(key).startswith("score_"):
            continue
        raw = key[len("score_"):]
        try:
            add = int(value)
        except:
            continue
        real_name = map_to_real_name(raw)
        prev_total = dosen_totals.get(real_name, 0)
        new_total = prev_total + add
        dosen_totals[real_name] = new_total
        cls, grp = find_student_location(real_name)
        dosen_log.append({
            "ts": ts, "iso": iso, "type": submit_type,
            "student": real_name, "added": add, "total_after": new_total,
            "class": cls, "group": grp
        })
        any_change = True

    # ---------------- Notes ----------------
    note_text = (data.get("notes") or "").strip()
    note_class = data.get("class") or None
    note_group = data.get("group") or None
    if note_text:
        dosen_notes.append({
            "ts": ts,
            "iso": iso,
            "class": note_class,
            "group": note_group,
            "Type": submit_type,  # nama dosen / type pengisi
            "group_notes": note_text
        })
        any_change = True

    if any_change:
        save_to_disk()
        broadcast_to(dosen_subscribers, {"type": "dosen", "scores": dosen_totals})

    return jsonify({"status":"success"})

# ---------- Panitia routes ----------
@app.route("/panitia")
def panitia():
    if locked:
        return redirect("/")
    return render_template("panitia.html", students=students, scores=panitia_scores)

@app.route("/submit_scores", methods=["POST"])
def submit_scores():
    global panitia_scores, panitia_log
    data = request.get_json()
    if not data:
        return jsonify({"status":"fail","message":"No data received"})
    ts = time.time()
    iso = datetime.datetime.fromtimestamp(ts).isoformat()
    any_change = False
    for key, value in data.items():
        try:
            val = int(value)
        except:
            val = 0
        parts = key.split("-", 2)
        if len(parts) == 3:
            name = parts[2]
            panitia_scores[name] = val
            cls, grp = find_student_location(name)
            entry = {"ts": ts, "iso": iso, "student": name, "remaining": val, "class": cls, "group": grp}
            panitia_log.append(entry)
            any_change = True
    if any_change:
        save_to_disk()
        broadcast_to(panitia_subscribers, {"type": "panitia", "scores": panitia_scores})
    return jsonify({"status":"success"})

# ---------- SSE endpoints ----------
@app.route("/stream_dosen")
def stream_dosen():
    q = subscribe(dosen_subscribers)
    send_event(q, {"type": "dosen", "scores": dosen_totals})
    def gen():
        try:
            for msg in stream_generator(q):
                yield msg
        finally:
            unsubscribe(dosen_subscribers, q)
    return Response(gen(), mimetype="text/event-stream")

@app.route("/stream_panitia")
def stream_panitia():
    q = subscribe(panitia_subscribers)
    send_event(q, {"type": "panitia", "scores": panitia_scores})
    def gen():
        try:
            for msg in stream_generator(q):
                yield msg
        finally:
            unsubscribe(panitia_subscribers, q)
    return Response(gen(), mimetype="text/event-stream")

# ---------- Admin / Lock / Reset ----------
@app.route("/admin")
def admin():
    return render_template("admin.html", students=students, locked=locked)

@app.route("/toggle_lock", methods=["POST"])
def toggle_lock():
    global locked
    locked = not locked
    return jsonify({"status":"success","locked":locked})

@app.route("/reset_data")
def reset_data():
    global dosen_totals, panitia_scores, dosen_log, panitia_log, dosen_notes, locked
    init_defaults()
    ensure_data_dir()
    for fname in ("dosen_scores_export.xlsx","panitia_scores_export.xlsx"):
        path = os.path.join(DATA_DIR, fname)
        try:
            if os.path.exists(path):
                os.remove(path)
        except:
            pass
    locked = True
    broadcast_to(dosen_subscribers, {"type":"dosen","scores":dosen_totals})
    broadcast_to(panitia_subscribers, {"type":"panitia","scores":panitia_scores})
    return jsonify({"status":"success"})

# ---------- Downloads (Excel) ----------
@app.route("/download_dosen")
def download_dosen():
    """Download Dosen Excel with 3 sheets: Rekap, History, Notes"""
    ensure_data_dir()

    # ---------------- Sheet2: History ----------------
    if dosen_log:
        df_hist = pd.DataFrame(dosen_log)
    else:
        df_hist = pd.DataFrame(columns=["ts","iso","class","group","student","type","added","total_after"])

    # Ensure class/group columns exist
    for c in ("class","group"):
        if c not in df_hist.columns:
            df_hist[c] = None

    # ---------------- Sheet1: Rekap ----------------
    if not df_hist.empty:
        pivot = df_hist.pivot_table(
            index="student",
            columns="type",
            values="added",
            aggfunc="sum",
            fill_value=0
        ).reset_index()
    else:
        pivot = pd.DataFrame(columns=["student"])

    rows = []
    for cls, groups in students.items():
        for grp, names in groups.items():
            for name in names:
                rows.append({"Student": name, "Class": cls, "Group": grp})
    df_students = pd.DataFrame(rows)

    if not pivot.empty:
        pivot = pivot.rename(columns={"student":"Student"})
        df_recap = df_students.merge(pivot, on="Student", how="left")
    else:
        df_recap = df_students.copy()

    # Fill NaN with 0 and compute Total
    type_cols = [c for c in df_recap.columns if c not in ("Student","Class","Group")]
    for col in type_cols:
        df_recap[col] = df_recap[col].fillna(0).astype(int)
    df_recap["Total"] = df_recap[type_cols].sum(axis=1) if type_cols else 0

    final_cols = ["Student","Class","Group"] + type_cols + ["Total"]
    df_recap = df_recap[final_cols]

    # ---------------- Sheet3: Notes ----------------
    if dosen_notes:
        df_notes = pd.DataFrame(dosen_notes)
        # Pastikan kolom selalu ada
        for col in ["class","group","Type","group_notes"]:
            if col not in df_notes.columns:
                df_notes[col] = None
        df_notes = df_notes.rename(columns={"Type":"Type","group_notes":"Notes"})
        df_notes = df_notes[["class","group","Type","Notes"]]
    else:
        df_notes = pd.DataFrame(columns=["class","group","Type","Notes"])

    # ---------------- Write to Excel ----------------
    fname = os.path.join(DATA_DIR, "dosen_scores_export.xlsx")
    try:
        with pd.ExcelWriter(fname, engine="xlsxwriter") as writer:
            df_recap.to_excel(writer, sheet_name="Rekap", index=False)
            df_hist.to_excel(writer, sheet_name="History", index=False)
            df_notes.to_excel(writer, sheet_name="Notes", index=False)
    except ModuleNotFoundError:
        with pd.ExcelWriter(fname) as writer:
            df_recap.to_excel(writer, sheet_name="Rekap", index=False)
            df_hist.to_excel(writer, sheet_name="History", index=False)
            df_notes.to_excel(writer, sheet_name="Notes", index=False)

    return send_file(fname, as_attachment=True)


@app.route("/download_panitia")
def download_panitia():
    """
    Download Excel untuk panitia:
    Sheet1: Totals per siswa (Student | Class | Group | Remaining)
    Sheet2: History (log pengurangan)
    """
    ensure_data_dir()

    # ===== Sheet1: Totals =====
    rows = []
    for cls, groups in students.items():
        for grp, names in groups.items():
            for name in names:
                rem = panitia_scores.get(name, 100)
                rows.append({
                    "Student": name,
                    "Class": cls,
                    "Group": grp,
                    "Remaining": rem
                })
    df_totals = pd.DataFrame(rows, columns=["Student","Class","Group","Remaining"])

    # ===== Sheet2: History =====
    if panitia_log:
        df_hist = pd.DataFrame(panitia_log)
    else:
        df_hist = pd.DataFrame(columns=["ts","iso","class","group","student","remaining"])

    # Pastikan kolom selalu ada
    for c in ("class","group"):
        if c not in df_hist.columns:
            df_hist[c] = None

    # ===== Tulis Excel =====
    fname = os.path.join(DATA_DIR, "panitia_scores_export.xlsx")
    try:
        with pd.ExcelWriter(fname, engine="xlsxwriter") as writer:
            df_totals.to_excel(writer, sheet_name="Totals", index=False)
            df_hist.to_excel(writer, sheet_name="History", index=False)
    except ModuleNotFoundError:
        with pd.ExcelWriter(fname) as writer:
            df_totals.to_excel(writer, sheet_name="Totals", index=False)
            df_hist.to_excel(writer, sheet_name="History", index=False)

    return send_file(fname, as_attachment=True)

if __name__ == "__main__":
    load_from_disk()
    app.run(debug=True, threaded=True)
