import test from 'node:test';
import assert from 'node:assert/strict';
import {parseMinor} from './money.js';

test('decimal INR inputs map exactly to integer paise',()=>{
  assert.equal(parseMinor('123.45'),12345);
  assert.equal(parseMinor('0.01'),1);
  assert.equal(parseMinor('10'),1000);
});
test('invalid and out-of-range amounts fail',()=>{
  for(const bad of ['','-1','0','0.001','1e3','1.001','1000000001'])assert.throws(()=>parseMinor(bad));
});
