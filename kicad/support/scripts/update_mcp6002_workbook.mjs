import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const tmp='/tmp/sailing-mcp6002-20261207';
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/mcp6002-before/'+rel));
if(process.argv[2]==='help') {
 console.log(wb.help('range.hyperlink',{include:'index,examples,notes'}));
} else {
 const m=JSON.parse(await fs.readFile(root+'/kicad/support/reports/module-pinmap.json','utf8'));
 const parts=wb.worksheets.getItem('부품 목록');const edits=[];
 const put=(s,a,v)=>{s.getRange(a).values=[[v]];edits.push([s.name,a,v]);};
 const row=['배터리 ADC 버퍼','MCP6002T-I/SN',1,'U402','회로 반영','A→GPIO1, B예비→TP401. 3.3V, 경기정만 실장. SOIC8은 설계 선택'];
 parts.tables.getItem('PartsList').rows.add(null,[row]);
 parts.getRange('B31:G31').copyFrom(parts.getRange('B30:G30'),'all');
 parts.getRange('B31:G31').values=[row];
 for(let i=0;i<row.length;i++)edits.push([parts.name,String.fromCharCode(66+i)+'31',row[i]]);
 parts.getRange('B31:G31').format.rowHeight=14;
 parts.getRange('B31:G31').format.wrapText=true;
 parts.getRange('B55:G55').copyFrom(parts.getRange('B33:G33'),'all');put(parts,'B55','배터리 ADC · MCP6002');parts.getRange('B55:G55').format.rowHeight=14;
 const notes=[
 ['측정 연결','VBAT_PROT → Q401/Q402 차단 회로 → 330k/100k 0.1% → MCP6002 A → 1kΩ → GPIO1/ADC1_CH0. ADC측100nF.'],
 ['환산·설정','Vbat=4.3×Vadc. 배터리4.2V에서 약0.977V. 새 PCB: 2.5dB 감쇠·ADC 보정·평균화·정착 후10ms 대기. 기존 개발보드 설정0.6은 보존.'],
 ['예비 B채널','R411 0Ω으로 분압 입력을 정의한 팔로어. 출력은 TP401. GPIO9/ADC1_CH8은 NC로 유지하며 다른 용도로 사용 시 R411 입력을 변경.'],
 ['소비·검증','MCP6002 두 채널 IQ 전형 합계200µA(데이터시트 시험 조건). 전원OFF 입력 차단 포함. 기동·차단 과도파형, 출력 안정성·정확도는 실물 검증 필요.'],
 ['제조사 근거','Microchip DS20001733L p13–15 회로, p33 SOIC8 권장랜드. 자세한 근거와 KLC 예외: kicad/support/docs/support-circuits.md.']
 ];
 for(let i=0;i<notes.length;i++){
  const r=56+i;parts.getRange(`B${r}:G${r}`).copyFrom(parts.getRange('B38:G38'),'all');
  put(parts,`B${r}`,notes[i][0]);put(parts,`C${r}`,notes[i][1]);
  parts.getRange(`B${r}:G${r}`).format.rowHeight=14;
 }
 const gpio=wb.worksheets.getItem('ESP32 GPIO');
 for(const g of [1,9]){
  const i=m.gpio_rows.findIndex(r=>r.gpio===g);put(gpio,`H${9+i}`,m.gpio_rows[i].note);
  gpio.getRange(`B${9+i}:H${9+i}`).format.rowHeight=14;
 }
 const pads=wb.worksheets.getItem('RAK3112 패드');
 for(const p of [26,28]){put(pads,`E${8+p}`,m.module_pad_rows[p-1][3]);pads.getRange(`B${8+p}:E${8+p}`).format.rowHeight=14;}
 wb.recalculate();
 console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
 for(const [sheetName,range,name] of [['부품 목록','B27:G33','parts'],['부품 목록','B55:G60','adc-notes'],['ESP32 GPIO','B9:H19','gpio'],['RAK3112 패드','B32:E37','pads']]){
  const blob=await wb.render({sheetName,range,scale:1.5,format:'png'});await fs.writeFile(`${tmp}/${name}.png`,new Uint8Array(await blob.arrayBuffer()));
 }
 await (await SpreadsheetFile.exportXlsx(wb)).save(tmp+'/updated.xlsx');
 await fs.writeFile(tmp+'/expected-cell-edits.json',JSON.stringify({edits,newRange:'부품 목록!B55:G60'},null,2));
 console.log('Workbook saved for verification');
}
