#!/usr/bin/env python3
import csv, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from PIL import Image

S = Path(__file__).resolve().parents[1]

def wr(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

class TestAllocator(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); p = self.d; pref = "EP99"
        img = p / "imgs"; img.mkdir()
        reg = ["asset_id","visual_id","dhash","sha256","file","media_type","source_type","role","P","unit_id","status","used_in","sourcing_status","search_status","source_url","license","author","retrieved_at","lifecycle","entity_id"]
        rows=[]
        for i in range(1,5):
            f=img/f"a{i}.png"; Image.new("RGB",(320,180),(20*i,30,40)).save(f)
            rows.append({"asset_id":f"A{i}","visual_id":f"v{i}","dhash":"0"*16,"sha256":"","file":str(f.relative_to(p)),"media_type":"image","source_type":"search","role":"work","P":"P01","unit_id":f"U{i}","status":"approved","lifecycle":"available","entity_id":""})
        wr(p/f"{pref}_asset_registry.csv",reg,rows)
        wr(p/f"{pref}_entity_occurrence.csv",["sentence_id","P","entity","entity_type","mention_type","matched_alias","required","first_appearance","visual_required","person_plate_status"],[])
        unit_fields=["unit_id","P","sentence_ids","concept","visible_proxy","shot_brief","repeat_of","variation_axes","concept_class","proxy_class","proxy_object","proxy_basis","symbolic_level","adult_non_explicit","carrier"]
        ur=[]
        for i in range(1,5):
            ur.append({"unit_id":f"U{i}","P":"P01","sentence_ids":f"P01-S0{i}","concept":"c","visible_proxy":"v","shot_brief":"静态肖像" if i==1 else "s","repeat_of":"","variation_axes":"","concept_class":"arrogance","proxy_class":"real_asset","proxy_object":"o","proxy_basis":"b","symbolic_level":"low","adult_non_explicit":"true","carrier":"archive photo"})
        wr(p/f"{pref}_visual_units.csv",unit_fields,ur)
        ents=[{"entity_id":"E001","status":"verified_identity"}]
        wr(p/f"{pref}_entity_register.csv",["entity_id","status"],ents)
        timing={"sentences":[]}
        for i in range(1,5):
            timing["sentences"].append({"sentence_id":f"P01-S0{i}","P":"P01","t_in":(i-1)*5,"t_out":i*5})
        (p/f"{pref}_sentence_timing.json").write_text(json.dumps(timing),encoding="utf-8")
        wr(p/f"{pref}_production_plan.csv",["P","duration"],[{"P":"P01","duration":"20"}])
        self.pref=pref; self.p=p

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_plan_finalize(self):
        cmd=[sys.executable,str(S/"scripts/assign_assets.py"),str(self.p),self.pref,"--phase","plan"]
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace")
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        pre=list(csv.DictReader(open(self.p/f"{self.pref}_pre_shot_plan.csv",encoding="utf-8-sig")))
        i2v=list(csv.DictReader(open(self.p/f"{self.pref}_i2v_plan.csv",encoding="utf-8-sig")))
        self.assertEqual(len(pre),4); self.assertEqual(len(i2v),1)
        self.assertTrue(pre[0]["first_frame_asset"])
        self.assertEqual(pre[0]["asset_type"],"i2v")
        # D1/D2 fixtures: plate/motion and delivery mirror
        wr(self.p/f"{self.pref}_plate_meta.csv",["placement_id","plate_person","plate_person_verified"],
           [{"placement_id":"PL_P01_01","plate_person":"E001","plate_person_verified":"true"}])
        reg=list(csv.DictReader(open(self.p/f"{self.pref}_asset_registry.csv",encoding="utf-8-sig")))
        frame=[x for x in reg if x["role"]=="i2v_frame"]
        self.assertEqual(len(frame),1)
        clip=self.p/"Agent_Work/shot_plan/i2v"/f"{self.pref}_I2V_P01_01.mp4"
        clip.parent.mkdir(parents=True,exist_ok=True); clip.write_bytes(b"x"*60000)
        r=subprocess.run([sys.executable,str(S/"scripts/assign_assets.py"),str(self.p),self.pref,"--phase","finalize"],capture_output=True,text=True,encoding="utf-8",errors="replace")
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        shot=list(csv.DictReader(open(self.p/f"{self.pref}_shot_plan.csv",encoding="utf-8-sig")))
        self.assertEqual(len(shot),4); self.assertEqual(shot[0]["asset_id"],"I2V_P01_01")
        self.assertEqual(shot[0]["plate_person"],"E001")
        self.assertEqual(shot[0]["motion"],"静态肖像")
        self.assertEqual(shot[0]["trim_out"],"6.00")
        manifest=list(csv.DictReader(open(self.p/f"{self.pref}_media_manifest.csv",encoding="utf-8-sig")))
        self.assertTrue(manifest and all(x["match"]=="true" for x in manifest), manifest)
        r=subprocess.run([sys.executable,str(S/"scripts/validate_shot_plan.py"),str(self.p),self.pref],capture_output=True,text=True,encoding="utf-8",errors="replace")
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

    def test_card_person_binding(self):
        p=self.p; pref=self.pref
        reg=list(csv.DictReader(open(p/f"{pref}_asset_registry.csv",encoding="utf-8-sig")))
        fields=list(reg[0].keys())
        if "entity_id" not in fields: fields.append("entity_id")
        img=p/"imgs"; Image.new("RGB",(320,180),(9,9,9)).save(img/"person.png"); Image.new("RGB",(320,180),(7,7,7)).save(img/"card.png")
        person={k:"" for k in fields}; person.update({"asset_id":"EP99_ENT_E001","visual_id":"p1","dhash":"0"*16,"file":"imgs/person.png","media_type":"image","source_type":"search","role":"person","P":"P01","unit_id":"U1","status":"approved","lifecycle":"available","entity_id":"E001"})
        card={k:"" for k in fields}; card.update({"asset_id":"card_EC01","visual_id":"c1","dhash":"0"*16,"file":"imgs/card.png","media_type":"image","source_type":"api","role":"data_card","P":"P01","unit_id":"U2","status":"approved","lifecycle":"available"})
        reg += [person,card]; wr(p/f"{pref}_asset_registry.csv",fields,reg)
        wr(p/f"{pref}_entity_register.csv",["entity_id","status","verified_asset_ids"],[{"entity_id":"E001","status":"verified_identity","verified_asset_ids":"EP99_ENT_E001"}])
        wr(p/f"{pref}_entity_occurrence.csv",["sentence_id","entity","entity_type","first_appearance","visual_required"],[{"sentence_id":"P01-S01","entity":"E001","entity_type":"PERSON","first_appearance":"true","visual_required":"true"}])
        r=subprocess.run([sys.executable,str(S/"scripts/assign_assets.py"),str(p),pref,"--phase","plan"],capture_output=True,text=True,encoding="utf-8",errors="replace")
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        pre=list(csv.DictReader(open(p/f"{pref}_pre_shot_plan.csv",encoding="utf-8-sig")))
        by={x["unit_id"]:x for x in pre}
        self.assertEqual(by["U1"]["asset_id"],"EP99_ENT_E001")
        self.assertEqual(by["U2"]["asset_id"],"card_EC01")
        i2v=list(csv.DictReader(open(p/f"{pref}_i2v_plan.csv",encoding="utf-8-sig")))
        self.assertNotIn("U1",{x["unit_id"] for x in i2v})
        self.assertNotIn("U2",{x["unit_id"] for x in i2v})

    def test_migrate_roles(self):
        p = self.p / "roles.csv"
        wr(p, ["asset_id", "role"], [{"asset_id": "a", "role": "broll"}, {"asset_id": "b", "role": "i2v_source"}])
        r = subprocess.run([sys.executable, str(S/"scripts/migrate_roles.py"), str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout+r.stderr)
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        self.assertEqual(rows[0]["role"], "concept")
        self.assertEqual(rows[1]["role"], "i2v_frame")

if __name__ == "__main__":
    unittest.main()
