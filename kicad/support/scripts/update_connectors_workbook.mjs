import fs from 'node:fs/promises';
import {FileBlob, SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const tmp='/tmp/sailing-jst-20261208';
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/connectors-before/'+rel));
const data=JSON.parse(await fs.readFile(root+'/kicad/support/reports/connector-pinmap.json','utf8'));
if(process.argv[2]==='inspect') {
 console.log(wb.help('range.hyperlink',{include:'index,examples,notes'}));
 const preview=await wb.render({sheetName:'부품 목록',range:'B27:G31',format:'png',scale:1.2});
 await fs.writeFile(tmp+'/connectors-before.png',new Uint8Array(await preview.arrayBuffer()));
} else {
 const parts=wb.worksheets.getItem('부품 목록');
 const edits=[];
 const put=(s,a,v)=>{s.getRange(a).values=[[v]];edits.push([s.name,a,v]);};
 const i=parts.getRange('B9:G31').values.findIndex(r=>r[0]==='로컬 기록 저장');
 if(i<0)throw Error('SD row missing');
 put(parts,`C${i+9}`,'microSD + Hirose DM3D-SF');
 put(parts,`G${i+9}`,'SPI2 유지. DM3D-SF 실장; 감지9/10 NC. 전원 차단부 후속 설계');
 const sh=wb.worksheets.add('커넥터');
 sh.showGridLines=false;
 sh.getRange('A1:J73').format.font={name:'Helvetica Neue',size:10,color:'#17212B'};
 sh.getRange('A1:J73').format.verticalAlignment='center';
 sh.getRange('A1:J73').format.rowHeight=14;
 sh.getRange('A:A').format.columnWidth=2.83203125;
 const widths=[10,19,32,20,23,11,74,12];
 for(let j=0;j<widths.length;j++)sh.getRange(`${String.fromCharCode(66+j)}:${String.fromCharCode(66+j)}`).format.columnWidth=widths[j];
 sh.getRange('B2:I2').merge();sh.getRange('B2').values=[['커넥터 정의와 임시 배치']];sh.getRange('B2:I2').format.font={name:'Helvetica Neue',size:14,bold:true};sh.getRange('B2:I2').format.borders={bottom:{style:'thin',color:'#D9D9D9'}};
 for(const [row,text] of [[3,'커넥터'],[5,'2026-12-08 · 70×70mm / 4층 / 미배선. 좌표는 앞에서 본 PCB 좌상단 기준 mm.'],[6,'PCB 부품은 설계 선택. 외장 IP68 버튼·포고 헤드와 케이스 타공 치수는 미확정.'],[19,'J101과 J801은5·6번 기능이 다르므로 케이블 혼용 금지. J1101은 절연된 NMEA 버스 영역.'],[20,'GH는 내부용 잠금식. 정격1A(AWG26), 압착 SSHL-002T-P0.2. 외부 포고는500mA·USB FS 목표.']]) {
  sh.getRange(`B${row}:I${row}`).merge();sh.getRange(`B${row}`).values=[[text]];sh.getRange(`B${row}:I${row}`).format.rowHeight=14;
 }
 sh.getRange('B8:I8').values=[['참조','용도','PCB 부품','상대 부품','면 · 좌표 mm','출선','핀 순서','실장 계획']];
 sh.getRange('B9:I17').values=data.summary_rows;
 sh.getRange('B8:I8').format.fill='#E7EBEF';sh.getRange('B8:I8').format.font.bold=true;
 sh.getRange('B9:I17').format.wrapText=true;sh.getRange('B9:I16').format.rowHeight=14;sh.getRange('B17:I17').format.rowHeight=28;sh.getRange('B2:I2').format.rowHeight=20;
 sh.freezePanes.freezeRows(8);
 sh.getRange('B22:D22').merge();sh.getRange('B22').values=[['핀별 신호 — 현재 KiCad netlist 대조']];sh.getRange('B22:D22').format.font.bold=true;
 sh.getRange('B23:D23').values=[['참조','핀 번호','신호']];sh.getRange('B23:D23').format.fill='#E7EBEF';sh.getRange('B23:D23').format.font.bold=true;
 sh.getRange('B24:D64').values=data.pin_rows.map(r=>r.slice(0,3));sh.getRange('B24:D64').format.rowHeight=14;
 sh.getRange('F23:I23').merge();sh.getRange('F23').values=[['제조사 근거와 연결 원칙']];sh.getRange('F23:I23').format.fill='#E7EBEF';sh.getRange('F23:I23').format.font.bold=true;
 const notes=[
  'JST GH 공식 카탈로그 p2–3: 패드와 핀1 방향, 헤더/하우징 품번.',
  'Hirose EDC3-156814 p3–4: DM3D-SF 랜드, 카드감지 접점과 인출 길이.',
  'J501: 핀1 VBAT_PROT(셀+), 핀2 CELL_MINUS. 보호회로의 시스템GND와 구분.',
  'J102: PWR_A/PWR_B는 OCVPB21 브리지 전단. 핀4를 시스템GND에 직결하지 않음.',
  'J1201: 9=CD_A,10=CD_B는 현재NC. SH4개는GND. 추가 GPIO 배정 없음.',
  '외장 M12는 별도 패널 부품. J1101의 논리 핀 번호를 커넥터 전면 좌우 순서로 해석하지 않음.',
  '카드 인출과 GH 하우징·전선 굽힘 공간은 케이스 설계에서 확정. 잠금·진동·방수 실기 확인 필요.',
  '전체 도면과 원본: kicad/support/docs/connectors.md 및 support/sources/connectors-2026-12-08/'
 ];
 notes.forEach((n,k)=>{const r=25+k*2;sh.getRange(`F${r}:I${r}`).merge();sh.getRange(`F${r}`).values=[[n]];sh.getRange(`F${r}:I${r}`).format.wrapText=true;sh.getRange(`F${r}:I${r}`).format.rowHeight=14;});
 sh.getRange('F43:I43').merge();sh.getRange('F43').values=[['JST GH 공식 카탈로그']];
 sh.getRange('F45:I45').merge();sh.getRange('F45').values=[['Hirose DM3D-SF 제조사 도면']];
 sh.getRange('F43').format.font={color:'#2463A5',underline:'single'};sh.getRange('F45').format.font={color:'#2463A5',underline:'single'};
 wb.recalculate();
 for(const [range,name] of [['B2:I20','overview'],['B22:I45','pins']]) {
  const preview=await wb.render({sheetName:'커넥터',range,format:'png',scale:1.1});
  await fs.writeFile(tmp+`/connectors-${name}.png`,new Uint8Array(await preview.arrayBuffer()));
 }
 const preview=await wb.render({sheetName:'부품 목록',range:'B27:G31',format:'png',scale:1.2});
 await fs.writeFile(tmp+'/connectors-parts.png',new Uint8Array(await preview.arrayBuffer()));
 await (await SpreadsheetFile.exportXlsx(wb)).save(tmp+'/connectors-updated.xlsx');
 await fs.writeFile(tmp+'/connectors-edits.json',JSON.stringify(edits,null,2));
 console.log('Added connector sheet: 9 connectors / 41 pins. Existing GPIO tabs unchanged.');
}
