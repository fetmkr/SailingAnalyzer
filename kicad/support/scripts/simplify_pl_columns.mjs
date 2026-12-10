import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer',dir=root+'/kicad/support/reports/pl-columns-20261208';
const data=JSON.parse(await fs.readFile(dir+'/before-data.json','utf8'));
const saved=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx';
const verify=process.argv[2]==='verify';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(verify?saved:dir+'/before.xlsx'));
const headers=['부품 / 참조번호','구매 품번','패키지 / 크기 (mm)','수량\n개 / 1장','장착 조건','구매 링크','JLC 재고\n개','비고'];
const widths=[36,34,34,10,35,14,13,62];
const variants={'공통':'공통','경기정 / 배터리 계통':'경기정 배터리용','코치보트 / NMEA':'코치보트 NMEA용','공통 / GNSS 도터':'GNSS 보드','공통 / 화면·Grove 선택':'화면 / Grove 확장용','기존 USB/RF 전단 / 전환 검토':'USB-C 전환 전 기존 회로'};
function clean(s){return String(s??'').replaceAll('DNP','평소 미장착').replaceAll('CAD 기본','현재 장착').replaceAll('SKU','주문 품번').replaceAll('MPN','품번').replaceAll('주문 주문 품번','주문 품번').replaceAll('기본 평소 미장착','평소 미장착').replaceAll('평소 미장착 선택','선택 시 장착');}
function condition(r){
 if(r.nobuy===r.total)return '구매하지 않음\n시험패드 / 제외 자리';
 const groups=r.member_groups,vs=[...new Set(groups.map(g=>g.variant))];
 let v=vs.length===1?variants[vs[0]]:vs.map(x=>variants[x]+': '+groups.filter(g=>g.variant===x).map(g=>g.refs).join(', ')).join('\n');
 if(r.optional)v+='\n'+(r.base?`${r.base}개 장착, ${r.optional}개는 선택 시 장착`:`평소 미장착, 선택 시 ${r.optional}개`);
 return v;
}
function size(r){
 if(r.nobuy===r.total)return 'PCB 자체 패드';
 const [x,y,z]=r.size;const shape=x==null?'치수 확인 필요':y==null?`Ø${x}${z==null?'':` × 높이 ${z}`}`:`${x} × ${y}${z==null?'':` × ${z}`}`;
 return r.package+'\n'+shape+(z==null&&x!=null?' (높이 미확인)':'')+'\n'+r.basis;
}
if(!verify){
 const meta={headers,rows:{},links:[],formulas:[]};
 for(const [b,name] of [['main','메인 PL'],['gnss','GNSS PL']]){
  const sh=wb.worksheets.getItem(name),rows=data.boards[b],end=rows.length+10;
  for(const t of [...sh.tables.items])t.delete();
  sh.getUsedRange().unmerge();sh.getUsedRange().clear({applyTo:'all'});
  sh.getRange(`A1:I${end}`).format.font={name:'Helvetica Neue',size:10,color:'#222222'};
  sh.getRange(`B1:I${end}`).format.verticalAlignment='center';sh.getRange(`B1:I${end}`).format.wrapText=true;
  sh.getRange('A:A').format.columnWidth=2.83203125;
  widths.forEach((w,i)=>sh.getRange(`${String.fromCharCode(66+i)}:${String.fromCharCode(66+i)}`).format.columnWidth=w);
  sh.showGridLines=false;sh.getRange('B2').values=[[b==='main'?'메인 보드 부품표':'GNSS 보드 부품표']];sh.getRange('B2:I2').format.borders={bottom:{style:'thin',color:'#9CAAB5'}};
  sh.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#233B50'};sh.getRange('B2:I2').format.rowHeight=24;sh.getRange('B3').values=[[name]];
  for(const [n,s]of [[5,'수량은 보드 1장에 있는 부품 자리 수입니다. 선택 부품도 포함하므로 장착 조건을 함께 확인합니다.'],[6,'경기정은 배터리 부품, 코치보트는 NMEA 부품을 장착합니다. 두 구성을 모두 구매하는 수량이 아닙니다.'],[7,'JLC 재고: 2026-12-08 17:43–17:49 KST. 숫자를 누르면 상세 페이지가 열립니다. 빈칸은 미조회입니다.']]){sh.getRange(`B${n}:I${n}`).merge();sh.getRange(`B${n}`).values=[[s]];sh.getRange(`B${n}:I${n}`).format.rowHeight=18;}
  sh.getRange('B10:I10').values=[headers];sh.getRange('B10:I10').format.fill='#F2F2F2';sh.getRange('B10:I10').format.font={name:'Helvetica Neue',size:10,bold:true,color:'#233B50'};sh.getRange('B10:I10').format.horizontalAlignment='center';sh.getRange('B10:I10').format.rowHeight=30;
  const vals=rows.map((r,i)=>{
   const n=i+11,e=r.jlc,non=r.nobuy===r.total;
   const manufacturer=r.manufacturer&&r.manufacturer!=='미선정'?r.manufacturer:'';
   const buy=non?'구매 불필요':clean(r.buy_mpn)+(manufacturer?'\n'+manufacturer:'');
   let note=clean(r.notes);if(r.status!=='CAD 품번 기재'&&!non)note=clean(r.status)+'\n'+note;
   if(e?.code){
    let route=e.route==='stock'?'JLC 재고 구매':e.route==='preorder'?'JLC 선주문 필요':'JLC에 부품을 직접 제공해야 함';
    if(e.minimum>1)route+=` / 최소 ${e.minimum}개`;
    if(e.lead_days)route+=` / 예상 ${e.lead_days}일`;
    note=route+'\n'+note+(e.note?'\n'+clean(e.note):'');
   }else if(!non)note+='\n품번 선정 후 JLC 재고 조회';
   const v=[clean(r.value)+'\n'+r.refs,buy,size(r),r.total-r.nobuy,condition(r),r.buy_label||null,e?.code?e.stock:null,note];
   for(const [cell,url]of [['D',r.source],['G',r.buy_url],['H',e?.url]])if(url)meta.links.push({sheet:name,cell:cell+n,url});
   return v;
  });
  sh.getRange(`B11:I${end}`).values=vals;sh.getRange(`B11:I${end}`).format.borders={insideHorizontal:{style:'thin',color:'#E3E7EB'}};
  for(const c of ['E','H']){sh.getRange(`${c}11:${c}${end}`).setNumberFormat('#,##0');sh.getRange(`${c}11:${c}${end}`).format.horizontalAlignment='right';}
  for(const link of meta.links.filter(l=>l.sheet===name))sh.getRange(link.cell).format.font={name:'Helvetica Neue',size:10,color:'#006B82',underline:'single'};
  for(let i=0;i<rows.length;i++){
   const lines=vals[i].reduce((m,v,j)=>Math.max(m,String(v??'').split('\n').reduce((n,s)=>n+Math.max(1,Math.ceil([...s].reduce((a,c)=>a+(c.charCodeAt(0)>255?1.9:1),0)/(widths[j]-2))),0)),1);
   sh.getRange(`B${i+11}:I${i+11}`).format.rowHeight=lines*13.5+8;
   const route=rows[i].jlc?.route;sh.getRange(`H${i+11}`).format.fill=route==='stock'?'#EAF3EC':route==='preorder'?'#FFF2CC':route==='consign'?'#FBE9E7':'#F2F2F2';
   if(rows[i].nobuy===rows[i].total)sh.getRange(`B${i+11}:I${i+11}`).format.fill='#F2F2F2';
  }
  sh.freezePanes.unfreeze();sh.freezePanes.freezeRows(10);sh.freezePanes.freezeColumns(2);
  sh.tables.add(`B10:I${end}`,true,b==='main'?'mainParts':'gnssParts');meta.rows[name]=vals;
 }
 const cover=wb.worksheets.getItem('구매 검토');cover.getRange('B6:H18').unmerge();cover.getRange('B6:H18').clear({applyTo:'all'});
 cover.getRange('B6:H18').format.font={name:'Helvetica Neue',size:10,color:'#222222'};cover.getRange('B6:H18').format.rowHeight=18;
 for(const [row,text] of [[6,'메인 PL과 GNSS PL을 각각 8개 열로 정리했습니다.'],[8,'수량: 보드 1장에 있는 부품 자리 수. 선택 부품도 포함합니다.'],[9,'장착 조건: 경기정용 / 코치보트용 / 선택 시 장착 여부를 확인합니다.'],[11,'예: 수량 7개, 장착 조건 “2개 장착, 5개는 선택 시 장착”.'],[13,'경기정은 배터리 부품을, 코치보트는 NMEA 부품을 장착합니다.'],[14,'두 구성을 모두 합쳐 주문하는 수량은 아닙니다.'],[16,'JLC 재고 숫자를 누르면 부품 페이지가 열립니다. 빈칸은 품번 미정 등으로 미조회입니다.'],[17,'패키지 / 크기를 누르면 제조사 자료가 열립니다. 치수와 높이 확인 상태는 그대로 남겼습니다.']]){cover.getRange(`B${row}:H${row}`).merge();cover.getRange(`B${row}`).values=[[text]];}
 cover.getRange('B34').values=[['메인 PL / GNSS PL: 부품, 품번, 크기, 수량, 장착 조건, 구매 링크, JLC 재고, 비고']];
 for(const row of [21,29]){const vals=cover.getRange(`B${row}:G${row}`).values;cover.getRange(`B${row}:G${row}`).values=vals.map(r=>r.map(v=>typeof v==='string'?clean(v).replaceAll('미기재','확인 필요'):v));}
 wb.recalculate();await (await SpreadsheetFile.exportXlsx(wb)).save(dir+'/artifact-draft.xlsx');await fs.writeFile(dir+'/cells.json',JSON.stringify(meta,null,2));console.log('8-column PL draft authored');
}else{
 const meta=JSON.parse(await fs.readFile(dir+'/cells.json','utf8'));const checks=[];
 for(const [b,name]of [['main','메인 PL'],['gnss','GNSS PL']]){
  const rows=data.boards[b],sh=wb.worksheets.getItem(name),actual=sh.getRange(`B11:I${rows.length+10}`).values;
  if(JSON.stringify(actual)!==JSON.stringify(meta.rows[name]))throw Error('Saved values differ '+name);
  if(sh.getRange('B10:I10').values[0].join('|')!==headers.join('|'))throw Error('Headers differ');
  checks.push({board:b,rows:rows.length,columns:8,quantity:actual.reduce((s,r)=>s+r[3],0),source_quantity:rows.reduce((s,r)=>s+r.total-r.nobuy,0)});
 }
 for(const [sheetName,range,suffix]of [['메인 PL','B10:I14','main'],['메인 PL','B48:I50','quantity'],['GNSS PL','B15:I19','gnss'],['구매 검토','B2:H18','overview']]){
  const p=await wb.render({sheetName,range,scale:1,format:'png'});await fs.writeFile(dir+'/'+suffix+'.png',new Uint8Array(await p.arrayBuffer()));
 }
 await fs.writeFile(dir+'/saved-import-verification.json',JSON.stringify({checks,stock_values_and_types:'unchanged',quantity_scope:'board positions including optional; nonpurchase excluded',edit_scope:'3 affected sheets; 2 comparison/harness sheets preserved'},null,2));console.log(JSON.stringify(checks));
}
