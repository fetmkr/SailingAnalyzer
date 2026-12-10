import fs from 'node:fs/promises';
import {FileBlob, SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const target=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const reports=root+'/kicad/support/reports';
const backup=reports+'/power-sync-before.xlsx';
await fs.copyFile(target,backup,fs.constants.COPYFILE_EXCL);
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(backup));
const edits=[
 ['부품 목록','B5','2026-12-08 회로·FigJam·엑셀 동기화. TP4054/RAK19007·솔라 J6·TPS63070 유지. 회로213개/15장 A4; PCB174개 이전 배치는 미동기화.'],
 ['부품 목록','B27','기존 USB 전단'],
 ['부품 목록','F27','CAD 전환 대기'],
 ['부품 목록','G27','현재 회로에 남은 OCVPB21. 사용자 결정은 방수 USB-C 패널 사용·포고 제외. 전단 회로/하네스 전환 후 제거 범위 확정.'],
 ['부품 목록','C34','SPI2 20MHz 초기값: MISO10/MOSI11/CS12/SCK13. 접점·풀업·바이패스와 Hirose DM3D-SF 반영. 카드 감지9/10 NC; 전원 차단·역급전 방지는 후속 설계.'],
 ['부품 목록','C36','버튼·LED·셀의 상세 품번은 미선정. SD 소켓은 DM3D-SF 반영. 외부 USB는 기존 방수 USB-C 패널 사용 결정, 포고 제외; 전단 CAD 전환 대기.'],
 ['부품 목록','G47','기존 방수 USB-C 패널 사용 결정. PC 펌웨어·SD 데이터용; 기존 OCVPB21/포고 전단 CAD는 전환 대기.'],
 ['커넥터','C13','기존 USB 전단(CAD)'],
 ['커넥터','I13','USB-C 전환 대기'],
 ['커넥터','B20','GH는 내부용 잠금식·1A(AWG26). 외부는 기존 방수 USB-C 패널 사용 결정. J2/OCVPB21 전단 CAD는 전환 대기.'],
 ['커넥터','F31','현재 CAD J2의 PWR_A/PWR_B는 OCVPB21 브리지 전단. USB-C 핀맵 아님; 핀4를 시스템GND에 직결하지 않음.'],
];
for(const [sheet,cell,value] of edits)wb.worksheets.getItem(sheet).getRange(cell).values=[[value]];
for(const [sheet,range] of [['부품 목록','B27:G27'],['부품 목록','B47:G47'],['커넥터','B13:I13']]){
 const r=wb.worksheets.getItem(sheet).getRange(range);r.format.wrapText=true;r.format.autofitRows();
}
for(const [sheet,range,height] of [['부품 목록','B5:G5',42],['부품 목록','B34:G34',48],['부품 목록','B36:G36',48],['커넥터','B20:I20',40],['커넥터','F31:J32',32]]){
 const r=wb.worksheets.getItem(sheet).getRange(range);r.format.wrapText=true;r.format.rowHeight=height;
}
wb.recalculate();
for(const [sheet,range,name] of [['부품 목록','B21:G38','sync-parts'],['커넥터','B8:I20','sync-connectors']]){
 const image=await wb.render({sheetName:sheet,range,format:'png',scale:1.2});
 await fs.writeFile('/tmp/sailing-tp4054-workbook/'+name+'.png',new Uint8Array(await image.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(target);
await fs.writeFile(reports+'/power-sync-workbook-edits.json',JSON.stringify(edits,null,2));
console.log('Synced '+edits.length+' cells; preserved all 5 existing sheets.');
