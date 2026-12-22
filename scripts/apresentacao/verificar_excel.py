import json,sys,subprocess,zipfile,shutil,tempfile,math,xml.etree.ElementTree as E
from pathlib import Path
cache=Path('.cache/figuras')
book=Path('docs/downloads/Proteomica_CD104.xlsx')
index=Path(str(book)+'.inspect.ndjson')
if index.exists():index.replace(cache/'book.inspect.ndjson')
meta=json.loads((cache/'estrutura.json').read_text())
tools=Path(sys.argv[1])/'container_tools'
roles=[];options=[]
for r in meta:
    n=r['tab'];roles+=['--print-'+r['role'],n]
    options+=['--title',n+'!B2:'+r['col']+'2','--gutter',n+'!A']
for cmd in ['set_default_font','check_style','check_formulas','check_worksheet_order']:
    args=[sys.executable,'-B',str(tools/(cmd+'.py')),str(book)]
    if cmd in ['set_default_font','check_style']:args+=['--middle',*roles]
    if cmd=='check_style':args+=options
    c=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (cache/(cmd+'.txt')).write_text(c.stdout)
    print(cmd,c.returncode,c.stdout[:440],flush=True)
    if c.returncode:raise RuntimeError(cmd)
ns={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(book) as z:
    assert z.testzip() is None
    ss=[''.join(a.itertext()) for a in E.fromstring(z.read('xl/sharedStrings.xml'))]
    d=json.load(open('resultados/apresentacao/ampliado_final.json'))
    dr=json.load(open('resultados/apresentacao/sage_final.json'))
    for i,info in enumerate(meta,1):
        xml=E.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        if info['freeze']:
            pane=xml.find('.//x:pane',ns)
            assert int(pane.get('xSplit'))==info['freeze'] and int(pane.get('ySplit'))==6
            assert xml.find('.//x:tableParts',ns)!=None
        rows=xml.findall('.//x:sheetData/x:row',ns)
        def fetch(c):
            v=c.findtext('x:v',None,ns)
            return None if v==None else ss[int(v)] if c.get('t')=='s' else v if c.get('t')=='str' else float(v)
        if i<=15:
            g=json.load(open('resultados/apresentacao/ampliado_grupos.json'))
            items=[d['proteinas'],d['identidades'],d['intensidades'],d['evidencia'],d['sequencias'],d['mapa'],d['relativas'],d['contrastes'],dr['proteinas'],g['grupos'],g['classes'],*json.load(open('resultados/funcional/excel.json'))][i-1]
            actual={c.get('r'):fetch(c) for row in rows for c in row.findall('x:c',ns)}
            for number,values in enumerate(items,7):
                for k,v in enumerate(values):
                    addr=chr(66+k)+str(number)
                    y=actual.get(addr)
                    assert math.isclose(v,y,rel_tol=1e-9,abs_tol=1e-12) if isinstance(v,(int,float)) else v==y,(i,addr,v,y)
        print(i,info['tab'],'OK')

