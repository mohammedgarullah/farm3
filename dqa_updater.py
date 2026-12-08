import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

KOBO_TOKEN = os.environ["KOBO_TOKEN"]
AGRI_UID = "a9nAazmFVfZwZpB8iESrT9"
ANIMAL_UID = "axYPpMXdtAHSX6ouKMbMVa"

DIST_MAP = {
    "zingibar": "زنجبار - أبين",
    "tarim": "تريم - حضرموت",
    "seiyun": "سيئون - حضرموت",
    "marib_alwadi": "مأرب الوادي - مأرب",
}


def safe_num(v):
    s = str(v or "").strip()
    if re.match(r"^-?\d+(\.\d+)?$", s):
        return float(s)
    return None


def norm_ar(s: str) -> str:
    s = re.sub(r"[.\u060C\s]+", " ", s or "").strip()
    return s.replace("ة", "ه").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي")


def map_agri(gov: str, raw: str):
    k = norm_ar(raw)
    rules_map = {
        "abyan": [
            (r"علي محفوظ", "علي محفوظ مشرع"),
            (r"^(بدر|يدر)\s*محمد\s*حيدره", "بدر محمد حيدرة"),
            (r"احمد محمد كرامه", "احمد كرامة بن قفلة"),
            (r"عبدالقادر خضر", "عبد القادر خضر السميطي"),
            (r"^(باسم|ياسم) سالم عبدالله", "باسم سالم عقيل"),
            (r"حيدره منصور حيدره", "حيدرة منصور حيدرة"),
            (r"سعيده علي فرج", "سعيدة الاكوع"),
            (r"جواد عبد\s*الرحمن قائد", "جواد عبد الرحمن قائد"),
            (r"مياس علوي حسن القديري", "مياس علوي القديري"),
            (r"محفوظ عوض", "محفوظ الدقيل"),
            (r"عماد صالح صومل عطاء", "عماد صالح صومل"),
            (r"علي احمد منذوق", "علي احمد الجبيلي"),
            (r"فتحي علي عبدالله ابوراس", "فتحي علي ابوراس"),
            (r"ا?احمد\s*م[حج][مك]د\s*(ال|ا?ا?)عبد", "احمد محمد العبد"),
        ],
        "hadramout": [
            (r"ماجد علي محمد دويداء", "ماجد علي دويداء"),
            (r"رشيد سعيد مبارك باصحيح", "رشيد سعيد مبارك باصحيح"),
            (r"ابراهيم علي.*السمين", "إبراهيم علي السمين"),
            (r"صبري محفوظ", "صبري باحريش"),
            (r"امين.*عبدالله عيديد", "امين ابوبكرعيديد"),
            (r"فهمي سعيد هادي حماد", "فهمي سعيد حماد"),
            (r"سالم كرامه حميد باخريصه", "سالم باخريصه"),
            (r"مبروك\s*عبد\s*الزبيري", "مبروك الزبيري"),
            (r"لطفي برك سالم باجهام", "لطفي باجهام"),
            (r"عمر كرامه سعيد التمور", "عمر التمور"),
            (r"احمد محفوظ خميس بارجيب", "احمد بارجيب"),
            (r"عبدالله.*محفوظ", "عبدالله بن محفوظ"),
            (r"حسني عبدالمولي هادي بازمول", "حسني عبدالمولى بازمول"),
            (r"يعقوب سعيد سالم", "يعقوب بامعبد"),
        ],
        "marib": [
            (r"حسين علي محمد عصيم", "حسين علي محمد عصيم"),
            (r"علي حسين احمد الشليف", "علي حسين احمد الشليف"),
            (r"عبدالله علي احمد.*منيف", "عبدالله علي احمد قاسم منيف"),
            (r"احمد\s*عبد\s*الله", "احمد عبدالله عبدربه الفجغمي"),
            (r"ناجي علي عبدالله التركي", "ناجي علي عبدالله التركي"),
            (r"مرعي ناصر محسن كريشان", "مرعي ناصر محسن كريشان"),
            (r"فجاس سعيد سالم|فجاس السيفي", "فجاس سعيد الاعذال"),
            (r"عبدالله قايد عسكر ابواصبع", "عبدالله قايد أبو عسكر اصبع"),
            (r"دليل احمد قاسم سبولان", "دليل احمد قاسم سبولان"),
            (r"عبدالله حسن احمد حسن وعه", "عبدالله حسن احمد وعه"),
            (r"خالد محمد ناصر السيفي", "خالد محمد ناصر السيفي"),
            (r"عبد\s*الوهاب", "عبدالوهاب السبئي"),
        ],
    }
    for pat, name in rules_map.get(gov, []):
        if re.search(pat, k):
            return name
    return raw


def map_animal(dist: str, raw: str):
    k = norm_ar(raw)
    rules_map = {
        "tarim": [
            (r"ابراهيم حيمديه", "ابراهيم حيمديه"),
            (r"عارف رجب عاشور بامزروع", "عارف رجب عاشور بامزروع"),
            (r"عبدالله فرج عبدالله مؤمن", "عبدالله فرج عبدالله مؤمن"),
        ],
        "zingibar": [
            (r"امين احمد كد[هة]", "امين احمد كدة"),
            (r"سالم صالح هادي", "سالم صالح هادي دوشن"),
            (r"علي\s*ناصر\s*جابر", "علي ناصر جابر"),
            (r"عيدروس عمر.*نس(ي|ب)ر", "عيدروس عمر نسير"),
            (r"(امبارك|مبارك) احمد عبد\s*الله", "مبارك احمد عبد الله"),
            (r"محسن سالم.*بدو", "محسن سالم بدو"),
            (r"^(ناصر|نتصر) محمد.*جحلان", "ناصر محمد جحلان"),
        ],
        "seiyun": [
            (r"امين.*بن ناصر", "امين خميس بن ناصر"),
            (r"عثمان عاشور", "عثمان عاشور بن عبود"),
            (r"ناصر عامر عبدالله العامري", "ناصر عامر عبدالله العامري"),
        ],
        "marib_alwadi": [
            (r"احمد عبدالله حسين الرشيدي", "احمد عبدالله حسين الرشيدي"),
            (r"احمد محمد ناصر مفتاح", "احمد محمد ناصر مفتاح"),
            (r"حزام عبدالله محمد الحاصبي", "حزام عبدالله محمد الحاصبي"),
            (r"عبد\s*المجيد قاسم احمد", "عبدالمجيد قاسم احمد"),
            (r"عدنان قاسم احمد الحاصبي", "عدنان قاسم احمد الحاصبي"),
            (r"^علي قاسم", "علي قاسم احمد بحيبح"),
            (r"محمد احمد صالح الحليسي", "محمد احمد صالح الحليسي"),
            (r"محمد\s*عبدربه عوض عيشان", "محمد عبدربه عوض عيشان"),
            (r"مها.*مقبل سعيد", "مهاء مقبل سعيد مسعد بحيبح"),
        ],
    }
    for pat, name in rules_map.get(dist, []):
        if re.search(pat, k):
            return name
    return raw


def fetch_all(uid: str, fields: list):
    all_rows = []
    start = 0
    limit = 1000
    fields_param = urllib.parse.quote(json.dumps(fields, separators=(",", ":")))
    while True:
        url = f"https://kf.kobotoolbox.org/api/v2/assets/{uid}/data/?fields={fields_param}&limit={limit}&start={start}&format=json"
        req = urllib.request.Request(url, headers={"Authorization": f"Token {KOBO_TOKEN}"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        all_rows.extend(data.get("results", []))
        if not data.get("next"):
            break
        start += limit
    return all_rows


def main():
    agri_rows = fetch_all(AGRI_UID, [
        "_id", "_submission_time", "_validation_status",
        "consultant_info/governorate", "consultant_info/district", "consultant_info/consultant_name",
        "__002", "beneficiary_info/farmer_name", "beneficiary_info/age", "_56465", "__038", "__040", "__041",
        "group_gr2rs78/__008", "group_gr2rs78/__009", "group_gr2rs78/_878654654", "group_gr2rs78/__010", "group_gr2rs78/__011",
        "group_gr2rs78/__012", "group_gr2rs78/__013", "group_gr2rs78/__014", "group_gr2rs78/__015", "group_gr2rs78/__016", "group_gr2rs78/__017",
        "group_ut3rl41/__033", "group_ut3rl41/__034", "group_ut3rl41/__035", "group_ut3rl41/__036"
    ])
    animal_rows = fetch_all(ANIMAL_UID, [
        "_id", "_submission_time", "_validation_status",
        "consultant_info/district", "consultant_info/consultant_name",
        "_7896", "beneficiary_info/farmer_name", "beneficiary_info/age",
        "tasmeen_group/sheep_count_buy", "tasmeen_group/avg_buy_price", "tasmeen_group/avg_sell_price", "tasmeen_group/dead_sheep_tasmeen",
        "tarbiya_group/sheep_count_start", "tarbiya_group/newborn_count", "tarbiya_group/milk_qty", "tarbiya_group/dead_sheep_tarbiya",
        "management_info/revenue_before", "management_info/revenue_after", "management_info/permanent_workers", "management_info/seasonal_workers"
    ])

    alerts = []

    def add_alert(form_t, uid, rid, dist, cons, stage, farmer, field, val, reason, sev, dt):
        alerts.append({
            "form": form_t, "uid": uid, "id": rid, "dist": dist, "cons": cons,
            "stage": stage, "farmer": farmer, "field": field, "val": val,
            "reason": reason, "sev": sev, "dt": dt
        })

    def check_farmer_name(form_t, uid, rid, dist, cons, stage, farmer, dt):
        if not farmer:
            add_alert(form_t, uid, rid, dist, cons, stage, "-", "اسم المستفيد", "(فارغ)", "اسم المستفيد غير مكتمل (أحادي/ثنائي أو يحتوي أرقاماً)", "عالي", dt)
            return
        words = farmer.split()
        has_digits = bool(re.search(r"[\d\u0660-\u0669]", farmer))
        is_too_short = (len(words) == 1 and len(farmer) < 12) or (len(words) == 2 and len(farmer.replace(" ", "")) < 12)
        if has_digits or is_too_short:
            add_alert(form_t, uid, rid, dist, cons, stage, farmer, "اسم المستفيد", farmer, "اسم المستفيد غير مكتمل (أحادي/ثنائي أو يحتوي أرقاماً)", "متوسط", dt)

    crop_rules = [
        ("group_gr2rs78/__008", "كمية الذرة المستلمة", 10.0),
        ("group_gr2rs78/__010", "كمية الذرة المستلمة", 10.0),
        ("group_gr2rs78/__009", "كمية اللوبيا المستلمة", 10.0),
        ("group_gr2rs78/_878654654", "كمية الدخن المستلمة", 5.0),
        ("group_gr2rs78/__011", "كمية السمسم المستلمة", 5.0),
        ("group_gr2rs78/__012", "كمية الباميا المستلمة", None),
        ("group_gr2rs78/__013", "كمية البصل المستلمة", 0.5),
        ("group_gr2rs78/__014", "كمية الطماطم المستلمة", 2800.0),
        ("group_gr2rs78/__015", "كمية الفلفل الحار المستلمة", 2800.0),
        ("group_gr2rs78/__016", "كمية الكوسا المستلمة", 0.45),
        ("group_gr2rs78/__017", "كمية البونيكام المستلمة", 0.25),
    ]

    for r in agri_rows:
        vs = (r.get("_validation_status") or {}).get("uid", "")
        if vs == "validation_status_not_approved":
            continue
        gov = str(r.get("consultant_info/governorate", ""))
        dc = str(r.get("consultant_info/district", ""))
        dist = DIST_MAP.get(dc, dc)
        cons = map_agri(gov, str(r.get("consultant_info/consultant_name", "")))
        st_code = str(r.get("__002", ""))
        stage = {"/": "المرحلة 1", "*": "المرحلة 2", "-": "المرحلة 3"}.get(st_code, "غير محدد")
        farmer = re.sub(r"\s+", " ", str(r.get("beneficiary_info/farmer_name", ""))).strip()
        dt = str(r.get("_submission_time", ""))[:10]

        check_farmer_name("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, dt)

        check_farmer_name("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, dt)

        for col, lbl, exp in crop_rules:
            raw_q = r.get(col)
            if raw_q is None or str(raw_q).strip() == "":
                continue
            target_q = (1.0 if gov == "marib" else 2.0) if exp is None else exp
            num_q = safe_num(raw_q)
            if num_q is None or abs(num_q - target_q) > 0.001:
                add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, lbl, str(raw_q).strip(), f"كمية غير مطابقة للمعتمد (المفترض {target_q:g})", "متوسط", dt)

        planted = str(r.get("_56465", "")) == "AUTOMATIC54654"
        if planted:
            raw_area = r.get("__038")
            area = safe_num(raw_area)
            if area is not None:
                if 0 < area < 1000:
                    add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "المساحة بالمتر المربع", f"{area:g} م²", "مساحة صغيرة جداً (< 1000 م²)", "عالي", dt)
                elif area > 20000:
                    add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "المساحة بالمتر المربع", f"{area:g} م²", "مساحة كبيرة جداً (> 20,000 م²)", "عالي", dt)
            elif raw_area and str(raw_area).strip():
                add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "المساحة بالمتر المربع", str(raw_area), "قيمة غير رقمية في المساحة", "متوسط", dt)

            pw = safe_num(r.get("__040"))
            sw = safe_num(r.get("__041"))
            if pw is not None and pw > 20:
                add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "العمالة الثابتة", f"{pw:g}", "عدد عمالة ثابتة مرتفع جداً (> 20)", "متوسط", dt)
            if sw is not None and sw > 30:
                add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "العمالة الموسمية", f"{sw:g}", "عدد عمالة موسمية مرتفع جداً (> 30)", "متوسط", dt)

            if st_code == "-":
                q33 = safe_num(r.get("group_ut3rl41/__033"))
                rev35 = safe_num(r.get("group_ut3rl41/__035"))
                if q33 is not None and q33 > 50000:
                    add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "كمية الحصاد", f"{q33:g}", "كمية حصاد مبالغ فيها (> 50,000)", "عالي", dt)
                if rev35 is not None and rev35 > 50000000:
                    add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "عائد الحصاد", f"{rev35:g}", "مبلغ عائد ضخم جداً (> 50 مليون)", "عالي", dt)

        if st_code == "/":
            age = safe_num(r.get("beneficiary_info/age"))
            if age is not None and (age < 16 or age >= 100):
                add_alert("زراعي", AGRI_UID, r["_id"], dist, cons, stage, farmer, "العمر", f"{age:g}", "عمر غير منطقي (أقل من 16 أو 3 أرقام)", "متوسط", dt)

    for r in animal_rows:
        vs = (r.get("_validation_status") or {}).get("uid", "")
        if vs == "validation_status_not_approved":
            continue
        dc = str(r.get("consultant_info/district", ""))
        dist = DIST_MAP.get(dc, dc)
        cons = map_animal(dc, str(r.get("consultant_info/consultant_name", "")))
        nz = str(r.get("_7896", ""))
        stage = {"AUTOMA25TIC": "النزول 1", "AUTO5MATIC": "النزول 2", "AUTO98MATIC": "النزول 3"}.get(nz, "غير محدد")
        farmer = re.sub(r"\s+", " ", str(r.get("beneficiary_info/farmer_name", ""))).strip()
        dt = str(r.get("_submission_time", ""))[:10]

        check_farmer_name("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, dt)

        sb = safe_num(r.get("tasmeen_group/sheep_count_buy"))
        ss = safe_num(r.get("tarbiya_group/sheep_count_start"))
        if sb is not None and (sb < 5 or sb > 35):
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "أغنام التسمين (شراء)", f"{sb:g}", "عدد أغنام خارج النطاق (5–35)", "عالي", dt)
        if ss is not None and (ss < 5 or ss > 35):
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "أغنام التربية (بدء)", f"{ss:g}", "عدد أغنام خارج النطاق (5–35)", "عالي", dt)

        nb = safe_num(r.get("tarbiya_group/newborn_count"))
        if nb is not None and nb > 15:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "عدد المواليد", f"{nb:g}", "عدد مواليد غير منطقي (> 15)", "عالي", dt)

        dtas = safe_num(r.get("tasmeen_group/dead_sheep_tasmeen"))
        dtar = safe_num(r.get("tarbiya_group/dead_sheep_tarbiya"))
        if dtas is not None and dtas > 10:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "النفوق (تسمين)", f"{dtas:g}", "عدد نفوق مرتفع جداً (> 10)", "عالي", dt)
        if dtar is not None and dtar > 10:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "النفوق (تربية)", f"{dtar:g}", "عدد نفوق مرتفع جداً (> 10)", "عالي", dt)

        bp = safe_num(r.get("tasmeen_group/avg_buy_price"))
        sp = safe_num(r.get("tasmeen_group/avg_sell_price"))
        if bp is not None and bp > 0 and (bp < 20000 or bp > 500000):
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "متوسط سعر الشراء", f"{bp:g}", "سعر غير منطقي (خارج 20 ألف – 500 ألف)", "عالي", dt)
        if sp is not None and sp > 0 and (sp < 20000 or sp > 700000):
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "متوسط سعر البيع", f"{sp:g}", "سعر غير منطقي (خارج 20 ألف – 700 ألف)", "عالي", dt)

        milk = safe_num(r.get("tarbiya_group/milk_qty"))
        if milk is not None and milk > 200:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "كمية الحليب", f"{milk:g}", "كمية حليب مبالغ فيها (> 200)", "متوسط", dt)

        rb = safe_num(r.get("management_info/revenue_before"))
        ra = safe_num(r.get("management_info/revenue_after"))
        if rb is not None and rb > 50000000:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "الإيراد قبل التدخل", f"{rb:g}", "مبلغ مبالغ فيه (> 50 مليون)", "عالي", dt)
        if ra is not None and ra > 50000000:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "الإيراد بعد التدخل", f"{ra:g}", "مبلغ مبالغ فيه (> 50 مليون)", "عالي", dt)

        pw_a = safe_num(r.get("management_info/permanent_workers"))
        sw_a = safe_num(r.get("management_info/seasonal_workers"))
        if pw_a is not None and pw_a > 20:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "عمالة ثابتة", f"{pw_a:g}", "عدد عمالة ثابتة مرتفع جداً (> 20)", "متوسط", dt)
        if sw_a is not None and sw_a > 30:
            add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "عمالة موسمية", f"{sw_a:g}", "عدد عمالة موسمية مرتفع جداً (> 30)", "متوسط", dt)

        if nz == "AUTOMA25TIC":
            age = safe_num(r.get("beneficiary_info/age"))
            if age is not None and (age < 16 or age >= 100):
                add_alert("حيواني", ANIMAL_UID, r["_id"], dist, cons, stage, farmer, "العمر", f"{age:g}", "عمر غير منطقي (أقل من 16 أو 3 أرقام)", "متوسط", dt)

    yemen_tz = timezone(timedelta(hours=3))
    payload = {
        "generatedAt": datetime.now(yemen_tz).strftime("%Y-%m-%d %H:%M"),
        "totalAgri": len(agri_rows),
        "totalAnimal": len(animal_rows),
        "alerts": alerts,
    }
    with open("dqa_template.html", "r", encoding="utf-8") as f:
        tpl = f.read()
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(tpl.replace("__DQA_JSON__", json.dumps(payload, ensure_ascii=False, separators=(",", ":"))))
    print(f"Updated DQA index.html: {len(alerts)} alerts")


if __name__ == "__main__":
    main()
