import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const root='/Users/hojunsong/Documents/ChatGPT/sailing analyzer';
const target=root+'/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx';
const backup=root+'/kicad/support/reports/mounting-before.xlsx';
await fs.copyFile(target,backup,fs.constants.COPYFILE_EXCL);
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(backup));
const sheet=wb.worksheets.getItem('부품 목록');
sheet.getRange('B80:G80').copyFrom(sheet.getRange('B55:G55'),'all');
sheet.getRange('B80:G80').merge();
const edits=[['G12','BNO086 칩 직접 실장; I²C0 SDA17/SCL18·INT14 유지. 바닥/마스트 장착 모드·배별3축 보정 확정, 펌웨어 후속.'],['B80','장착 방향과 배별 자세 보정 · 2026-12-08 확정']];
const rows=[
 ['장착 모드','바닥에 눕힘(Prone) / 고정 마스트 등에 세움(Upright)을 앱에서 선택. 운항 중 자동 전환하지 않음.'],
 ['설치 보정','Heel·Trim·Yaw 3축 장착 오프셋. 배가 수평일 때 힐/트림 기준 설정, 선수 방향에 맞춰 Yaw 보정.'],
 ['배별 저장','장착 모드와 보정값을 배별 프로필에 저장·재사용. 설치 위치/방향을 바꾸면 다시 확인.'],
 ['출력 기준','모듈 자세를 선체 기준 헤딩·힐·피치로 변환. 자력계 보정 및 자기 편각과 장착 보정은 별도 관리.'],
 ['기구 조건','선체와 방향이 고정된 곳에 설치. 붐·회전 마스트 제외. GNSS 안테나 지향/수신은 두 장착 모드에서 별도 검증.'],
 ['구현 상태','요구 확정·펌웨어 후속. 기존 level, heel/pitch 축 설정, hdg off 및 NVS 저장을 기반으로 확장. 회로·GPIO 변경 없음.'],
 ['근거','Vakaros 공식 Orientation Offset·Mounting Bracket 및 사용자 승인. specs/README.md의 장착 방향과 배별 자세 보정 절.'],
];
for(let i=0;i<rows.length;i++){
 const row=81+i;sheet.getRange(`B${row}:G${row}`).copyFrom(sheet.getRange('B56:G56'),'all');
 sheet.getRange(`C${row}:G${row}`).merge();
 edits.push([`B${row}`,rows[i][0]],[`C${row}`,rows[i][1]]);
 sheet.getRange(`B${row}:G${row}`).format.wrapText=true;
 sheet.getRange(`B${row}:G${row}`).format.rowHeight=30;
}
for(const [cell,value] of edits)sheet.getRange(cell).values=[[value]];
sheet.getRange('B12:G12').format.wrapText=true;sheet.getRange('B12:G12').format.autofitRows();
sheet.getRange('B80:G80').format.rowHeight=24;
wb.recalculate();
const im=await wb.render({sheetName:'부품 목록',range:'B80:G87',format:'png',scale:1.3});
await fs.writeFile('/tmp/sailing-tp4054-workbook/mounting.png',new Uint8Array(await im.arrayBuffer()));
await (await SpreadsheetFile.exportXlsx(wb)).save(target);
await fs.writeFile(root+'/kicad/support/reports/mounting-workbook-edits.json',JSON.stringify(edits,null,2));
console.log('Updated mounting policy; 5 existing tabs and pin values preserved.');
