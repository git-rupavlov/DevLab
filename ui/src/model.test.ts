import {describe,it,expect} from 'vitest';
import {samples,ranges,referenceTime} from './model';
describe('fixture telemetry',()=>{
 it('changes the actual sample window',()=>{
  const short=samples('15m','r1'),long=samples('7d','r1');
  expect(short[0].time).toBe(referenceTime-ranges['15m']*60000);
  expect(long[0].time).toBeLessThan(short[0].time);
  expect(long.at(-1)?.time).toBe(referenceTime);
 });
 it('is deterministic and bounded',()=>{
  const data=samples('24h','r1');
  expect(data).toEqual(samples('24h','r1'));
  expect(data.length).toBeLessThanOrEqual(241);
  expect(data.every(x=>x.cpu>=0&&x.cpu<=100)).toBe(true);
  expect(data).not.toEqual(samples('24h','h1'));
 });
});
