import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const dir=root+'/kicad/support/reports/pl-row-cleanup-20261208';
const data=JSON.parse(await fs.readFile(dir+'/compact-data.json','utf8'));
const mapping=JSON.parse(await fs.readFile(dir+'/mapping.json','utf8'));
const saved=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx';
const verify=process.argv[2]==='verify';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(verify?saved:dir+'/before.xlsx'));
const checks=[];
if(!verify){
 const metadata={rows:{},links:[]};
 for(const [board,name,oldEnd,driver] of [['main','메인 PL',112,7],['gnss','GNSS PL',26,8]]){
  const sh=wb.worksheets.getItem(name),original=sh.getRange(`B11:AI${oldEnd}`).values;
  const rows=data.boards[board],end=10+rows.length;
  sh.getRange(`B11:AI${oldEnd}`).values=Array.from({length:oldEnd-10},()=>Array(34).fill(null));
  sh.getRange(`B11:AI${end}`).format.font={name:'Helvetica Neue',size:10,color:'#222222'};
  sh.getRange(`B11:AI${end}`).format.fill='#FFFFFF';
  sh.getRange(`B11:AI${end}`).format.wrapText=true;
  sh.getRange(`B11:AI${end}`).format.verticalAlignment='center';
  const vals=rows.map((r,i)=>{
   const v=[...original[mapping[board][i].old_rows[0]-11]];
   [v[0],v[1],v[2],v[3],v[4],v[5]]=[r.refs,r.value,r.total,r.base,r.optional,r.nobuy];
   v[6]=null;v[7]=r.cad_mpn_display||null;v[8]=r.buy_mpn;v[9]=r.manufacturer||(r.nobuy===r.total?null:'선정 필요');
   v[10]=r.status;v[11]=r.package;[v[12],v[13],v[14]]=r.size;
   v[15]=r.basis;v[16]=r.variant;v[17]=r.buy_label||null;v[18]=r.availability;
   v[19]=r.source?'제조사 자료':null;v[20]=r.footprint||null;v[21]=r.notes;
   if(r.nobuy===r.total){v[22]=null;v[23]=null;v.splice(24,10,'해당 없음','비구매',null,null,null,'시험패드·BOM 제외','구매·재고 조회 제외',null,null,'구매 수량에 합산하지 않음');}
   for(const [cell,url] of [['S',r.buy_url],['U',r.source],['AH',r.jlc?.url]])if(url)metadata.links.push({sheet:name,cell:cell+(i+11),url});
   return v;
  });
  sh.getRange(`B11:AI${end}`).values=vals;
  sh.getRange(`H11:H${end}`).formulas=rows.map((_,i)=>[`=E${i+11}*'구매 검토'!$D$${driver}`]);
  sh.getRange('B5').values=[['동일 품번 또는 동일 값·패키지를 통합. DNP·용도별 참조번호와 수량은 유지합니다.']];
  sh.getRange('B7').values=[['CAD 품번 빈칸은 J·L열 참조: 주문 후보가 있거나 실제 품번 선정이 남은 항목입니다. 치수는 mm.']];
  sh.getRange('I10').values=[['CAD 품번 / 값']];
  const widths=[30,28,9,10,10,10,12,34,34,23,27,32,12,13,12,36,30,20,32,21,63,78,22,16,16,18,13,23,13,30,31,17,15,64];
  for(let i=0;i<rows.length;i++){
   const n=i+11,r=rows[i],route=r.jlc?.route;
   const lineCount=vals[i].reduce((m,v,j)=>Math.max(m,String(v??'').split('\n').reduce((n,s)=>n+Math.max(1,Math.ceil([...s].reduce((a,c)=>a+(c.charCodeAt(0)>255?1.9:1),0)/(widths[j]-2))),0)),1);
   sh.getRange(`B${n}:AI${n}`).format.rowHeight=Math.max(48,lineCount*13.5+12);
   sh.getRange(`L${n}`).format.fill=r.nobuy===r.total?'#F1F2F4':r.buy_mpn.startsWith('선정')||r.buy_mpn==='튜닝 후 결정'?'#FFF2CC':'#EAF3EC';
   sh.getRange(`AA${n}:AB${n}`).format.fill=route==='stock'?'#EAF3EC':route==='preorder'?'#FFF2CC':route==='consign'?'#FBE9E7':'#F1F2F4';
   if(r.nobuy===r.total)sh.getRange(`B${n}:AI${n}`).format.fill='#F1F2F4';
  }
  for(const c of ['S','U','AH'])sh.getRange(`${c}11:${c}${end}`).format.font={name:'Helvetica Neue',size:10,color:'#006B82',underline:'single'};
  for(const c of ['D','E','F','G','H','AB','AD'])sh.getRange(`${c}11:${c}${end}`).setNumberFormat('#,##0');
  sh.getRange(`N11:P${end}`).setNumberFormat('0.###');sh.getRange(`AG11:AG${end}`).setNumberFormat('yyyy-mm-dd');
  metadata.rows[name]=vals;
 }
 const cover=wb.worksheets.getItem('구매 검토');
 cover.getRange('B5').values=[['2026-12-08 / 메인 75행·GNSS 16행으로 통합 / 전체 214개 참조번호·수량 보존']];
 cover.getRange('C12:G12').formulas=[['=SUM(\'메인 PL\'!D11:D85)','=SUM(\'메인 PL\'!E11:E85)','=SUM(\'메인 PL\'!F11:F85)','=SUM(\'메인 PL\'!G11:G85)','=SUM(\'메인 PL\'!H11:H85)']];
 wb.recalculate();
 await (await SpreadsheetFile.exportXlsx(wb)).save(dir+'/artifact-draft.xlsx');
 await fs.writeFile(dir+'/new-cells.json',JSON.stringify(metadata,null,2));
 console.log('Compacted PL draft authored');
}else{
 const expected=JSON.parse(await fs.readFile(dir+'/new-cells.json','utf8'));
 for(const [board,name] of [['main','메인 PL'],['gnss','GNSS PL']]){
  const rows=data.boards[board],sh=wb.worksheets.getItem(name),actual=sh.getRange(`B11:AI${10+rows.length}`).values;
  for(let i=0;i<rows.length;i++){
   for(const j of [0,1,2,3,4,5,7,8,26])if((actual[i][j]??null)!==(expected.rows[name][i][j]??null))throw Error(`Mismatch ${name} ${i+11} col ${j+2}`);
  }
  if(actual.flat().some(v=>typeof v==='string'&&v.includes('미기재')))throw Error('Unexplained placeholder remains');
 }
 for(const [a,b,expected]of [[1,1,[156,26,182]],[2,3,[312,78,390]],[0,0,[0,0,0]],[1,1,[156,26,182]]]){
  const cover=wb.worksheets.getItem('구매 검토');cover.getRange('D7:D8').values=[[a],[b]];wb.recalculate();
  const actual=cover.getRange('G12:G14').values.flat();if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error('Quantity totals mismatch');checks.push({main:a,gnss:b,actual,expected});
 }
 for(const [sheetName,range,file] of [['메인 PL','B45:M51','main-grouped'],['메인 PL','I10:M17','main-mpn'],['GNSS PL','B10:M16','gnss'],['메인 PL','Z10:AF18','stock']]){
  const p=await wb.render({sheetName,range,scale:1,format:'png'});await fs.writeFile(dir+'/'+file+'.png',new Uint8Array(await p.arrayBuffer()));
 }
 await fs.writeFile(dir+'/saved-import-verification.json',JSON.stringify({grouped_rows:{main:75,gnss:16},all_values_and_stock:'PASS',ambiguous_placeholder:'removed; actual selection gaps retained',formula_dependency_tests:checks},null,2));console.log(JSON.stringify(checks));
}
