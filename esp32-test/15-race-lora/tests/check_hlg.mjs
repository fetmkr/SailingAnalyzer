import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
const {parse,check,recoverHeader}=await import(pathToFileURL(process.argv[2]));
const load=n=>parse(readFileSync('LOGS/S0000'+n+'.HLG'));
const s=load(1), c=check(s);
assert.ok(c.ok,c.problems.join(', '));
assert.equal(s.resyncs,0);
assert.equal(c.navHz,10);
assert.equal(s.header.imuHz,60);
assert.equal(s.header.gnssHz,10);
assert.equal(s.header.gnssDyn,255);
assert.ok(Math.abs(c.imuHz-60)<0.001);
assert.equal(c.evenPct,100);
assert.equal(s.nav.length,600);
assert.equal(s.imu.length,3600);
assert.equal(s.header.navRows,s.nav.length);
assert.equal(s.header.imuRows,s.imu.length);
assert.equal(s.header.durationS,60);
assert.equal(s.header.utcStart,1709208000);
assert.equal(s.header.utcStartMs,123);
const r=s.nav[0];
assert.equal(r.hAccM,0.72);
assert.equal(r.lat,37.1234567);
assert.equal(r.lon,-126.9876543);
assert.equal(r.boardHdgDeg,359.25);
assert.equal(r.cogDeg,1);
assert.equal(r.sogKn,1.943844);
assert.equal(r.battMv,3920);
assert.equal(r.event,2);
assert.deepEqual(r.mag,[-42.6,2.3,12.4]);
assert.equal(s.nav[1].hAccM,null);
for (const k of ['lat','lon','sogKn','cogDeg','boardHdgDeg','hAccM','itow','week']) assert.equal(s.nav[2][k],null);
assert.equal(s.nav[3].sogKn,0);
assert.equal(s.nav[3].cogDeg,0);
assert.equal(s.nav[5].event,1);
assert.deepEqual(s.imu[0].acc,[0.123,0.998,-0.025]);
assert.deepEqual(s.imu[0].gyr,[-7,0,1.5]);
assert.equal(load(2).header.closed,false);
assert.equal(load(3).header.session,3);
assert.equal(load(3).nav[0].lat,null);
assert.equal(load(3).header.utcStart,0);
console.log('PASS desktop HLG 1.2', s.nav.length, s.imu.length,c,s.lostBytes);
// Use the same recovery entry point as the desktop file picker.
const cut=load(4);
assert.ok(!cut.header.closed && cut.header.crcOk);
assert.equal(cut.header.navRows,0);
assert.equal(cut.header.imuRows,0);
assert.equal(cut.lostBytes,7);
assert.ok(recoverHeader(cut));
assert.equal(cut.header.navRows,30);
assert.equal(cut.header.imuRows,180);
assert.equal(cut.header.durationS,3);
assert.equal(cut.header.utcStart,1709208000);
assert.equal(cut.header.utcStartMs,123);
assert.equal(cut.header.closed,false);
assert.equal(check(cut).ok,false);
assert.equal(load(5).header.session,5);
console.log("PASS simulated power loss: 30 NAV + 180 IMU, UTC and duration recovered, 7 torn bytes skipped, unclosed flag retained; new file distinct");
const gap=n=>readFileSync('GAP/S0000'+n+'.HLG');
const pre=parse(gap(1)), torn=parse(gap(2)), resumed=parse(gap(3));
assert.ok(!pre.header.closed && !torn.header.closed);
assert.equal(torn.lostBytes,7);
assert.equal(gap(3).readUInt32LE(77),2);
assert.ok(resumed.header.closed && resumed.header.crcOk);
assert.equal(resumed.resyncs,0);
for(const [key,size,step] of [['nav',25210,100],['imu',151260,1000/60]]){
    assert.equal(resumed[key].length,size);
    for (const [i,row] of resumed[key].entries()) assert.equal(row.ms,1000+Math.round(i*step));
    for(const [i,row] of pre[key].entries()) assert.equal(row.ms,Math.round(i*step));
}
console.log('PASS desktop replay: every timestamp in 25210 NAV + 151260 IMU, including 2520s pending');

// Sidecar rows use the NAV clock, not the time of the eventual SD write.
for(const [dir,file,session,total] of [['LOGS',1,s,60],['GAP',3,resumed,2521]]) {
    const txt=readFileSync(dir+'/S0000'+file+'.TXT','utf8');
    assert.ok(txt.startsWith('# C42 BNO086, HLG 1.2,'));
    assert.ok(txt.includes('# 세션 '+file+'\n'));
    const lines=txt.split('\n');
    const env=lines.filter(line=>line.startsWith('ENV,'));
    assert.equal(env.length,total);
    assert.equal(lines.filter(line=>/^\d+:\d+:\d+.*방위.*\| NAV/.test(line)).length,Math.ceil(total/10));
    for(const [i,line] of env.entries()){
        const row=line.split(',');
        assert.equal(row.length,8);
        assert.equal(+row[1],i*10+1);
        assert.equal(+row[2],session.nav[i*10].ms);
        assert.equal(+row[2]-session.nav[0].ms,i*1000);
        if(file===1) assert.deepEqual(row.slice(3),['-1.25','1017.50','3.920','41.50','0']);
        else assert.deepEqual(row.slice(3),['3.50','950.25','NA','47.00','0']);
    }
}
console.log('PASS 1 Hz ENV time, temperature, pressure, voltage and rail current for 60 s and 42 min replay');
