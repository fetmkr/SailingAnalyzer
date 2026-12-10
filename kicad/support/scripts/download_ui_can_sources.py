from pathlib import Path
import urllib.request,concurrent.futures,subprocess,hashlib,json
root=Path(__file__).resolve().parents[2]/'support/sources/ui-can-2026-12-06'
root.mkdir(parents=True,exist_ok=True)
items={'TCA9535.pdf':'https://www.ti.com/lit/ds/symlink/tca9535.pdf',
 'ISO1042.pdf':'https://www.ti.com/lit/ds/symlink/iso1042.pdf',
 'ESP32-S3.pdf':'https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf',
 'R-78E-0.5.pdf':'https://recom-power.com/pdf/Innoline/R-78E-0.5.pdf',
 'SS14.pdf':'https://www.vishay.com/docs/88746/ss12.pdf',
 'SMBJ16CA.pdf':'https://www.vishay.com/docs/88392/smbj.pdf'}
def get(item):
 name,url=item;p=root/name
 if not p.exists():
  subprocess.run(['/usr/bin/curl','--fail','--location','--silent','--show-error','--max-time','45',url,'--output',str(p)],check=True)
 assert p.read_bytes().startswith(b'%PDF')
 subprocess.run(['pdftotext','-layout',str(p),str(p.with_suffix('.txt'))],check=True)
 return {'file':name,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:results=list(ex.map(get,items.items()))
results.append({'url':'https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf','access':'Read using web PDF tool; direct download HTTP403. Pin table p2, application Fig8 p7, package p8. No local PDF claimed.','notes':'PESD1CAN-source-notes.md'})
(root/'manifest.json').write_text(json.dumps(results,indent=2)+'\n')
print('Saved',len(items),'manufacturer PDFs; one additional manufacturer PDF read online only')
