import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const rel='/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const target=root+rel;
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/two-board-before'+rel));
const sheet=wb.worksheets.getItem('부품 목록');const edits=[];
function edit(sh,cell,value){sh.getRange(cell).values=[[value]];edits.push([sh.name,cell,value]);}
edit(sheet,'B5','2026-12-08 · 메인 / GNSS 도터 2프로젝트. 회로176+38개, PDF15+3장 A4. PCB162+38개·4층·미배선, 기존 위치 보존·새 부품 미배치.');
for(let r=9;r<=31;r++){
 const prefix=[10,11,25,26].includes(r)?'GNSS 도터':'메인';
 const old=sheet.getRange(`G${r}`).values[0][0];
 edit(sheet,`G${r}`,prefix+' · '+old);
}
edit(sheet,'G12','메인 · BNO086 칩, 중앙 배치 목표(실제 재배치 후속). I²C17/18·INT14 유지. 장착 모드·배별 보정 확정, 펌웨어 후속.');
sheet.getRange('B89:G89').copyFrom(sheet.getRange('B80:G80'),'all');sheet.getRange('B89:G89').merge();edit(sheet,'B89','메인 + GNSS 도터 보드 파일 분리 · 2026-12-08');
const rows=[
 ['메인 프로젝트','sailing_device_main: RAK3112, BNO086/크리스털, SD, UI/부저, 전원/충전/ADC, 화면·Grove, 코치보트 CAN.'],
 ['GNSS 프로젝트','sailing_device_gnss: GVLB256.A, SE868SY-D, RF 수동소자, TPS7A2018, SN74AXC1T45×3, 리셋, 외부 RF 선택 J14/R81.'],
 ['프로젝트 파일','각각 .kicad_pro / .kicad_sch / .kicad_pcb 한 세트. 두 프로젝트는 kicad/libs의 sailing_device_reference 라이브러리를 공유.'],
 ['보드 간 연결','메인 J15 ↔ 도터 J7. JST GH6 SM06B-GHS-TB / GHR-06V-S. 번호 1↔1부터6↔6까지; TX/RX 교차 금지.'],
 ['6핀 순서','1=3.3V, 2=GND, 3=MCU TX43→GNSS RX, 4=GNSS TX→MCU RX44, 5=PPS21, 6=GNSS reset HIGH.'],
 ['레이아웃 상태','각70×70mm 임시 외곽/4층. 기존 위치만 이관, 새 부품 외곽 밖 미배치. BNO 중앙·GNSS 이격·케이스/하네스 설계 후속.'],
 ['실장 구성','경기정: 배터리/충전 실장·NMEA 미실장. 코치보트: 반대. 이는 메인 실장 변형이며 GNSS 도터 분리와 별개.'],
 ['남은 검증','부저 EP13, LED5개 패키지, 코치보트 본체 급전/USB 선택, USB-C 전단 전환, RF/헤딩·실물 검증은 후속.'],
];
for(let i=0;i<rows.length;i++){
 const r=90+i;sheet.getRange(`B${r}:G${r}`).copyFrom(sheet.getRange('B81:G81'),'all');sheet.getRange(`C${r}:G${r}`).merge();
 edit(sheet,`B${r}`,rows[i][0]);edit(sheet,`C${r}`,rows[i][1]);sheet.getRange(`B${r}:G${r}`).format.rowHeight=32;
}
sheet.getRange('B5:G5').format.rowHeight=32;sheet.getRange('B5:G5').format.wrapText=true;
sheet.getRange('B9:G31').format.wrapText=true;sheet.getRange('B9:G31').format.autofitRows();
const con=wb.worksheets.getItem('커넥터');
for(const [cell,value] of [
 ['B5','메인 / GNSS 도터 각각70×70mm 임시 외곽·4층·미배선. 좌표는 각 보드 좌상단 기준 mm, 최종 배치 아님.'],
 ['B6','J6 솔라 GH2 풋프린트 반영. J6/J12/J13/J14/J15는 외곽 밖 임시 보관, 최종 위치 미정.'],
 ['F10','미배치'],['C16','GNSS 도터 연결'],['I16','GNSS 도터 / J15 대응'],
 ['B19','메인 J15 ↔ 도터 J7은 같은 번호 연결. J1은5·6번 기능이 달라 혼용 금지. J8은 절연 NMEA 영역.'],
 ['I77','메인; SPI 화면/CAN 선택'],['I78','메인; 3.3V 센서만'],['I79','GNSS 도터; R81 / R43 선택']
])edit(con,cell,value);
for(let r=9;r<=17;r++)if(r!==16){const v=con.getRange(`I${r}`).values[0][0];edit(con,`I${r}`,'메인; '+v);}
con.getRange('B80:I80').copyFrom(con.getRange('B77:I77'),'all');
['J15','GNSS 도터 연결','SM06B-GHS-TB(LF)(SN)','GHR-06V-S','미배치','미정','1=3V3;2=GND;3=TX43;4=RX44;5=PPS21;6=RESET_HIGH','메인 / J7 대응'].forEach((v,i)=>edit(con,`${'BCDEFGHI'[i]}80`,v));
con.getRange('B83:I83').copyFrom(con.getRange('B19:I19'),'all');con.getRange('B83:I83').merge();edit(con,'B83','J15 ↔ J7: 1↔1, 2↔2, 3↔3, 4↔4, 5↔5, 6↔6. 3/4번은 교차하지 않음. 케이스 내부 3.3V 하네스.');
con.getRange('B80:I80').format.rowHeight=58;con.getRange('B80:I80').format.wrapText=true;
for(const r of [5,6,19,83]){con.getRange(`B${r}:I${r}`).format.wrapText=true;con.getRange(`B${r}:I${r}`).format.rowHeight=34;}
wb.recalculate();
for(const [sheetName,range,file] of [['부품 목록','B89:G97','split'],['커넥터','B76:I83','connectors']]){
 const im=await wb.render({sheetName,range,format:'png',scale:1.2});await fs.writeFile('/tmp/sailing-two-board-workbook/'+file+'.png',new Uint8Array(await im.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(target);
await fs.writeFile(root+'/kicad/support/reports/two-board-workbook-edits.json',JSON.stringify(edits,null,2));
console.log('Two-board workbook updated; existing GPIO tabs preserved.');
