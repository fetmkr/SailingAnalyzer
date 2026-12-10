import fs from 'node:fs/promises';
import path from 'node:path';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const out=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc';
const temp='/private/tmp/sailing-th258l15-workbooks';await fs.mkdir(temp,{recursive:true});
const files=(await fs.readdir(out)).filter(x=>x.endsWith('.xlsx')&&!x.includes(' 2.'));
const mode=process.argv[2]??'before';const records=[];
for(let i=0;i<files.length;i++){
 const file=files[i], wb=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(out,file)));
 const pl=file.includes('_PL');const sh=wb.worksheets.getItem(pl?'GNSS PL':'부품 목록');
 if(mode==='before'){
  const png=await wb.render({sheetName:sh.name,range:pl?'B13:Q16':'B9:G12',format:'png',scale:1.2});
  await fs.writeFile(temp+`/before-${i}.png`,new Uint8Array(await png.arrayBuffer()));
  console.log(file,JSON.stringify(sh.getRange(pl?'B15:Y15':'B11:G11').values));continue;
 }
 const edits=[];const edit=(sheet,address,value)=>{sheet.getRange(address).values=[[value]];edits.push([sheet.name,address,value]);};
 const ds='https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=ant-gncp-th258l15-ds&DocType=Data%20Sheet&DocLang=English&DocFormat=pdf&PartCntxt=ANT-GNCP-TH258L15';
 if(pl){
  for(const [a,v] of Object.entries({C15:'ANT-GNCP-TH258L15',I15:'ANT-GNCP-TH258L15',J15:'ANT-GNCP-TH258L15',K15:'TE Connectivity / Linx',L15:'사용자 선정 · 구매 전',M15:'수동 L1/L5 패치 / 접착 + RF 핀',N15:25.1,O15:25.1,P15:8,Q15:'데이터시트 명목 XYH; 접착 0.12mm 별도',S15:'DigiKey 상품',T15:'상품·공식 유통 목록 확인 / 주문 시 재확인',U15:'제조사 데이터시트',V15:'TE_Linx_ANT-GNCP-TH258L15_25.1x25.1mm',W15:'선정 확정. 70×70mm는 시험 기준 접지면. DS 높이8.0+접착0.12mm, 도면RevA8.3mm 표기 차이 있어 케이스 높이8.5mm 예약(프로젝트값). 핀 PTHØ0.95/랜드Ø1.50; 핀 길이와 PCB 두께·납땜 실물 확인. Taoglas 라이브러리 보존.',X15:'25.1 × 25.1 mm'})) edit(sh,a,v);
  sh.getRange('B15:Y15').format.rowHeight=125;
 }else{
  edit(sh,'F11','사용자 선정');edit(sh,'C11','TE/Linx ANT-GNCP-TH258L15');edit(sh,'G11','GNSS 도터 · 사용자 선정. 25.1×25.1×8.0mm + 접착0.12mm. 70×70mm 기준 접지면; 케이스/RF 검증 필요. 기존 Taoglas 라이브러리 보존.');
  if(!file.includes(' 2.'))edit(sh,'C91','sailing_device_gnss: ANT-GNCP-TH258L15, SE868SY-D, RF 수동소자, TPS7A2018, SN74AXC1T45×3, 리셋, 외부 RF 선택 J14/R81.');
  sh.getRange('B11:G11').format.rowHeight=72;sh.getRange('B11:G11').format.wrapText=true;
 }
 wb.recalculate();
 for(const [range,suffix] of (pl?[['B13:Q16','left'],['S13:Y16','right']]:[['B9:G12','parts']])){
  const png=await wb.render({sheetName:sh.name,range,format:'png',scale:1.2});await fs.writeFile(temp+`/after-${i}-${suffix}.png`,new Uint8Array(await png.arrayBuffer()));
 }
 await (await SpreadsheetFile.exportXlsx(wb)).save(temp+`/updated-${i}.xlsx`);
 records.push({file,index:i,edits,row:pl?15:11,height:pl?125:72,hyperlinks:pl?{S15:'https://www.digikey.com/en/products/detail/te-connectivity-linx/ANT-GNCP-TH258L15/13627260',U15:ds}:{}});
 console.log(file,'targeted edits',edits.length);
}
if(mode!=='before')await fs.writeFile(temp+'/edits.json',JSON.stringify(records,null,2));
