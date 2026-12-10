import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const tmp='/tmp/sailing-jst-20261208';
await fs.mkdir(tmp,{recursive:true});
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/jst-battery-before/'+rel));
if(process.argv[2]==='inspect') {
 console.log((await wb.inspect({kind:'sheet,table',maxChars:1600,tableMaxRows:1,tableMaxCols:6})).ndjson);
 console.log((await wb.inspect({kind:'match',searchTerm:'18650|J501|배터리',options:{useRegex:true,maxResults:15},maxChars:2200})).ndjson);
 const blob=await wb.render({sheetName:'부품 목록',range:'B17:G23',scale:1.5,format:'png'});
 await fs.writeFile(tmp+'/before.png',new Uint8Array(await blob.arrayBuffer()));
} else {
 const sheet=wb.worksheets.getItem('부품 목록');
 const rows=sheet.getRange('B9:G31').values;
 const i=rows.findIndex(r=>r[0]==='배터리');if(i<0)throw Error('Battery row missing');
 const row=i+9;
 const note='경기정만. J501: JST-PH S2B-PH-SM4-TB(LF)(SN), 케이블 PHR-2. 셀 모델/용량 미정';
 sheet.getRange(`G${row}`).values=[[note]];
 sheet.getRange(`B${row}:G${row}`).format.rowHeight=14;
 wb.recalculate();
 console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?',options:{useRegex:true,maxResults:10},maxChars:500})).ndjson);
 const blob=await wb.render({sheetName:'부품 목록',range:`B${row-2}:G${row+2}`,scale:1.5,format:'png'});
 await fs.writeFile(tmp+'/after.png',new Uint8Array(await blob.arrayBuffer()));
 await (await SpreadsheetFile.exportXlsx(wb)).save(tmp+'/updated.xlsx');
 await fs.writeFile(tmp+'/edits.json',JSON.stringify({sheet:sheet.name,cell:`G${row}`,value:note,row},null,2));
 console.log('Updated battery connector in existing row',row);
}
