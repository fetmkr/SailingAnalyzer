import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const temp='/tmp/sailing-expansion-workbook';
await fs.mkdir(temp,{recursive:true});
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/expansion-before/'+rel));
if(process.argv.includes('--before')){
 const im=await wb.render({sheetName:'TCA9535 핀맵',range:'B21:G32',format:'png',scale:1.2});
 await fs.writeFile(temp+'/before.png',new Uint8Array(await im.arrayBuffer()));
 console.log('Rendered existing style.');
}else{
 const edits=JSON.parse(await fs.readFile(temp+'/edits.json','utf8'));
 for(const [sheet,cell,value] of edits)wb.worksheets.getItem(sheet).getRange(cell).values=[[value]];
 // New blocks extend the established six-column inventory style.
 for(const [sheet,start,end] of [['부품 목록',63,66],['커넥터',76,79]]){
  const ws=wb.worksheets.getItem(sheet);const last=sheet==='커넥터'?'I':'G';
  ws.getRange(`B${start}:${last}${start}`).copyFrom(ws.getRange(`B8:${last}8`),'all');
  for(let row=start+1;row<=end;row++)ws.getRange(`B${row}:${last}${row}`).copyFrom(ws.getRange(`B9:${last}9`),'all');
 }
 for(const [sheet,cell,value] of edits)wb.worksheets.getItem(sheet).getRange(cell).values=[[value]];
 for(const [sheet,range] of [['ESP32 GPIO','B43:H47'],['TCA9535 핀맵','B23:G28'],['부품 목록','B64:G66'],['커넥터','B77:I79']]){
  const r=wb.worksheets.getItem(sheet).getRange(range);r.format.wrapText=true;r.format.autofitRows();
 }
 wb.recalculate();
 for(const [sheet,range,name] of [['부품 목록','B63:G66','parts'],['커넥터','B76:I79','connectors'],['ESP32 GPIO','B43:H47','gpio'],['TCA9535 핀맵','B23:G28','expander']]){
  const im=await wb.render({sheetName:sheet,range,format:'png',scale:1.2});
  await fs.writeFile(temp+`/${name}.png`,new Uint8Array(await im.arrayBuffer()));
 }
 await (await SpreadsheetFile.exportXlsx(wb)).save(root+'/'+rel);
 console.log('Updated',edits.length,'cells, preserved all five sheets.');
}
