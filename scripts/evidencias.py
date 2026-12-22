"""Filtra PSMs, distingue suporte direto de MS1 alinhado e verifica a atribuição taxonômica."""
import csv, gzip, json, re, sys, os, statistics, math, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
from datetime import datetime
from buscar import fasta, OUT

def seq(pep):
    return re.sub("[^A-Z]","",pep)

def il(pep):
    return pep.replace("I","L")

def group_id(names):
    return ";".join(sorted(x.split("|")[1] if "|" in x else x for x in names.split(";")))

def read(p):
    with open(p,encoding="utf-8") as f:yield from csv.DictReader(f,delimiter="\t")

def table(p,fields,rows):
    with open(p,"w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)

def median(v):
    return round(statistics.median(v),4) if v else "NA"

def process(name):
    directory=Path("resultados")/name
    dest=directory/"analise"
    dest.mkdir(exist_ok=True)
    settings=json.loads((directory/"results.json").read_text())
    inventory={Path(r["arquivo"]).stem+'.mzML':r for r in read("inventario_RAW.tsv")}
    files=[Path(x).name for x in settings["mzml_paths"]]
    if len(files)!=len(set(files)) or not set(files)<=set(inventory):raise ValueError("Manifesto inconsistente")
    rid={fn:inventory[fn]['replica_biologica']+"_"+inventory[fn]["sufixo_tecnico_original"] for fn in files}
    bio={fn:inventory[fn]['replica_biologica'] for fn in files}
    cond={fn:inventory[fn]['condicao'] for fn in files}
    entries={}
    libraries=defaultdict(list)
    for h,s in fasta(Path(settings["database"]["fasta"])):
        tag=h.split()[0]
        key=tag.split("|")[1] if "|" in tag else tag
        organism="contaminante" if tag.startswith("CONTAM_") else "SmR1" if " OX=757424 " in h else "planta"
        if key in entries: raise ValueError("Acesso duplicado: "+key)
        desc=h.split(" OS=")[0].split(" ",1)[-1]
        gene=re.search(r'\bGN=([^ ]+)',h)
        entries[key]=(organism, desc,gene[1] if gene else "")
        libraries[organism].append(il(s))
    altpath=Path("bancos/contraprova/UP000019116.fasta.gz")
    if hashlib.sha256(altpath.read_bytes()).hexdigest()!='3f4166ebb73fc3af27c3caee25a8dfd4bd700b9ab21dea0e8bfea6db48423192':
        raise ValueError("Versão do controle de trigo não confere")
    with gzip.open(altpath,"rt") as fb:
        wheat=il("#".join("".join(x.splitlines()[1:]) for x in fb.read().strip().split(">")[1:]))
    db={org:"#".join(values) for org,values in libraries.items()}
    del libraries
    @lru_cache(None)
    def classify(gid,p):
        taxa={entries[x][0] for x in gid.split(";")}
        if "contaminante" in taxa or p in db['contaminante']:return "contaminante"
        if "SmR1" in taxa:
            if "planta" in taxa or p in db["planta"]:return "compartilhado"
            if p in wheat:return "tambem_no_trigo"
            return "candidato_SmR1"
        if p in db["SmR1"]:return "compartilhado"
        return "planta"
    def descript(gid,i):
        return " / ".join(dict.fromkeys(entries[x][i] for x in gid.split(";") if entries[x][i]))
    qc=defaultdict(Counter)
    psms=defaultdict(list)
    accepted=defaultdict(set)
    peptides=defaultdict(set)
    error=defaultdict(list)
    pepgroup=defaultdict(set)
    markers=defaultdict(list)
    scans=set()
    for r in read(directory/"results.sage.tsv"):
        fn=r["filename"]
        if fn not in rid:raise ValueError(fn)
        qvalues=[float(r[k]) for k in ["spectrum_q","peptide_q","protein_q"]]
        if r['rank']!='1' or not all(math.isfinite(q) for q in qvalues):continue
        if r["label"]!='1':
            if qvalues[0]<=.01:qc[fn]["decoy_qpsm"]+=1
            continue
        if qvalues[0]<=.01:qc[fn]["psm"]+=1
        if max(qvalues)>.01:continue
        if (fn,r['scannr']) in scans:raise ValueError("Espectro repetido")
        scans.add((fn,r['scannr']))
        pep=r["peptide"]
        plain=seq(pep)
        backbone=il(plain)
        gid=group_id(r["proteins"])
        assignment=classify(gid,backbone)
        qc[fn][assignment]+=1
        qc[fn]["total"]+=1
        ppm=(float(r["expmass"])-float(r["calcmass"])-float(r["isotope_error"]))*1e6/float(r["calcmass"])
        error[fn].append(ppm)
        accepted[gid,pep].add(fn)
        peptides[gid].add(backbone)
        pepgroup[backbone].add(gid)
        fields=[rid[fn],cond[fn],bio[fn],r["scannr"].split('scan=')[-1],assignment,gid,
                plain,pep,r['charge'],round(float(r['rt']),3),round(ppm,3),*qvalues,
                r['matched_peaks'],descript(gid,2),descript(gid,1)]
        psms[gid].append(fields)
        for acc in gid.split(';'):
            if entries[acc][0]=='SmR1':markers[acc].append(fields)
    cols=['corrida','condicao','biologica','scan','atribuicao','grupo','sequencia','peptidoforma',
          'carga','rt_min','erro_ppm','q_psm','q_peptideo','q_conjunto','picos_correspondentes','genes','descricao']
    table(dest/'psm_filtrados.tsv',cols,(r for group in psms.values() for r in group))
    table(dest/'evidencias_bacterianas.tsv',cols,(r for group in psms.values() for r in group
                               if r[4] not in ['planta','contaminante']))
    conditions=['CN_B','SN_A','SNI_C']
    def markrow(acc):
        m=markers[acc]
        dr=[r for r in m if r[4]=='candidato_SmR1' and r[5]==acc]
        ns=[len({r[2] for r in dr if r[1]==k}) for k in conditions]
        counts=[len({il(r[6]) for r in dr if r[1]==k}) for k in conditions]
        paired=[len({r[2] for r in dr if r[1]==k and len({il(j[6]) for j in dr if j[2]==r[2]})>=2}) for k in conditions]
        return [acc,entries[acc][2],entries[acc][1],len(m),len(dr),*ns,*counts,*paired,",".join(sorted({r[6] for r in dr}))]
    markercols=["acesso","gene","descricao","psms_totais","psms_especificos"]+[tag+"_"+k for tag in ("bio","peptideos","bio_com_2_peptideos") for k in conditions]+["sequencias"]
    table(dest/'candidatos_SmR1.tsv',markercols,(markrow(acc) for acc in sorted(markers)))
    table(dest/'nitrogenase.tsv',markercols,(markrow(acc) for acc in ('D8IZK5','D8IZK4','D8IZK3')))
    qcols=['psm','decoy_qpsm','total','planta','contaminante','compartilhado','tambem_no_trigo','candidato_SmR1']
    rows=[]
    for fn in files:
        meta=json.loads((OUT/(Path(fn).stem+"-metadata.json")).read_text())
        md={d['name']:d['value'] for l in meta.values() for d in l}
        n2=int(md['Number of MS2 spectra'])
        stamp=datetime.strptime(md['Content Creation Date'],'%m/%d/%Y %H:%M:%S').isoformat()
        rows.append([rid[fn],bio[fn],cond[fn],fn,stamp,md.get("Vial",""),md["Thermo Scientific instrument model"],
           md.get('collision-induced dissociation','NA'),md["Number of MS1 spectra"],n2,
           *[qc[fn][k] for k in qcols],round(100*qc[fn]['total']/n2,3),median(error[fn]),
           median([abs(v) for v in error[fn]])])
    table(dest/"qc.tsv",['corrida','biologica','condicao','arquivo','data_instrumento','vial','instrumento','ativacao',
                        'ms1','ms2',*qcols,'pct_tres_filtros','mediana_ppm','mediana_abs_ppm'],rows)
    table(dest/'conjuntos.tsv',['grupo','genes','descricao','psms','sequencias_IL','atribuicoes'],
            ([gid,descript(gid,2),descript(gid,1),len(rr),len(peptides[gid]),';'.join(sorted({r[4] for r in rr}))]
             for gid,rr in psms.items()))
    direct=[]; aligned=[]
    for row in read(directory/'lfq.tsv'):
        if not float(row["q_value"])<=.01:continue
        pep=row['peptide']
        gid=group_id(row['proteins'])
        key=il(seq(pep))
        if (gid,pep) not in accepted or classify(gid,key)!='planta' or len(pepgroup[key])>1:continue
        vals=[]
        for fn in files:
            val=float(row[fn] or "nan")
            vals.append(val if val>0 and math.isfinite(val) else 'NA')
        aligned.append([gid,key,pep,*vals])
        direct.append([gid,key,pep,*[v if fn in accepted[gid,pep] else 'NA' for v,fn in zip(vals,files)]])
    for suffix,values in [('direta',direct),('alinhada',aligned)]:
        table(dest/f'lfq_{suffix}.tsv',['grupo','sequencia_IL','peptidoforma',*[rid[fn] for fn in files]],values)
    print(name,'PSMs',len(scans),'conjuntos',len(psms),'LFQ',len(direct), 'atribuições',sum(qc.values(),Counter()))

if __name__=="__main__":
    for name in sys.argv[1:]: process(name)
