import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const temp='/tmp/sailing-tp4054-workbook';
await fs.mkdir(temp,{recursive:true});
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(root+'/kicad/support/reports/tp4054-before/'+rel));
const edits=[
 ['부품 목록','B5','2026-12-08 TP4054·RAK19007 전원 전환 반영. TPS63070 유지. 회로213개/15장 A4; PCB174개 이전 배치는 미동기화.'],
 ['부품 목록','B22','충전 IC'],['부품 목록','C22','TP4054-42-SOT235'],['부품 목록','F22','사용자 선정'],
 ['부품 목록','G22','경기정만. TopPower 주문 코드는 설계 선택. R27=2.7kΩ, Rev2.1 계산 약298mA. NTC 기능 없음.'],
 ['부품 목록','G23','경기정만; 셀 보호 유지. 코치보트 측정부도 미실장. 충전 온도 감시는 없음.'],
 ['부품 목록','C44','18650 / TP4054 / 셀 보호 / 솔라 / 배터리 측정'],
 ['부품 목록','C47','방수 USB-C 패널 커넥터 → ESP32 USB'],
 ['부품 목록','F47','전단 CAD 전환 전'],
 ['부품 목록','G47','PC 펌웨어·SD 데이터 전송. 기존 OCVPB21/포고 전단 CAD는 아직 남아 있음.'],
 ['커넥터','B6','J6=솔라 GH2로 변경. 이전 NTC GH3 PCB는 미동기화. J12/J13/J14도 미배치.'],
 ['커넥터','C10','솔라 입력'],['커넥터','D10','SM02B-GHS-TB(LF)(SN)'],['커넥터','E10','GHR-02V-S'],
 ['커넥터','F10','미동기화'],['커넥터','G10','재배치 필요'],['커넥터','H10','1=SOLAR_5V; 2=GND'],
 ['커넥터','I10','경기정;5V/max5.5V Voc'],['커넥터','D26','SOLAR_5V'],
 ['커넥터','B28',''],['커넥터','C28',''],['커넥터','D28',''],
];
const parts=wb.worksheets.getItem('부품 목록');
parts.getRange('B68:G68').copyFrom(parts.getRange('B8:G8'),'all');
const rows=[
 ['USB·솔라·시스템 다이오드','MBR140SFT1G',3,'D8 / D9 / D10','회로 반영','RAK19007과 같은 OR 및 시스템 공급. 제조사 랜드 사용.'],
 ['배터리 전원 전환','NCE40P05Y',1,'Q6','회로 반영','G1=VEXT_CHG / S2=SYS_RAW / D3=VBAT_PROT. 저전압 실부하 검증 필요.'],
 ['입력 클램프','LBZT52B5V6T1G',1,'D11','회로 반영','5.6V 제너. 솔라 입력 허용값은 최대5.5V Voc 포함.'],
 ['충전 표시 LED','적색 LED',1,'D12','상세 부품 미선정','내부 표시용. 기존 독립 UI LED4개와 별도. 패키지·MPN 미정.'],
 ['솔라 하네스','JST SM02B-GHS-TB(LF)(SN)',1,'J6','회로 반영','GH2/GHR-02V-S. 1=SOLAR_5V,2=GND. 방수 커넥터 아님.'],
 ['충전·전환 주변 소자','2.7k / 1k / 4.7k; 10µF×2 / 100nF','1세트','R27–R29 / C23–C25','회로 반영','RAK 저항값 유지. 입력10µF는 TP4054 최신 매뉴얼 우선. MLCC 유효용량 확인.'],
];
for(let i=0;i<rows.length;i++){
 const row=69+i;parts.getRange(`B${row}:G${row}`).copyFrom(parts.getRange('B9:G9'),'all');
 for(let j=0;j<6;j++)edits.push(['부품 목록',String.fromCharCode(66+j)+row,rows[i][j]]);
}
parts.getRange('B76:G76').merge();parts.getRange('B76:G76').copyFrom(parts.getRange('B49:G49'),'all');
parts.getRange('B77:G78').merge();parts.getRange('B77:G78').format.wrapText=true;
edits.push(['부품 목록','B76','충전 회로 근거와 검증 범위']);
edits.push(['부품 목록','B77','RAK19007 공식 전원 회로, TopPower TP4054 Rev2.1, NCE v5.1, onsemi Case498, LRC RevC를 대조. 원본 URL·핀표·패드 치수·검증: kicad/support/docs/tp4054-rak19007.md. PCB 배치/실기 및 코치보트 본체 급전·USB 선택은 미완료.']);
for(const [sheet,cell,value] of edits)wb.worksheets.getItem(sheet).getRange(cell).values=[[value]];
for(const [sheet,range] of [['부품 목록','B22:G23'],['부품 목록','B69:G74'],['커넥터','B10:I10']]){
 const r=wb.worksheets.getItem(sheet).getRange(range);r.format.wrapText=true;r.format.autofitRows();
}
parts.getRange('B77:G78').format.rowHeight=32;
wb.recalculate();
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:20}})).ndjson);
for(const [sheet,range,name] of [['부품 목록','B68:G78','power'],['부품 목록','B21:G23','charger'],['커넥터','B8:I10','solar']]){
 const im=await wb.render({sheetName:sheet,range,format:'png',scale:1.2});
 await fs.writeFile(temp+`/${name}.png`,new Uint8Array(await im.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(root+'/'+rel);
await fs.writeFile(root+'/kicad/support/reports/tp4054-workbook-edits.json',JSON.stringify(edits,null,2));
console.log('Updated',edits.length,'cells; existing five sheets preserved.');
