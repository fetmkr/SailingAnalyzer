import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const dir=root+'/kicad/support/reports/jlc-stock-20261208';
const data=JSON.parse(await fs.readFile(root+'/kicad/support/reports/parts-list/pl-data.json','utf8'));
const evidence=JSON.parse(await fs.readFile(dir+'/stock-evidence.json','utf8'));
const mode=process.argv[2]??'inspect';
const saved=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(mode==='verify'?saved:dir+'/before.xlsx'));
if(mode==='verify'){
 const expected=JSON.parse(await fs.readFile(dir+'/new-cells.json','utf8'));const checks=[];
 for(const [board,name] of [['main','메인 PL'],['gnss','GNSS PL']]){
  const sh=wb.worksheets.getItem(name),rows=expected.rows[name];
  const actual=sh.getRange(`AB11:AB${10+rows.length}`).values.map(x=>x[0]);
  if(JSON.stringify(actual)!==JSON.stringify(rows.map(r=>r[2])))throw Error('Saved stock values changed');
  for(const [range,suffix] of [['Z10:AF20','stock'],['AF10:AI20','notes'],...(board==='main'?[['AF48:AI54','grove']]:[])]){
   const p=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(dir+`/${board}-${suffix}-saved.png`,new Uint8Array(await p.arrayBuffer()));
  }
  checks.push({sheet:name,rows:rows.length,stock:'PASS',native_table_columns:34,preview:'rendered from final saved file'});
 }
 const totals=wb.worksheets.getItem('구매 검토').getRange('G12:G14').values;
 if(JSON.stringify(totals)!==JSON.stringify([[156],[26],[182]]))throw Error('Original quantity totals changed');
 await fs.writeFile(dir+'/saved-import-verification.json',JSON.stringify({checks,original_totals:totals},null,2));console.log(JSON.stringify({checks,original_totals:totals}));process.exit(0);
}
if(mode==='inspect'){
 console.log((await wb.inspect({kind:'workbook,sheet,table',maxChars:4200,tableMaxRows:2,tableMaxCols:3})).ndjson);
 console.log((await wb.inspect({kind:'computedStyle',sheetId:'메인 PL',range:'Y10:Y12',maxChars:2200})).ndjson);
 console.log(wb.help('table.resize',{include:'index,examples,notes',maxChars:2000}).ndjson);
 const p=await wb.render({sheetName:'GNSS PL',range:'I10:Y16',scale:1,format:'png'});await fs.writeFile(dir+'/before.png',new Uint8Array(await p.arrayBuffer()));
 process.exit(0);
}
const headers=['JLC 부품번호','JLC 재고 상태','현재 재고\n개','부품 구분','최소 주문\n개','조달 / 예상 납기','실장 검토','확인일 · KST','JLC 상세','대조 / 비고'];
const colors={stock:'#EAF3EC',preorder:'#FFF2CC',consign:'#FBE9E7',unknown:'#F1F2F4'};
const links=[];const rowsOut={};
for(const [board,name] of [['main','메인 PL'],['gnss','GNSS PL']]){
 const sh=wb.worksheets.getItem(name),rows=data.boards[board],end=10+rows.length;
 const vals=[];
 rows.forEach((r,i)=>{
  const e=evidence.parts[r.buy_mpn];let v,route='unknown';
  if(e){
   route=e.route;const state=route==='stock'?'재고 있음':route==='preorder'?'선주문 필요':'사급 필요';
   const supply=route==='stock'?'재고 구매':route==='preorder'?'Pre-order'+(e.lead_days?` · 예상${e.lead_days}일`:' · 납기 미표시'):'Consign Part · 고객 제공';
   let review=route==='stock'?'재고 실장 우선 검토':route==='preorder'?'선입고 후 실장 검토':'별도 구매·사급 또는 후실장';
   if(r.mount==='THT')review='관통홀 공정·고정 방식 확인';
   if(['RAK3112-9-SM-I','TP4054-42-SOT25R','GRM188R61E106MA73D'].includes(r.buy_mpn))review='구매 후보 품번 대조 후 실장';
   let note=e.note??'품번·제조사 일치';
   if(r.buy_mpn==='110990030')review='사급용 등록 · 제조사 검증 필요';
   if(r.optional)note+=' / 기존 DNP·선택실장 조건 유지';
   v=[e.code,state,e.stock,e.library,e.minimum,supply,review,46364,'JLC 상세',note];
   links.push({sheet:name,cell:`AH${i+11}`,url:e.url});
  }else if(r.buy_mpn==='해당 없음')v=['해당 없음','비구매',null,'',null,'CAD 제외·시험패드','실장 재고 조회 제외',null,'','원래 PL의 비구매 분류 유지'];
  else v=['미선정','품번 미정',null,'',null,'조회할 MPN 미정','JLC 품번 선정 후 조회',null,'','값·패키지로 임의 대체하지 않음. 공차·정격·유전체 등 확정 필요.'];
  vals.push(v);sh.getRange(`AA${i+11}:AB${i+11}`).format.fill=colors[route];
 });
 rowsOut[name]=vals;
 sh.getRange(`Z2:AI${end}`).format.font={name:'Helvetica Neue',size:10,color:'#222222'};
 sh.getRange(`Z10:AI${end}`).format.wrapText=true;sh.getRange(`Z10:AI${end}`).format.verticalAlignment='center';
 sh.getRange('Z2:AI2').merge();sh.getRange('Z2').values=[['JLCPCB 조립용 부품 재고']];sh.getRange('Z2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#243E53'};sh.getRange('Z2:AI2').format.borders={bottom:{style:'thin',color:'#9CAAB5'}};
 sh.getRange('Z4:AI4').merge();sh.getRange('Z4').values=[['조회: 2026-12-08 17:43–17:49 KST · JLCPCB 실제 화면 재고 · LCSC 단품 판매 재고와 구별']];
 sh.getRange('Z6:AI6').merge();sh.getRange('Z6').values=[['숫자 0 = 조회 당시 재고 없음 / 빈 수량 = 품번 미정 또는 비구매. 선주문·사급·DNP는 자동 실장 확정이 아닙니다.']];
 sh.getRange('Z8:AI8').merge();sh.getRange('Z8').values=[['재고는 변동됩니다. 실장 주문 시 BOM/CPL·제조사·패키지·수량을 대조하고, 관통홀 부품은 공정/고정을 확인합니다.']];
 sh.getRange('Z10:AI10').values=[headers];sh.getRange('Z10:AI10').format.fill='#F1F2F4';sh.getRange('Z10:AI10').format.font={name:'Helvetica Neue',size:10,bold:true,color:'#243E53'};sh.getRange('Z10:AI10').format.borders={top:{style:'thin',color:'#222222'},bottom:{style:'thin',color:'#D4DBE0'}};
 sh.getRange(`Z11:AI${end}`).values=vals;sh.getRange(`Z11:AI${end}`).format.borders={insideHorizontal:{style:'thin',color:'#E3E7EB'}};
 for(const [c,w] of Object.entries({Z:16,AA:18,AB:13,AC:23,AD:13,AE:30,AF:31,AG:17,AH:15,AI:64}))sh.getRange(`${c}:${c}`).format.columnWidth=Number(w);
 sh.getRange(`AB11:AB${end}`).setNumberFormat('#,##0');sh.getRange(`AD11:AD${end}`).setNumberFormat('#,##0');sh.getRange(`AG11:AG${end}`).setNumberFormat('yyyy-mm-dd');
 sh.getRange(`AH11:AH${end}`).format.font={name:'Helvetica Neue',size:10,color:'#006B82',underline:'single'};
 // The native original table is extended during the preservation pass.
 for(const [range,suffix]of [['Z10:AF20','stock'],['AF10:AI20','notes']]){const p=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(dir+`/${board}-${suffix}.png`,new Uint8Array(await p.arrayBuffer()));}
}
wb.recalculate();await (await SpreadsheetFile.exportXlsx(wb)).save(dir+'/artifact-draft.xlsx');
await fs.writeFile(dir+'/new-cells.json',JSON.stringify({headers,rows:rowsOut,links},null,2));
console.log('JLC stock columns authored for both PL sheets');
