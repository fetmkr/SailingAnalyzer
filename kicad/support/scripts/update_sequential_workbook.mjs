import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const tmp='/tmp/sailing-jst-20261208';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/sequential-before/'+rel));
const edits=JSON.parse(await fs.readFile(tmp+'/sequential-edits.json','utf8'));
for(const [sheet,cell,value] of edits) wb.worksheets.getItem(sheet).getRange(cell).values=[[value]];
wb.recalculate();
for(const [sheet,range,name] of [['부품 목록','B8:G31','parts'],['커넥터','B2:I20','connectors'],['ESP32 GPIO','B8:I30','gpio']]){
 const im=await wb.render({sheetName:sheet,range,format:'png',scale:1.15});
 await fs.writeFile(tmp+`/sequential-${name}.png`,new Uint8Array(await im.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(root+'/'+rel);
console.log('Updated reference text in',edits.length,'cells; retained all 5 sheets.');
